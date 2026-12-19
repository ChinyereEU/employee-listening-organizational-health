"""Run with python3.12 -B ai/phase3/run.py from the project root."""
import argparse
import os
for lib in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","VECLIB_MAXIMUM_THREADS","MKL_NUM_THREADS"):
    os.environ[lib]="1"
import csv
import hashlib
import subprocess
import sys
from importlib.metadata import version
from pathlib import Path
from collections import Counter
import re
from challenge import challenge
from generate import generate, THEMES, TONES, SEED
from models import Pipeline, evaluate, available
from safety import audit, quarantine, redact
from tests import verify, verify_fit, verify_release

PRIVATE = Path("ai/outputs/private/phase3")
OUT = Path("ai/outputs/phase3")
SOURCE = Path("data/processed/survey_responses.csv")
LEGACY = Path("ai/outputs/private/synthetic_employee_comments.csv")


def read(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def save(name,rows,private=False):
    path = (PRIVATE if private else OUT)/(name+".csv")
    assert rows
    if not private:
        assert not set(rows[0]) & {"employee_id","id","text","clean","themes","families","comment"}
    with path.open("w",newline="",encoding="utf-8") as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main(baseline_only=False):
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    for folder in [OUT,PRIVATE]:
        folder.mkdir(exist_ok=True,parents=True)
    assert PRIVATE.resolve()==Path.cwd()/PRIVATE
    subprocess.run(["git","check-ignore","-q",str(PRIVATE/"predictions.csv")],check=True)
    source_hash = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    survey = [r for r in read(SOURCE) if r["usable_response"]=="TRUE"]
    generated = generate(survey)
    for r in generated:
        r["clean"],kinds = redact(r["text"])
        r["pii"]="|".join(kinds)
    kept = quarantine(generated)
    train = [r for r in kept if r["split"]=="train"]
    dev = [r for r in kept if r["split"]=="dev"]
    fitted = {}
    for name in (["tfidf"] if baseline_only else available()):
        model = Pipeline(name)
        model.fit([r["text"] for r in train],[r["themes"] for r in train],[r["sentiment"] for r in train])
        model.calibrate_review([r["text"] for r in dev])
        verify_fit(model,train,dev)
        fitted[name] = model

    # Never let a challenge match influence the fitted sample. Overlap fails QA.
    cases = challenge()
    for r in cases:
        r["clean"],kinds = redact(r["text"])
        r["pii"]="|".join(kinds)
        r["quarantined"] = False
    rows = generated+cases
    kept += cases
    save("comments_v2",generated,True)
    save("challenge",cases,True)
    # A clean checkout may lack the private original. Reproduce in a new
    # private location without changing the legacy generator or its output.
    if LEGACY.exists():
        legacy = read(LEGACY)
    else:
        from importlib.util import module_from_spec, spec_from_file_location
        spec = spec_from_file_location("legacy_generator","ai/nlp/01_generate_employee_comments.py")
        generator = module_from_spec(spec)
        spec.loader.exec_module(generator)
        destination = PRIVATE/"legacy_replica.csv"
        generator.OUTPUT_PATH = destination
        generator.main()
        legacy = read(destination)
    assert len(legacy)==4344 and len({r["synthetic_comment"] for r in legacy})==51
    audits = [audit([r["synthetic_comment"] for r in legacy],"original_ai")[0]]
    audits += [audit([r["clean"] for r in group],name)[0] for group,name in
               [(generated,"v2"),(cases,"challenge")]]
    save("duplicates",audits)
    sets = {s:[r for r in kept if r["split"]==s] for s in ("train","dev","test","challenge")}
    save("partitions",[dict(split=s,rows=len(group),employees=len({r["employee_id"] for r in group if r["employee_id"]}),
            quarantined=sum(r["split"]==s and r["quarantined"] for r in rows),
            multi_theme=sum("|" in r["themes"] for r in group),
            min_words=min(len(r["text"].split()) for r in group),max_words=max(len(r["text"].split()) for r in group))
            for s,group in sets.items()])
    predictions,metrics,classes,errors,weights = [],[],[],[],[]
    for name,model in fitted.items():
        if name=="tfidf":
            vocab = model.features.vectorizer.get_feature_names_out()
            for label,coef in list(zip(THEMES,[m.coef_[0] for m in model.theme.estimators_]))+list(
                    zip(model.tone.classes_,model.tone.coef_)):
                for j in coef.argsort()[-10:][::-1]:
                    weights.append(dict(label=label,term=vocab[j],coefficient=coef[j]))
        for split in ["test","challenge"]:
            group = sets[split]
            scores = model.review([r["text"] for r in group])
            result = [dict(**r,model=name,**p) for r,p in zip(group,scores)]
            predictions.extend(result)
            evaluate(result,name,split,model.threshold,metrics,classes)
            counts = Counter((r["sentiment"],r["predicted_sentiment"]) for r in result)
            for a in TONES:
                for b in TONES:
                    errors.append(dict(model=name,split=split,reference=a,prediction=b,count=counts[a,b]))
        if name=="tfidf":
            baseline = model
    # Probe neutral suggestions separately. The regex defines an evaluation
    # slice only and is never visible to either classifier.
    probes = []
    for name in fitted:
        subset = [r for r in predictions if r["model"]==name and r["split"]=="test"
                  and r["sentiment"]=="neutral" and
                  re.search(r"\b(?:could we|can we|can i|would a)\b",r["clean"],re.I)]
        assert len({r["employee_id"] for r in subset})>=20
        probes.append(dict(model=name,split="test",n=len(subset),
                           neutral_rate=sum(r["predicted_sentiment"]=="neutral" for r in subset)/len(subset),
                           negative_rate=sum(r["predicted_sentiment"]=="negative" for r in subset)/len(subset)))
    save("neutral_requests",probes)
    save("predictions",predictions,True)
    save("metrics",metrics)
    save("review_performance",[
        dict(model=m["model"],split=m["split"],
             decision="auto_accepted" if m["scope"]=="accepted" else "flagged",
             n=m["n"],coverage=m["n"]/len(sets[m["split"]]),human_verified_n=0,
             theme_macro_f1=m["theme_macro_f1"],theme_micro_f1=m["theme_micro_f1"],
             subset_accuracy=m["subset_accuracy"],sentiment_macro_f1=m["sentiment_macro_f1"],
             sentiment_accuracy=m["sentiment_accuracy"])
        for m in metrics if m["scope"] in ("accepted","review")])
    save("class_scores",classes)
    save("sentiment_confusion",errors,True)
    save("tfidf_terms",weights,True)
    packages = ["numpy","scipy","scikit-learn","joblib","threadpoolctl"]
    if "vectors" in fitted:
        packages += ["spacy","en_core_web_md"]
    save("manifest",[dict(seed=SEED,python=sys.version.split()[0],source_sha256=source_hash,
          pretrained_model="en_core_web_md" if "vectors" in fitted else "none",
          pretrained_version=version("en_core_web_md") if "vectors" in fitted else "",
          **{p:version(p) for p in packages})])
    verify(rows,sets,predictions,baseline,save)
    subprocess.run(["Rscript","--vanilla","ai/phase3/report.R"],check=True)
    verify_release(OUT,PRIVATE,read,rows,fitted)
    print("Phase 3 complete:",", ".join(fitted))


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline-only",action="store_true",help="Skip optional spaCy model")
    main(parser.parse_args().baseline_only)
