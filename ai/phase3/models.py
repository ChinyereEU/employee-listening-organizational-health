"""Train from redacted strings. The two tasks never consume one another's labels."""
from importlib.util import find_spec
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.multiclass import OneVsRestClassifier
from sklearn.metrics import (precision_recall_fscore_support, f1_score, accuracy_score,
                             hamming_loss, jaccard_score)
from generate import THEMES, TONES, SEED
from safety import normalize, redact


class Features:
    def __init__(self, name):
        self.name = name
        if name == "tfidf":
            self.vectorizer = TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True)
        else:
            import spacy
            self.nlp = spacy.load("en_core_web_md",exclude=[
                "tok2vec","tagger","parser","attribute_ruler","lemmatizer","ner"])
            assert self.nlp.meta["version"]=="3.8.0"

    def transform(self, texts, fit=False):
        if self.name=="tfidf":
            return (self.vectorizer.fit_transform if fit else self.vectorizer.transform)(texts)
        from sklearn.preprocessing import normalize as unit
        return unit(np.stack([doc.vector for doc in self.nlp.pipe(texts)]))


def encode(labels):
    return np.array([[t in s.split("|") for t in THEMES] for s in labels],dtype=int)


def logistic():
    return LogisticRegression(C=4,max_iter=1000,class_weight="balanced",random_state=SEED)


class Pipeline:
    def __init__(self, name):
        self.features = Features(name)
        self.theme = OneVsRestClassifier(logistic())
        self.tone = logistic()

    def fit(self, texts, themes, tones):
        X = self.features.transform([redact(x)[0] for x in texts],fit=True)
        self.theme.fit(X,encode(themes))
        self.tone.fit(X,tones)

    def predict(self, texts):
        clean = [redact(x) for x in texts]
        X = self.features.transform([x for x,_ in clean])
        probs = self.theme.predict_proba(X)
        tone = self.tone.predict_proba(X)
        out = []
        for (text,hits),p,q in zip(clean,probs,tone):
            tags = [t for t,v in zip(THEMES[:-1],p[:-1]) if v>=.5]
            conflict = bool(tags) and p[-1]>=.5
            fallback = not tags and p[-1]<.5
            # Margins are ranking heuristics, not calibrated probabilities.
            margin = min(float(2*np.min(abs(p-.5))),float(np.sort(q)[-1]-np.sort(q)[-2]))
            reason = ("pii" if hits else "empty" if not normalize(text) else
                      "conflict" if conflict else "unclassified" if fallback else "")
            out.append(dict(predicted_themes="|".join(tags or ["other"]),
                            predicted_sentiment=self.tone.classes_[q.argmax()],
                            confidence=margin,reason=reason))
        return out

    def calibrate_review(self, dev_texts):
        pred = self.predict(dev_texts)
        self.threshold = float(np.quantile([p["confidence"] for p in pred],.25))

    def review(self, texts):
        pred = self.predict(texts)
        for p in pred:
            if not p["reason"] and p["confidence"] <= self.threshold:
                p["reason"]="low_margin"
            p["review"]=bool(p["reason"])
        return pred


def available():
    return ["tfidf"] + (["vectors"] if find_spec("spacy") and find_spec("en_core_web_md") else [])


def evaluate(rows, model, split, cutoff, metrics, classes):
    unique = list({normalize(r["clean"]):r for r in rows}.values())
    for scope,group in [("all",rows),("unique_text",unique),
                        ("review",[r for r in rows if r["review"]]),
                        ("accepted",[r for r in rows if not r["review"]])]:
        if not group:
            continue
        gold = encode([r["themes"] for r in group])
        pred = encode([r["predicted_themes"] for r in group])
        a = [r["sentiment"] for r in group]
        b = [r["predicted_sentiment"] for r in group]
        key = dict(model=model,split=split,scope=scope,n=len(group))
        metrics.append(dict(**key,review_cutoff=cutoff,review_rate=np.mean([r["review"] for r in rows]),
             theme_macro_f1=f1_score(gold,pred,average="macro",zero_division=0),
             theme_micro_f1=f1_score(gold,pred,average="micro",zero_division=0),
             subset_accuracy=accuracy_score(gold,pred),hamming_loss=hamming_loss(gold,pred),
             samples_jaccard=jaccard_score(gold,pred,average="samples"),
             sentiment_macro_f1=f1_score(a,b,labels=TONES,average="macro",zero_division=0),
             sentiment_accuracy=accuracy_score(a,b)))
        if scope!="all":
            continue
        for task,y,z,labels in [("theme",gold,pred,THEMES),("sentiment",a,b,TONES)]:
            scores = precision_recall_fscore_support(y,z,zero_division=0,
                labels=labels if task=="sentiment" else None)
            for label,(p,r,f,n) in zip(labels,zip(*scores)):
                classes.append(dict(model=model,split=split,task=task,label=label,
                                    support=n,precision=p,recall=r,f1=f))
