"""Text-only redaction and duplicate auditing."""
import re
from collections import Counter
import numpy as np
from sklearn.feature_extraction.text import CountVectorizer

RULES = {
    "email": r"[\w.+-]+@[\w.-]+\.[a-z]{2,}",
    "url": r"https?://[^\s]+",
    "employee": r"\b(?:emp(?:loyee)?(?:[ -]?id)?|staff id)[ #:-]*\d{3,}\b",
    "ssn": r"\b\d{3}-\d{2}-\d{4}\b",
    "phone": r"(?<!\d)(?:\+?1[ .-]?)?\(?\d{3}\)?[ .-]?\d{3}[ .-]?\d{4}\b",
    "address": r"\b\d{1,5} +(?:[a-z]+ +){1,4}(?:street|road|avenue|lane|drive|st|rd|ave)\b",
    "name": r"\b(?:my name is|contact|signed by|i am) +(?-i:[A-Z][a-z]+ +[A-Z][a-z]+)\b",
}
PATTERNS = {k: re.compile(v,re.I) for k,v in RULES.items()}


def redact(text):
    hits = []
    for kind, pattern in PATTERNS.items():
        text, n = pattern.subn("[REDACTED]",text)
        if n:
            hits.append(kind)
    return text,hits


def normalize(text):
    return " ".join(re.findall(r"[a-z0-9]+",text.lower()))


def audit(texts, name):
    """Binary character-trigram cosine. Count affected rows, not merely pairs."""
    keys = [normalize(t) for t in texts]
    counts = Counter(keys)
    unique = sorted(counts)
    X = CountVectorizer(analyzer="char",ngram_range=(3,3),binary=True,dtype=np.float64).fit_transform(unique)
    from sklearn.preprocessing import normalize as unit
    X = unit(X)
    neighbors = set()
    edges = []
    for start in range(0,len(unique),256):
        sim = (X[start:start+256] @ X.T).tocoo()
        for i,j in zip(sim.row[sim.data>=.80]+start,sim.col[sim.data>=.80]):
            if i<j:
                u,v = unique[i],unique[j]
                neighbors.update([u,v])
                edges.append((u,v))
    return dict(corpus=name,rows=len(keys),distinct_raw=len(set(texts)),distinct_normalized=len(unique),
                exact_repeat_pct=100*(len(texts)-len(set(texts)))/len(keys),
                normalized_duplicate_member_pct=100*sum(counts[k]>1 for k in keys)/len(keys),
                near_nonidentical_member_pct=100*sum(k in neighbors for k in keys)/len(keys),
                near_distinct_pairs=len(edges)),edges


def quarantine(rows):
    # Never assign a challenge or test example to training. Remove entire employees
    # from the lower-priority source when similarity crosses a boundary.
    _,edges = audit([r["clean"] for r in rows],"all")
    owners = {}
    for row in rows:
        owners.setdefault(normalize(row["clean"]),set()).add(row["split"])
    priority = ["train","dev","test","challenge"]
    bad = set()
    for a,b in edges+[(u,u) for u in owners]:
        for x in owners[a]:
            for y in owners[b]:
                if x != y:
                    bad.add((a,x) if priority.index(x)<priority.index(y) else (b,y))
    drop = {r["employee_id"] for r in rows if (normalize(r["clean"]),r["split"]) in bad}
    for r in rows:
        r["quarantined"] = r["employee_id"] in drop
    return [r for r in rows if not r["quarantined"]]
