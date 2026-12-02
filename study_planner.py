
from datetime import datetime, timedelta

from utility import evaluate_actions


# 1. Define study action durations

ACTION_DURATIONS = {
    "Intensive": 5,
    "Light": 1,
    "Rest": 0
}


# 2. Calculate days remaining before the exam

def calculate_days_remaining(exam_date):

    exam = datetime.strptime(
        exam_date,
        "%Y-%m-%d"
    ).date()

    today = datetime.now().date()

    days_remaining = (exam - today).days

    if days_remaining < 0:
        raise ValueError(
            "The exam date cannot be in the past."
        )

    return days_remaining


# 3. Create the student's Bayesian evidence

def create_student_profile(
    difficulties,
    exam_date,
    current_stress,
    mastery
):

    if len(difficulties) != 3:
        raise ValueError(
            "Exactly three concept difficulties are required."
        )

    days_remaining = calculate_days_remaining(exam_date)

    if days_remaining <= 3:
        time_category = "Limited"
    else:
        time_category = "Plenty"

    student_profile = {
        "Difficulty1": difficulties[0],
        "Difficulty2": difficulties[1],
        "Difficulty3": difficulties[2],
        "DaysRemaining": time_category,
        "CurrentStress": current_stress,
        "Mastery": mastery
    }

    return student_profile


# 4. Prioritize difficult concepts

def prioritize_concepts(concepts, difficulties):

    if len(concepts) != 3 or len(difficulties) != 3:
        raise ValueError(
            "Exactly three concepts and difficulties are required."
        )

    concept_list = []

    for i in range(len(concepts)):

        concept_list.append({
            "name": concepts[i],
            "difficulty": difficulties[i]
        })

    concept_list.sort(
        key=lambda concept: concept["difficulty"] == "Hard",
        reverse=True
    )

    return concept_list


# 5. Generate the personalized study plan

def generate_study_plan(
    course_name,
    exam_date,
    concepts,
    difficulties,
    current_stress,
    mastery
):

    days_remaining = calculate_days_remaining(exam_date)

    student_profile = create_student_profile(
        difficulties,
        exam_date,
        current_stress,
        mastery
    )

    results, best_action = evaluate_actions(
        student_profile
    )

    action = best_action["action"]

    duration = ACTION_DURATIONS[action]

    prioritized_concepts = prioritize_concepts(
        concepts,
        difficulties
    )

    if action == "Intensive":

        title = f"{course_name} - Intensive Study"

        description = (
            "Complete a five-hour intensive study session. "
            "Prioritize difficult concepts, complete practice "
            "questions, and review mistakes."
        )

    elif action == "Light":

        title = f"{course_name} - Light Review"

        description = (
            "Complete a one-hour review session. "
            "Focus on important concepts and practice "
            "active recall."
        )

    else:

        title = f"{course_name} - Rest Day"

        description = (
            "Take a rest day to reduce stress. "
            "Avoid intensive studying and prioritize recovery."
        )

    study_plan = {
        "course": course_name,
        "exam_date": exam_date,
        "days_remaining": days_remaining,
        "student_profile": student_profile,
        "action": action,
        "duration_hours": duration,
        "title": title,
        "description": description,
        "prioritized_concepts": prioritized_concepts,
        "expected_utility": best_action["expected_utility"],
        "success_probability": best_action["success_probability"],
        "cramming_probability": best_action["cramming_probability"],
        "stress_probability": best_action["stress_probability"],
        "all_results": results
    }

    return study_plan


# 6. Display the study plan

def display_study_plan(plan):

    print("\n" + "=" * 50)
    print("PERSONALIZED BAYESIAN STUDY PLAN")
    print("=" * 50)

    print(f"\nCourse: {plan['course']}")
    print(f"Exam Date: {plan['exam_date']}")
    print(f"Days Remaining: {plan['days_remaining']}")

    print("\nRecommended Action:", plan["action"])
    print("Study Duration:", plan["duration_hours"], "hours")

    print(
        f"Expected Utility: "
        f"{plan['expected_utility']:.2f}"
    )

    print(
        f"Exam Success: "
        f"{plan['success_probability']:.2%}"
    )

    print(
        f"Cramming Risk: "
        f"{plan['cramming_probability']:.2%}"
    )

    print(
        f"Post-study Stress: "
        f"{plan['stress_probability']:.2%}"
    )

    print("\nConcept Priority:")

    for i, concept in enumerate(
        plan["prioritized_concepts"],
        start=1
    ):

        print(
            f"{i}. {concept['name']} "
            f"({concept['difficulty']})"
        )

    print("\nStudy Instructions:")
    print(plan["description"])


# 7. Test the study planner

if __name__ == "__main__":

    exam_date = (
        datetime.now() + timedelta(days=2)
    ).strftime("%Y-%m-%d")

    plan = generate_study_plan(
        course_name="COSC 329",
        exam_date=exam_date,

        concepts=[
            "Bayesian Networks",
            "Dynamic Bayesian Networks",
            "Clustering"
        ],

        difficulties=[
            "Hard",
            "Hard",
            "Easy"
        ],

        current_stress="High",
        mastery="Low"
    )

    display_study_plan(plan)
