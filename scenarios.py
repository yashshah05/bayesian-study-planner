
import os

import pandas as pd
import matplotlib.pyplot as plt

from utility import evaluate_actions


# 1. Define student scenarios

SCENARIOS = {

    "Struggling Student": {
        "Difficulty1": "Hard",
        "Difficulty2": "Hard",
        "Difficulty3": "Hard",
        "DaysRemaining": "Limited",
        "CurrentStress": "High",
        "Mastery": "Low"
    },

    "Advanced Student": {
        "Difficulty1": "Easy",
        "Difficulty2": "Easy",
        "Difficulty3": "Easy",
        "DaysRemaining": "Plenty",
        "CurrentStress": "Low",
        "Mastery": "High"
    },

    "Average Student": {
        "Difficulty1": "Hard",
        "Difficulty2": "Easy",
        "Difficulty3": "Easy",
        "DaysRemaining": "Plenty",
        "CurrentStress": "Low",
        "Mastery": "High"
    },

    "Burned Out Student": {
        "Difficulty1": "Easy",
        "Difficulty2": "Easy",
        "Difficulty3": "Easy",
        "DaysRemaining": "Plenty",
        "CurrentStress": "High",
        "Mastery": "High"
    },

    "Last-Minute Student": {
        "Difficulty1": "Hard",
        "Difficulty2": "Hard",
        "Difficulty3": "Easy",
        "DaysRemaining": "Limited",
        "CurrentStress": "Low",
        "Mastery": "Low"
    }
}


# 2. Run student simulations

def run_scenarios():

    all_results = []

    for scenario_name, student_profile in SCENARIOS.items():

        print("\n" + "=" * 50)
        print(scenario_name.upper())
        print("=" * 50)

        for variable, value in student_profile.items():
            print(f"{variable}: {value}")

        results, best_action = evaluate_actions(
            student_profile
        )

        print("\nExpected Utility Comparison:")

        for result in results:

            print(
                f"{result['action']}: "
                f"{result['expected_utility']:.2f}"
            )

            all_results.append({
                "Scenario": scenario_name,
                "Action": result["action"],
                "ExpectedUtility": result["expected_utility"],
                "ExamSuccess": result["success_probability"],
                "CrammingRisk": result["cramming_probability"],
                "PostStudyStress": result["stress_probability"],
                "Recommended": (
                    result["action"] == best_action["action"]
                )
            })

        print(
            "\nRecommended Action:",
            best_action["action"]
        )

    return pd.DataFrame(all_results)


# 3. Generate expected utility comparison graph

def plot_expected_utilities(results):

    comparison = results.pivot(
        index="Scenario",
        columns="Action",
        values="ExpectedUtility"
    )

    comparison = comparison.reindex(
        columns=["Intensive", "Light", "Rest"]
    )

    comparison.plot(
        kind="bar",
        figsize=(12, 6),
        color=["tomato", "steelblue", "seagreen"]
    )

    plt.title("Expected Utility Across Student Scenarios")
    plt.xlabel("Student Scenario")
    plt.ylabel("Expected Utility")

    plt.axhline(0, color="black", linewidth=0.8)

    plt.xticks(rotation=20, ha="right")
    plt.legend(title="Study Action")
    plt.tight_layout()

    plt.savefig(
        "results/expected_utilities.png",
        dpi=300
    )

    plt.close()


# 4. Plot outcomes for recommended actions

def plot_recommended_outcomes(results):

    recommended = results[
        results["Recommended"] == True
    ].copy()

    recommended["ExamSuccess"] *= 100
    recommended["CrammingRisk"] *= 100
    recommended["PostStudyStress"] *= 100

    recommended = recommended.set_index("Scenario")

    recommended[
        [
            "ExamSuccess",
            "CrammingRisk",
            "PostStudyStress"
        ]
    ].plot(
        kind="bar",
        figsize=(12, 6),
        color=["seagreen", "orange", "tomato"]
    )

    plt.title("Predicted Outcomes of Recommended Actions")
    plt.xlabel("Student Scenario")
    plt.ylabel("Probability (%)")
    plt.ylim(0, 100)

    plt.xticks(rotation=20, ha="right")
    plt.legend()
    plt.tight_layout()

    plt.savefig(
        "results/scenario_comparison.png",
        dpi=300
    )

    plt.close()


# 5. Test the effect of concept difficulty

def test_concept_difficulty():

    difficulty_levels = [
        ["Easy", "Easy", "Easy"],
        ["Hard", "Easy", "Easy"],
        ["Hard", "Hard", "Easy"],
        ["Hard", "Hard", "Hard"]
    ]

    difficulty_results = []

    print("\n" + "=" * 50)
    print("CONCEPT DIFFICULTY EXPERIMENT")
    print("=" * 50)

    for difficulties in difficulty_levels:

        student = {
            "Difficulty1": difficulties[0],
            "Difficulty2": difficulties[1],
            "Difficulty3": difficulties[2],
            "DaysRemaining": "Plenty",
            "CurrentStress": "Low",
            "Mastery": "High"
        }

        results, best_action = evaluate_actions(student)

        hard_concepts = difficulties.count("Hard")

        print(
            f"\nHard Concepts: {hard_concepts}"
        )

        for result in results:

            print(
                f"{result['action']}: "
                f"{result['expected_utility']:.2f}"
            )

            difficulty_results.append({
                "HardConcepts": hard_concepts,
                "Action": result["action"],
                "ExpectedUtility": result["expected_utility"],
                "Recommended": (
                    result["action"] == best_action["action"]
                )
            })

        print(
            "Recommended Action:",
            best_action["action"]
        )

    return pd.DataFrame(difficulty_results)


# 6. Plot the concept difficulty experiment

def plot_difficulty_experiment(results):

    comparison = results.pivot(
        index="HardConcepts",
        columns="Action",
        values="ExpectedUtility"
    )

    comparison = comparison.reindex(
        columns=["Intensive", "Light", "Rest"]
    )

    comparison.plot(
        kind="line",
        marker="o",
        figsize=(10, 6),
        color=["tomato", "steelblue", "seagreen"]
    )

    plt.title("Effect of Concept Difficulty on Expected Utility")
    plt.xlabel("Number of Hard Concepts")
    plt.ylabel("Expected Utility")

    plt.xticks([0, 1, 2, 3])
    plt.legend(title="Study Action")
    plt.grid(alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        "results/difficulty_experiment.png",
        dpi=300
    )

    plt.close()


# 7. Run all experiments

if __name__ == "__main__":

    os.makedirs("results", exist_ok=True)

    scenario_results = run_scenarios()

    scenario_results.to_csv(
        "results/scenario_results.csv",
        index=False
    )

    plot_expected_utilities(scenario_results)
    plot_recommended_outcomes(scenario_results)

    difficulty_results = test_concept_difficulty()

    difficulty_results.to_csv(
        "results/difficulty_results.csv",
        index=False
    )

    plot_difficulty_experiment(difficulty_results)

    print("\n" + "=" * 50)
    print("ALL SIMULATIONS COMPLETED SUCCESSFULLY")
    print("=" * 50)

    print("\nResults saved in the results folder.")
