
from itertools import product

from pgmpy.models import DiscreteBayesianNetwork
from pgmpy.factors.discrete import TabularCPD


# 1. Define the states for each variable

STATES = {
    "Difficulty1": ["Easy", "Hard"],
    "Difficulty2": ["Easy", "Hard"],
    "Difficulty3": ["Easy", "Hard"],
    "DaysRemaining": ["Limited", "Plenty"],
    "CurrentStress": ["Low", "High"],
    "Mastery": ["Low", "High"],
    "StudyAction": ["Intensive", "Light", "Rest"],
    "ExamSuccess": ["Low", "High"],
    "CrammingRisk": ["Low", "High"],
    "PostStudyStress": ["Low", "High"]
}


# 2. Helper function to create conditional CPTs

def create_binary_cpd(variable, parents, probability_function):
    """
    Creates a CPT for a binary variable.

    probability_function receives the states of the
    parent variables and returns P(variable = High).
    """

    parent_states = [STATES[parent] for parent in parents]

    combinations = list(product(*parent_states))

    probabilities_high = []

    for combination in combinations:
        probability = probability_function(*combination)
        probabilities_high.append(probability)

    probabilities_low = [
        1 - probability for probability in probabilities_high
    ]

    return TabularCPD(
        variable=variable,
        variable_card=2,
        values=[probabilities_low, probabilities_high],
        evidence=parents,
        evidence_card=[len(STATES[parent]) for parent in parents],
        state_names={
            variable: STATES[variable],
            **{
                parent: STATES[parent]
                for parent in parents
            }
        }
    )


# 3. Exam success probability

def exam_success_probability(
    difficulty1,
    difficulty2,
    difficulty3,
    days,
    mastery,
    action
):
    """
    Probability that the student achieves high exam success.
    """

    hard_concepts = [
        difficulty1,
        difficulty2,
        difficulty3
    ].count("Hard")

    probability = 0.45

    if mastery == "High":
        probability += 0.18
    else:
        probability -= 0.05

    if days == "Plenty":
        probability += 0.08

    probability -= hard_concepts * 0.07

    # Intensive studying is more beneficial when
    # the student has greater study needs.

    if action == "Intensive":
        probability += 0.02
        probability += hard_concepts * 0.04

        if mastery == "Low":
            probability += 0.04

        if days == "Limited":
            probability += 0.03

    elif action == "Light":
        probability += 0.04
        probability += hard_concepts * 0.015

        if mastery == "Low":
            probability += 0.01

    return max(0.05, min(0.95, probability))


# 4. Cramming risk probability

def cramming_risk_probability(
    difficulty1,
    difficulty2,
    difficulty3,
    days,
    mastery,
    action
):
    """
    Probability that the student experiences high
    last-minute cramming risk.
    """

    hard_concepts = [
        difficulty1,
        difficulty2,
        difficulty3
    ].count("Hard")

    probability = 0.12

    if days == "Limited":
        probability += 0.28

    if mastery == "Low":
        probability += 0.18

    probability += hard_concepts * 0.04

    # Intensive studying reduces cramming risk.

    if action == "Intensive":
        probability -= 0.02
        probability -= hard_concepts * 0.015

        if days == "Limited":
            probability -= 0.02

        if mastery == "Low":
            probability -= 0.01

    elif action == "Rest":
        probability += 0.06
        probability += hard_concepts * 0.02

        if days == "Limited":
            probability += 0.03

        if mastery == "Low":
            probability += 0.02

    return max(0.05, min(0.95, probability))


# 5. Post-study stress probability

def post_study_stress_probability(current_stress, action):
    """
    Probability of high stress after the selected
    study action.
    """

    probability = 0.12

    if current_stress == "High":
        probability += 0.32

    if action == "Intensive":

        if current_stress == "High":
            probability += 0.35
        else:
            probability += 0.08

    elif action == "Light":

        if current_stress == "High":
            probability += 0.15
        else:
            probability += 0.04

    else:

        if current_stress == "High":
            probability -= 0.20
        else:
            probability -= 0.10

    return max(0.05, min(0.95, probability))


# 6. Build the Bayesian network

def build_model():

    model = DiscreteBayesianNetwork([

        # Exam success dependencies
        ("Difficulty1", "ExamSuccess"),
        ("Difficulty2", "ExamSuccess"),
        ("Difficulty3", "ExamSuccess"),
        ("DaysRemaining", "ExamSuccess"),
        ("Mastery", "ExamSuccess"),
        ("StudyAction", "ExamSuccess"),

        # Cramming risk dependencies
        ("Difficulty1", "CrammingRisk"),
        ("Difficulty2", "CrammingRisk"),
        ("Difficulty3", "CrammingRisk"),
        ("DaysRemaining", "CrammingRisk"),
        ("Mastery", "CrammingRisk"),
        ("StudyAction", "CrammingRisk"),

        # Post-study stress dependencies
        ("CurrentStress", "PostStudyStress"),
        ("StudyAction", "PostStudyStress")
    ])

    # Root variable probability tables

    cpds = [
        TabularCPD(
            "Difficulty1",
            2,
            [[0.65], [0.35]],
            state_names={
                "Difficulty1": STATES["Difficulty1"]
            }
        ),

        TabularCPD(
            "Difficulty2",
            2,
            [[0.60], [0.40]],
            state_names={
                "Difficulty2": STATES["Difficulty2"]
            }
        ),

        TabularCPD(
            "Difficulty3",
            2,
            [[0.70], [0.30]],
            state_names={
                "Difficulty3": STATES["Difficulty3"]
            }
        ),

        TabularCPD(
            "DaysRemaining",
            2,
            [[0.40], [0.60]],
            state_names={
                "DaysRemaining": STATES["DaysRemaining"]
            }
        ),

        TabularCPD(
            "CurrentStress",
            2,
            [[0.60], [0.40]],
            state_names={
                "CurrentStress": STATES["CurrentStress"]
            }
        ),

        TabularCPD(
            "Mastery",
            2,
            [[0.50], [0.50]],
            state_names={
                "Mastery": STATES["Mastery"]
            }
        ),

        TabularCPD(
            "StudyAction",
            3,
            [[1 / 3], [1 / 3], [1 / 3]],
            state_names={
                "StudyAction": STATES["StudyAction"]
            }
        )
    ]

    # Conditional probability table for exam success

    cpds.append(
        create_binary_cpd(
            "ExamSuccess",
            [
                "Difficulty1",
                "Difficulty2",
                "Difficulty3",
                "DaysRemaining",
                "Mastery",
                "StudyAction"
            ],
            exam_success_probability
        )
    )

    # Conditional probability table for cramming risk

    cpds.append(
        create_binary_cpd(
            "CrammingRisk",
            [
                "Difficulty1",
                "Difficulty2",
                "Difficulty3",
                "DaysRemaining",
                "Mastery",
                "StudyAction"
            ],
            cramming_risk_probability
        )
    )

    # Conditional probability table for post-study stress

    cpds.append(
        create_binary_cpd(
            "PostStudyStress",
            [
                "CurrentStress",
                "StudyAction"
            ],
            post_study_stress_probability
        )
    )

    # Add all CPTs to the model

    model.add_cpds(*cpds)

    # Verify that the Bayesian network is valid

    assert model.check_model()

    return model


# 7. Test the model

if __name__ == "__main__":

    model = build_model()

    print("Bayesian network created successfully!")
    print("Number of variables:", len(model.nodes()))
    print("Number of edges:", len(model.edges()))

    print("\nVariables:")

    for variable in model.nodes():
        print("-", variable)

    print("\nModel validation:", model.check_model())
