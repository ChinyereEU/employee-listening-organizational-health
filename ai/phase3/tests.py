"""Checks executed by run.py. No fixtures carry actual employee information."""
from itertools import combinations
from collections import Counter
from challenge import LABELS, CASES
from generate import THEMES, TONES, BANK, FAMILIES
from safety import audit, normalize, redact, quarantine


def verify(rows, sets, predictions, model, save):
    planted = {"name":"My name is Avery Example","employee":"EMP009987",
               "email":"case.test+qa@example.invalid","phone":"+1 (202) 555-0146",
               "address":"123 Fiction Lane","ssn":"000-12-3456",
               "url":"https://example.invalid/qa"}
    tests = []
    for key,token in planted.items():
        text,hits = redact("Contact details: "+token+". Please follow up.")
        assert token not in text and key in hits and redact(text)[0]==text
        assert model.review([token])[0]["reason"]=="pii"
        tests.append(dict(category=key,planted=1,redacted=1))
    repeated = " / ".join(planted.values())
    masked,types = redact(repeated)
    assert set(types)==set(planted) and all(t not in masked for t in planted.values())
    assert not redact("My team has 12 projects and 3 days left.")[1]
    assert model.review([""])[0]["review"]
    save("redaction_checks",tests)
    assert len({r["id"] for r in rows})==len(rows)
    linked = [r for r in rows if r["employee_id"]]
    assert len({(r["employee_id"],r["wave"]) for r in linked})==len(linked)==4344
    assert len(sets["challenge"])==84 and LABELS==TONES
    assert all(r["synthetic"] and r["sentiment"] in TONES and
               set(r["themes"].split("|"))<=set(THEMES) for r in rows)
    assert all(set(map(int,r["families"].split("|")))<=set(FAMILIES[r["split"]]) for r in linked)
    for left,right in combinations(sets.values(),2):
        for col in ["employee_id","families","clean"]:
            def values(group):
                return {v for r in group for v in r[col].split("|") if v}
            assert not values(left)&values(right)
    clauses = [x for f in BANK for t in f for x in t]
    clauses.extend(x for scenarios in CASES.values() for g in scenarios for x in g.split("|"))
    # Check building blocks independently of prefixes and clause combinations.
    assert len(set(map(normalize,clauses)))==210 and not audit(clauses,"clauses")[1]
    clean = [r for group in sets.values() for r in group]
    _,edges = audit([r["clean"] for r in clean],"retained")
    owner = {normalize(r["clean"]):r["split"] for r in clean}
    assert all(owner[normalize(r["clean"])]==r["split"] for r in clean)
    assert all(owner[a]==owner[b] for a,b in edges)
    a = "the three afternoon calls leave no time for my own work"
    toy = [dict(clean=a,employee_id="A",split="train"),
           dict(clean="another wave",employee_id="A",split="train"),
           dict(clean=a+" today",employee_id="B",split="test")]
    assert quarantine(toy)==toy[-1:]
    assert set(model.features.vectorizer.vocabulary_)==set(
        term for r in sets["train"] for term in model.features.vectorizer.build_analyzer()(r["clean"]))
    assert all(r["split"] in ("test","challenge") and
               r["review"]==bool(r["reason"]) for r in predictions)
    # Every qualitative score shown next to a quantitative score must be
    # reproducible using text only, with no access to the original row.
    sample = sets["test"][:30]
    replay = model.review([r["text"] for r in sample])
    stored = {r["id"]:r for r in predictions if r["model"]=="tfidf"}
    for item,pred in zip(sample,replay):
        assert all(stored[item["id"]][field]==pred[field] for field in pred)
    for tag in {r["model"] for r in predictions}:
        assert Counter(r["id"] for r in predictions if r["model"]==tag)==Counter(
            r["id"] for s in ("test","challenge") for r in sets[s])
    print("Passed identity, text, family, vocabulary, quarantine, redaction and review checks.")


def verify_fit(model, train, dev):
    """Independently reconstruct training parameters and development-only cutoff."""
    import numpy as np
    from sklearn.linear_model import LogisticRegression
    from generate import SEED
    assert all(r["split"]=="train" for r in train) and all(r["split"]=="dev" for r in dev)
    X = model.features.transform([r["clean"] for r in train])
    for j,estimator in enumerate([*model.theme.estimators_,model.tone]):
        y = ([int(THEMES[j] in r["themes"].split("|")) for r in train]
             if j<len(THEMES) else [r["sentiment"] for r in train])
        ref = LogisticRegression(C=4,max_iter=1000,class_weight="balanced",random_state=SEED).fit(X,y)
        np.testing.assert_allclose(estimator.coef_,ref.coef_,atol=1e-10)
        np.testing.assert_allclose(estimator.intercept_,ref.intercept_,atol=1e-10)
    margins = [p["confidence"] for p in model.predict([r["clean"] for r in dev])]
    assert model.threshold==float(np.percentile(margins,25))


def verify_release(out,private,read,rows,fitted):
    """Only named aggregate artifacts may leave the private tree."""
    import subprocess
    from importlib.metadata import version
    allowed = {"class_scores","duplicates","manifest","metrics","neutral_requests","partitions",
               "redaction_checks","review_by_wave","review_performance","sentiment_by_wave","themes_by_wave"}
    charts = {"model_comparison.png","theme_f1.png"}
    assert {p.name for p in out.iterdir() if p.name!=".DS_Store"}==charts|{n+".csv" for n in allowed}
    forbidden = {"id","employee_id","text","clean","comment","themes","families","reason","term",
                 "predicted_themes","predicted_sentiment","sentiment","confidence","clause_tones"}
    sensitive = {r[key].lower() for r in rows for key in ("employee_id","id","text","clean") if r[key]}
    for path in out.glob("*.csv"):
        data = read(path)
        assert data and not forbidden.intersection(data[0])
        for row in data:
            assert all(value.lower() not in sensitive for value in row.values())
    for name in charts:
        data = (out/name).read_bytes()
        assert data.startswith(b"\x89PNG") and len(data)>1000
        pos = 8
        while pos<len(data):
            assert data[pos+4:pos+8] in (b"IHDR",b"IDAT",b"IEND",b"pHYs",b"bKGD",b"sRGB",b"gAMA",b"cHRM")
            pos += int.from_bytes(data[pos:pos+4],"big")+12
    for path in private.glob("*"):
        subprocess.run(["git","check-ignore","-q",str(path)],check=True)
    manifest = read(out/"manifest.csv")[0]
    if "vectors" in fitted:
        meta = fitted["vectors"].features.nlp.meta
        assert manifest["pretrained_model"]==meta["lang"]+"_"+meta["name"]=="en_core_web_md"
        assert manifest["pretrained_version"]==meta["version"]==version("en_core_web_md")=="3.8.0"
    else:
        assert manifest["pretrained_model"]=="none" and not manifest["pretrained_version"]
    decisions = read(out/"review_performance.csv")
    for model in fitted:
        for split in ("challenge","test"):
            part = [r for r in decisions if r["model"]==model and r["split"]==split]
            assert {r["decision"] for r in part}=={"auto_accepted","flagged"}
            assert sum(int(r["n"]) for r in part)==sum(r["split"]==split and not r["quarantined"] for r in rows)
            assert abs(sum(float(r["coverage"]) for r in part)-1)<1e-10
            assert all(r["human_verified_n"]=="0" for r in part)
    print("Passed manifest, coverage, aggregate export and private artifact checks.")
