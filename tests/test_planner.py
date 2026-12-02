
from datetime import datetime, timedelta

import pytest

from bayesian_network import build_model
from utility import evaluate_actions
from study_planner import (
    calculate_days_remaining,
    generate_study_plan,
    prioritize_concepts
)


# Test 1: Bayesian network is valid

def test_bayesian_network():

    model = build_model()

    assert model.check_model()
    assert len(model.nodes()) == 10
    assert len(model.edges()) == 14


# Test 2: Struggling student receives intensive study

def test_struggling_student():

    student = {
        "Difficulty1": "Hard",
        "Difficulty2": "Hard",
        "Difficulty3": "Hard",
        "DaysRemaining": "Limited",
        "CurrentStress": "High",
        "Mastery": "Low"
    }

    results, best_action = evaluate_actions(student)

    assert best_action["action"] == "Intensive"


# Test 3: Advanced student receives light review

def test_advanced_student():

    student = {
        "Difficulty1": "Easy",
        "Difficulty2": "Easy",
        "Difficulty3": "Easy",
        "DaysRemaining": "Plenty",
        "CurrentStress": "Low",
        "Mastery": "High"
    }

    results, best_action = evaluate_actions(student)

    assert best_action["action"] == "Light"


# Test 4: Burned out student receives rest

def test_burned_out_student():

    student = {
        "Difficulty1": "Easy",
        "Difficulty2": "Easy",
        "Difficulty3": "Easy",
        "DaysRemaining": "Plenty",
        "CurrentStress": "High",
        "Mastery": "High"
    }

    results, best_action = evaluate_actions(student)

    assert best_action["action"] == "Rest"


# Test 5: Changing difficulty changes the action

def test_difficulty_effect():

    student = {
        "Difficulty1": "Easy",
        "Difficulty2": "Easy",
        "Difficulty3": "Easy",
        "DaysRemaining": "Plenty",
        "CurrentStress": "Low",
        "Mastery": "High"
    }

    results, easy_action = evaluate_actions(student)

    student["Difficulty1"] = "Hard"
    student["Difficulty2"] = "Hard"
    student["Difficulty3"] = "Hard"

    results, hard_action = evaluate_actions(student)

    assert easy_action["action"] == "Light"
    assert hard_action["action"] == "Intensive"


# Test 6: Days remaining calculation

def test_days_remaining():

    exam_date = (
        datetime.now() + timedelta(days=5)
    ).strftime("%Y-%m-%d")

    assert calculate_days_remaining(exam_date) == 5


# Test 7: Reject past exam dates

def test_past_exam_date():

    exam_date = (
        datetime.now() - timedelta(days=1)
    ).strftime("%Y-%m-%d")

    with pytest.raises(ValueError):

        calculate_days_remaining(exam_date)


# Test 8: Difficult concepts are prioritized

def test_concept_priority():

    concepts = [
        "Clustering",
        "Bayesian Networks",
        "Dynamic Bayesian Networks"
    ]

    difficulties = [
        "Easy",
        "Hard",
        "Hard"
    ]

    prioritized = prioritize_concepts(
        concepts,
        difficulties
    )

    assert prioritized[0]["difficulty"] == "Hard"
    assert prioritized[1]["difficulty"] == "Hard"
    assert prioritized[2]["difficulty"] == "Easy"


# Test 9: Expected utility selects the best action

def test_maximum_expected_utility():

    student = {
        "Difficulty1": "Hard",
        "Difficulty2": "Easy",
        "Difficulty3": "Hard",
        "DaysRemaining": "Limited",
        "CurrentStress": "High",
        "Mastery": "Low"
    }

    results, best_action = evaluate_actions(student)

    maximum_utility = max(
        result["expected_utility"]
        for result in results
    )

    assert best_action["expected_utility"] == maximum_utility


# Test 10: Complete study plan generation

def test_study_plan():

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

    assert plan["action"] == "Intensive"
    assert plan["duration_hours"] == 5
    assert plan["days_remaining"] == 2
    assert len(plan["prioritized_concepts"]) == 3
