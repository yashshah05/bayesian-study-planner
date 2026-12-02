
from study_planner import (
    generate_study_plan,
    display_study_plan
)

from calendar_api import (
    connect_calendar,
    schedule_study_plan
)


# 1. Validate user input

def get_valid_input(prompt, valid_options):

    while True:

        answer = input(prompt).strip().capitalize()

        if answer in valid_options:
            return answer

        print(
            "Invalid input. Please enter one of:",
            ", ".join(valid_options)
        )


# 2. Collect student information

def collect_student_information():

    print("\n" + "=" * 55)
    print("PERSONALIZED BAYESIAN STUDY PLANNER")
    print("=" * 55)

    course_name = input(
        "\nEnter your course name: "
    ).strip()

    exam_date = input(
        "Enter your exam date (YYYY-MM-DD): "
    ).strip()

    concepts = []
    difficulties = []

    print("\nEnter three concepts from your course.")

    for i in range(3):

        concept = input(
            f"\nConcept {i + 1} name: "
        ).strip()

        difficulty = get_valid_input(
            "Difficulty (Easy/Hard): ",
            ["Easy", "Hard"]
        )

        concepts.append(concept)
        difficulties.append(difficulty)

    current_stress = get_valid_input(
        "\nCurrent stress level (Low/High): ",
        ["Low", "High"]
    )

    mastery = get_valid_input(
        "Current mastery level (Low/High): ",
        ["Low", "High"]
    )

    return {
        "course_name": course_name,
        "exam_date": exam_date,
        "concepts": concepts,
        "difficulties": difficulties,
        "current_stress": current_stress,
        "mastery": mastery
    }


# 3. Display expected utility for every action

def display_action_comparison(plan):

    print("\n" + "=" * 55)
    print("BAYESIAN DECISION ANALYSIS")
    print("=" * 55)

    for result in plan["all_results"]:

        print(f"\nAction: {result['action']}")

        print(
            f"Expected Utility: "
            f"{result['expected_utility']:.2f}"
        )

        print(
            f"Exam Success: "
            f"{result['success_probability']:.2%}"
        )

        print(
            f"Cramming Risk: "
            f"{result['cramming_probability']:.2%}"
        )

        print(
            f"Post-study Stress: "
            f"{result['stress_probability']:.2%}"
        )


# 4. Schedule the recommended study action

def add_plan_to_calendar(plan):

    confirmation = get_valid_input(
        "\nAdd this study plan to Google Calendar? (Yes/No): ",
        ["Yes", "No"]
    )

    if confirmation == "No":

        print("\nStudy plan was not added to Google Calendar.")
        return

    print("\nConnecting to Google Calendar...")

    service = connect_calendar()

    print("Google Calendar connected successfully!")

    event = schedule_study_plan(service, plan)

    if event is not None:

        print("\nYour study plan has been scheduled.")

    else:

        print(
            "\nUnable to schedule the recommended study block."
        )


# 5. Main application

def main():

    while True:

        try:

            student_information = collect_student_information()

            plan = generate_study_plan(
                course_name=student_information["course_name"],
                exam_date=student_information["exam_date"],
                concepts=student_information["concepts"],
                difficulties=student_information["difficulties"],
                current_stress=student_information["current_stress"],
                mastery=student_information["mastery"]
            )

            display_action_comparison(plan)

            display_study_plan(plan)

            add_plan_to_calendar(plan)

        except ValueError as error:

            print("\nInput error:", error)

        except Exception as error:

            print("\nAn error occurred:", error)

        again = get_valid_input(
            "\nWould you like to generate another study plan? (Yes/No): ",
            ["Yes", "No"]
        )

        if again == "No":

            print("\nThank you for using Bayesian Study Planner!")
            break


# 6. Run the application

if __name__ == "__main__":

    main()
