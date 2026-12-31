def calculate_progress(completed_days: int, total_days: int) -> float:
    if total_days <= 0:
        raise ValueError("Total days must be positive")
    if completed_days < 0:
        raise ValueError("Completed days cannot be negative")
    if completed_days > total_days:
        raise ValueError("Completed days cannot exceed total days")
    return round((completed_days / total_days) * 100, 2)
