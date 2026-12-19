"""Pinned bytes from the reviewed Git release. No path is derived from UI state."""
import hashlib
from io import BytesIO
from pathlib import Path
import pandas as pd
from privacy import require, validate, InvalidRelease

DATA = Path(__file__).resolve().parent / "data"
FILES = {
    "organizational_scores": "d124065e595f1fed82c9dda4d19bedabb70f23837afa82ce83248d4cf86f112a",
    "participation": "b72a8a2d5c67f442eb612893859aa7de322fb8a1965bcde7ce39c88c7092b1e7",
    "validation": "cacfb320d0a9f075ead5277c96967434f2771723d6a50e5cbda7ecd4bbf3a544",
    "wave_adjusted_model": "e8c853f577e4ba1659f3ab7fe9818233cc661d9c449b13651ec90145b0fe50ec",
    "measurement": "8126a694fa988e7652489d80932e3a0aedec3389e1eb607c7ae205248f1e1e82",
    "factor_similarity": "dc5e01d68c4fe039a0c59628a938e15c085659bce0215cc849e49e056dc55fc0",
    "factor_loadings": "69253d3be9e5e78eef215ced715682c89e88b41ce06bf78e42c71d813d44c3c5",
    "intent_to_stay_associations": "397f1675f7f60f6d0b59faa7d772858c04175bdaf0902fa0f30e057a0e5a915a",
    "themes_by_wave": "1836d1576abb4290e09cadcaeeb52f58c3b1c1f9e4078bc4ab02170a70cb51e9",
    "sentiment_by_wave": "03caf5b587433fd6deb445e9a6c7406596888aa2dcc737ae071097f3e289de7c",
    "review_by_wave": "8ac35e4ece6ce54f07ef9ac5d1743597d3d29da8571a9d77180fdf954beb4ec7",
    "review_performance": "faf98066e654c2e40d25cdecd5ea52fff5ebe8b9fad3868d880902055dc5c6a2",
    "metrics": "f7f09ef3cd8a2917b65c64f826085391c45763d5203595f28d7d9d4bc1961370",
    "class_scores": "6982fd1e99c44531c125aadbb2fdc58fe606ac8da8c6ad552d7d6b712b902394",
}


def load(root=DATA):
    try:
        require(not root.is_symlink())
        require({p.name for p in root.iterdir() if p.name!=".DS_Store"} ==
                {name+".csv" for name in FILES})
        tables = {}
        for name,digest in FILES.items():
            path = root / (name+".csv")
            require(path.is_file() and not path.is_symlink())
            data = path.read_bytes()
            require(hashlib.sha256(data).hexdigest()==digest)
            tables[name] = pd.read_csv(BytesIO(data),float_precision="round_trip")
        validate(tables)
        return tables
    except (OSError, KeyError, ValueError, TypeError) as exc:
        raise InvalidRelease("Restore the approved aggregate snapshot.") from exc
