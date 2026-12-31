import os
from dotenv import load_dotenv
from .models import LearningDay, LearningPlan

load_dotenv()


def generate_sample_plan(topic: str, level: str, days: int) -> LearningPlan:
    """Create a predictable local plan for development without an API call."""
    topics = [
        f"Understand the foundations of {topic}",
        f"Learn the core concepts of {topic}",
        f"Practice basic {topic} exercises",
        f"Work with a small {topic} example",
        f"Explore common mistakes in {topic}",
        f"Build a mini-project using {topic}",
        f"Review and improve your {topic} skills",
    ]
    structure = [
        LearningDay(
            day=index + 1,
            topic=topics[index % len(topics)],
            instructions=f"Study the key ideas, write short notes, and complete one practical exercise about {topics[index % len(topics)].lower()}.",
        )
        for index in range(days)
    ]
    return LearningPlan(
        title=f"{topic.title()} Learning Plan",
        level=level,
        days=days,
        structure=structure,
    )


def generate_learning_plan(topic: str, level: str, days: int, provider: str = "Gemini") -> LearningPlan:
    if not topic.strip():
        raise ValueError("Please enter a learning topic")
    if days < 1 or days > 30:
        raise ValueError("Choose a duration between 1 and 30 days")

    if provider == "Offline demo":
        return generate_sample_plan(topic, level, days)

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing. Add it to your .env file or select Offline demo.")

    from google import genai

    client = genai.Client(api_key=api_key)
    prompt = (
        "Create a practical beginner-friendly learning plan. "
        f"Topic: {topic}. Level: {level}. Duration: exactly {days} days. "
        "Return exactly the requested number of days. Each day needs a concise topic and actionable instructions."
    )
    response = client.models.generate_content(
        model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_schema": LearningPlan,
        },
    )
    if not response.text:
        raise ValueError("The AI provider returned an empty response")

    plan = LearningPlan.model_validate_json(response.text)
    if plan.days != days or len(plan.structure) != days:
        raise ValueError("The AI returned a plan with an incorrect number of days. Please try again.")
    return plan
