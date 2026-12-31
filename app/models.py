from pydantic import BaseModel, Field


class LearningDay(BaseModel):
    day: int
    topic: str
    instructions: str


class LearningPlan(BaseModel):
    title: str
    level: str
    days: int = Field(ge=0)
    structure: list[LearningDay]


class UserProgress(BaseModel):
    plan: LearningPlan
    completed_days: int = Field(ge=0)
    progress_percentage: float = Field(ge=0, le=100)
