"""Create the aggregate-only local review archive. Never archive the repository."""
from pathlib import Path
import sys
from zipfile import ZipFile, ZIP_DEFLATED

APP = Path(__file__).resolve().parents[1] / "app"
sys.path.insert(0,str(APP))
from release import FILES, load

def build(destination):
    load()
    files = ["meridian_brand_logo.png",".streamlit/config.toml","requirements.txt","main.py","privacy.py",
             "release.py","views.py","navigation.py","charts.py","components.py","style.css"]
    files += ["data/"+name+".csv" for name in FILES]
    with ZipFile(destination,"w",ZIP_DEFLATED) as archive:
        for name in files:
            path = APP/name
            if path.resolve()!=path:
                raise ValueError("Unexpected linked package file")
            archive.write(path,"app/"+name)
    with ZipFile(destination) as archive:
        assert archive.testzip() is None
        assert set(archive.namelist())=={"app/"+f for f in files}
    print(f"Verified {len(files)} package files in {destination}")


if __name__=="__main__":
    build(APP.parent/"meridian-app.zip")
