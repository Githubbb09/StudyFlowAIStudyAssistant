"""Optional command-line entry point. Run the web UI with: streamlit run streamlit_app.py"""
from app.assistant import create_learning_assistant, get_saved_progress


def main():
    print("\n===== AI LEARNING ASSISTANT =====")
    print("1. Create a new learning plan")
    print("2. View saved learning progress")
    choice = input("Choose an option: ").strip()
    try:
        if choice == "1":
            topic = input("Learning topic: ").strip()
            level = input("Your level: ").strip()
            days = int(input("Duration in days: "))
            completed = int(input("Days completed: "))
            provider = input("Provider (Gemini/Offline demo): ").strip() or "Offline demo"
            progress = create_learning_assistant(topic, level, days, completed, provider)
        elif choice == "2":
            progress = get_saved_progress()
        else:
            print("Invalid choice")
            return
        print(f"\n{progress.plan.title} ({progress.plan.level})")
        for day in progress.plan.structure:
            print(f"Day {day.day}: {day.topic}\n{day.instructions}")
        print(f"\nProgress: {progress.progress_percentage:.1f}%")
    except Exception as exc:
        print(f"Could not complete the request: {exc}")


if __name__ == "__main__":
    main()
