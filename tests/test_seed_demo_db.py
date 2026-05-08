import importlib.util
from pathlib import Path


def test_seed_script_importable() -> None:
    script_path = Path(__file__).resolve().parents[1] / "scripts" / "seed_demo_db.py"
    spec = importlib.util.spec_from_file_location("seed_demo_db", script_path)

    assert spec is not None
    assert spec.loader is not None
