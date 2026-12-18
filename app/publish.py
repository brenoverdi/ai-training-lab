"""Build the Pages artifact only after validating the collection."""
import json
import shutil
import subprocess
import sys
from app.main import ROOT, read


def validate(boards):
    fresh = [s for s in boards.values() if not s.get("error")]
    if not any(s["items"] for s in fresh):
        raise RuntimeError("Sem anúncios novos na coleta. Publicação anterior preservada.")
    for key, board in boards.items():
        if board.get("error"):
            print(f"::warning::Falha em {key}. Confira a data do último sucesso.")
    print(sum(len(s["items"]) for s in fresh), "anúncios obtidos nos painéis disponíveis")


def main():
    result = subprocess.run([sys.executable, "-m", "app.main"], cwd=ROOT, timeout=180)
    if result.returncode not in (0, 2):
        raise SystemExit(result.returncode)
    validate(json.loads(read("data/boards.json")))
    site = ROOT / "site"
    site.mkdir(exist_ok=True)
    shutil.copyfile(ROOT / "index.html", site / "index.html")


if __name__ == "__main__":
    main()
