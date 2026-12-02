
from itertools import product

from pgmpy.inference import VariableElimination

from bayesian_network import build_model, STATES


# 1. Define the utility values

SUCCESS_REWARD = 100
CRAMMING_PENALTY = 35
STRESS_PENALTY = 25

ACTIONS = ["Intensive", "Light", "Rest"]


# 2. Calculate expected utility for one action

def calculate_expected_utility(inference, student_profile, action):

    # Add the selected action to the student's evidence
    evidence = student_profile.copy()
    evidence["StudyAction"] = action

    # Query the Bayesian network for all three outcomes
    result = inference.query(
        variables=[
            "ExamSuccess",
            "CrammingRisk",
            "PostStudyStress"
        ],
        evidence=evidence,
        show_progress=False
    )

    expected_utility = 0
    probability_success = 0
    probability_cramming = 0
    probability_stress = 0

    # Calculate expected utility across all possible outcomes
    outcome_states = [
        STATES["ExamSuccess"],
        STATES["CrammingRisk"],
        STATES["PostStudyStress"]
    ]

    for indices in product(range(2), repeat=3):

        success = outcome_states[0][indices[0]]
        cramming = outcome_states[1][indices[1]]
        stress = outcome_states[2][indices[2]]

        probability = result.values[indices]

        # Utility for this particular combination of outcomes
        utility = 0

        if success == "High":
            utility += SUCCESS_REWARD

        if cramming == "High":
            utility -= CRAMMING_PENALTY

        if stress == "High":
            utility -= STRESS_PENALTY

        expected_utility += probability * utility

        # Track individual outcome probabilities
        if success == "High":
            probability_success += probability

        if cramming == "High":
            probability_cramming += probability

        if stress == "High":
            probability_stress += probability

    return {
        "action": action,
        "expected_utility": expected_utility,
        "success_probability": probability_success,
        "cramming_probability": probability_cramming,
        "stress_probability": probability_stress
    }


# 3. Compare all available actions

def evaluate_actions(student_profile):

    required_variables = [
        "Difficulty1",
        "Difficulty2",
        "Difficulty3",
        "DaysRemaining",
        "CurrentStress",
        "Mastery"
    ]

    # Check that the student profile is complete
    for variable in required_variables:

        if variable not in student_profile:
            raise ValueError(f"Missing student information: {variable}")

        if student_profile[variable] not in STATES[variable]:
            raise ValueError(
                f"Invalid value for {variable}: "
                f"{student_profile[variable]}"
            )

    model = build_model()
    inference = VariableElimination(model)

    results = []

    # Evaluate every possible study action
    for action in ACTIONS:

        result = calculate_expected_utility(
            inference,
            student_profile,
            action
        )

        results.append(result)

    # Select the action with the highest expected utility
    best_action = max(
        results,
        key=lambda result: result["expected_utility"]
    )

    return results, best_action


# 4. Test the utility calculations

if __name__ == "__main__":

    # Example student profile
    student = {
        "Difficulty1": "Hard",
        "Difficulty2": "Hard",
        "Difficulty3": "Easy",
        "DaysRemaining": "Limited",
        "CurrentStress": "High",
        "Mastery": "Low"
    }

    results, best_action = evaluate_actions(student)

    print("\nSTUDENT PROFILE")
    print("----------------------------")

    for variable, value in student.items():
        print(f"{variable}: {value}")

    print("\nEXPECTED UTILITY COMPARISON")
    print("----------------------------")

    for result in results:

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

    print("\nRECOMMENDED STUDY ACTION")
    print("----------------------------")
    print(best_action["action"])
