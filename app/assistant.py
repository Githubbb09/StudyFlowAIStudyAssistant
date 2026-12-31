from .ai_service import generate_learning_plan
from .models import UserProgress
from .storage import DATA_FILE, load_progress, save_progress
from .tools import calculate_progress


def create_learning_assistant(topic: str, level: str, days: int, completed_days: int, provider: str = "Gemini") -> UserProgress:
    plan = generate_learning_plan(topic, level, days, provider)
    percentage = calculate_progress(completed_days, plan.days)
    progress = UserProgress(
        plan=plan,
        completed_days=completed_days,
        progress_percentage=percentage,
    )
    save_progress(progress, DATA_FILE)
    return progress


def get_saved_progress() -> UserProgress:
    return load_progress(DATA_FILE)


def update_saved_progress(progress: UserProgress, completed_days: int) -> UserProgress:
    percentage = calculate_progress(completed_days, progress.plan.days)
    updated = progress.model_copy(update={
        "completed_days": completed_days,
        "progress_percentage": percentage,
    })
    save_progress(updated, DATA_FILE)
    return updated
