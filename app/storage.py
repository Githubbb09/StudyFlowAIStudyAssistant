import json
from pathlib import Path
from .models import UserProgress

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "progress.json"


def save_progress(progress: UserProgress, file_path: Path = DATA_FILE) -> None:
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(progress.model_dump_json(indent=4), encoding="utf-8")


def load_progress(file_path: Path = DATA_FILE) -> UserProgress:
    data = json.loads(file_path.read_text(encoding="utf-8"))
    return UserProgress.model_validate(data)
