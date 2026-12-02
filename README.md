# Bayesian Study Planner

**Author:** Yash Shah  
**Course:** COSC 329  
**Language:** Python

## 1. Project Overview

The Bayesian Study Planner I created is a personalized study planning system that uses a Bayesian network and maximum expected utility to recommend study actions for students. The system considers the difficulty of three course concepts, the student's current mastery, stress level, and the number of days remaining before an exam and then makes a planning decsion for the student. 

The recommended study action is integrated with Google Calendar, allowing students to automatically schedule study sessions based on their availability.

## 2. Project Objectives

- Personalize study recommendations based on student circumstances.
- Maximize predicted exam success.
- Minimize last-minute cramming and study-related stress.
- Use Bayesian inference to evaluate uncertain outcomes.
- Automatically schedule recommended study sessions through Google Calendar.

## 3. Bayesian Network

The Bayesian network contains 10 variables and 14 directed edges.

| Variable | Possible States |
|---|---|
| Difficulty1 | Easy, Hard |
| Difficulty2 | Easy, Hard |
| Difficulty3 | Easy, Hard |
| DaysRemaining | Limited, Plenty |
| CurrentStress | Low, High |
| Mastery | Low, High |
| StudyAction | Intensive, Light, Rest |
| ExamSuccess | Low, High |
| CrammingRisk | Low, High |
| PostStudyStress | Low, High |

The three difficulty variables, days remaining, mastery, and study action influence exam success and cramming risk. Current stress and study action influence post-study stress.

## 4. Conditional Probability Tables

The conditional probability tables were handcrafted based on assumptions about student learning and study behaviour.

### Prior Probabilities

| Variable | First State | Second State |
|---|---:|---:|
| Difficulty1 | Easy: 0.65 | Hard: 0.35 |
| Difficulty2 | Easy: 0.60 | Hard: 0.40 |
| Difficulty3 | Easy: 0.70 | Hard: 0.30 |
| DaysRemaining | Limited: 0.40 | Plenty: 0.60 |
| CurrentStress | Low: 0.60 | High: 0.40 |
| Mastery | Low: 0.50 | High: 0.50 |

The three study actions are assigned equal prior probabilities of 1/3. Each action is subsequently entered as evidence when comparing expected utilities.

### Exam Success

The base probability of high exam success is 0.45.

- High mastery increases the probability by 0.18.
- Low mastery decreases the probability by 0.05.
- Plenty of preparation time increases the probability by 0.08.
- Each difficult concept decreases the probability by 0.07.
- Intensive studying increases exam success, with additional benefits for difficult concepts, low mastery, and limited preparation time.
- Light studying provides a smaller improvement.
- Rest provides no additional exam-success benefit.

### Cramming Risk

The base probability of high cramming risk is 0.12.

- Limited preparation time increases the probability by 0.28.
- Low mastery increases the probability by 0.18.
- Each difficult concept increases the probability by 0.04.
- Intensive studying reduces cramming risk.
- Light studying leaves the baseline cramming risk unchanged.
- Rest increases cramming risk, particularly when preparation time is limited.

### Post-Study Stress

The base probability of high post-study stress is 0.12.

- High current stress increases the probability by 0.32.
- Intensive studying increases stress by 0.35 for highly stressed students and 0.08 for students with low stress.
- Light studying increases stress by 0.15 for highly stressed students and 0.04 for students with low stress.
- Rest decreases stress by 0.20 for highly stressed students and 0.10 for students with low stress.

All outcome probabilities are restricted to the interval from 0.05 to 0.95. The complementary probability is used for the Low outcome.

These probabilities are illustrative assumptions rather than parameters learned from real student data. The complete probability functions and CPT generation are implemented in `bayesian_network.py`.

## 5. Bayesian Inference

The system uses the Variable Elimination algorithm provided by the pgmpy library.

The evidence variables are:

- Difficulty1
- Difficulty2
- Difficulty3
- DaysRemaining
- CurrentStress
- Mastery
- StudyAction

The query variables are:

- ExamSuccess
- CrammingRisk
- PostStudyStress

For each possible study action, the system calculates the joint probability distribution of the three query variables given the student's evidence.

## 6. Study Actions

| Action | Description |
|---|---|
| Intensive | Schedule a five-hour intensive study session. |
| Light | Schedule a one-hour review session. |
| Rest | Create an all-day rest reminder without scheduling a study session. |

Difficult concepts are prioritized when generating the study plan.

## 7. Utility Function

The utility function rewards exam success while penalizing cramming risk and post-study stress.

U = 100S - 35C - 25T

Where:

- S = 1 if exam success is High, otherwise 0.
- C = 1 if cramming risk is High, otherwise 0.
- T = 1 if post-study stress is High, otherwise 0.

Exam success receives the largest weight because academic performance is the primary objective. Cramming risk and post-study stress receive negative weights to account for student well-being.

The expected utility of each action is calculated by multiplying the utility of each possible outcome combination by its conditional probability and summing the results.

The action with the maximum expected utility is selected.

## 8. Simulation Results

Five student scenarios were simulated to evaluate the decision-making system.

| Scenario | Intensive EU | Light EU | Rest EU | Recommended Action |
|---|---:|---:|---:|---|
| Struggling Student | -0.93 | -10.75 | -17.45 | Intensive |
| Advanced Student | 64.50 | 66.80 | 63.45 | Light |
| Average Student | 60.62 | 59.90 | 54.35 | Intensive |
| Burned Out Student | 49.75 | 56.05 | 58.70 | Rest |
| Last-Minute Student | 17.70 | 6.90 | -3.60 | Intensive |

The results demonstrate that the system recommends different actions depending on student circumstances. Struggling students benefit from intensive studying, advanced students receive light review, and highly stressed students with sufficient preparation time may benefit from rest.

### Expected Utility Comparison

![Expected Utility Comparison](results/expected_utilities.png)

### Predicted Outcomes

![Predicted Outcomes](results/scenario_comparison.png)

## 9. Concept Difficulty Experiment

A controlled experiment was conducted in which mastery, stress, and preparation time remained constant while the number of difficult concepts increased.

| Hard Concepts | Intensive EU | Light EU | Rest EU | Recommendation |
|---|---:|---:|---:|---|
| 0 | 64.50 | 66.80 | 63.45 | Light |
| 1 | 60.62 | 59.90 | 54.35 | Intensive |
| 2 | 56.75 | 53.00 | 45.25 | Intensive |
| 3 | 52.87 | 46.10 | 36.15 | Intensive |

The experiment demonstrates that changing concept difficulty can directly influence the recommended study action. When all concepts are easy, light review is preferred. As concept difficulty increases, intensive studying becomes the preferred action.

![Concept Difficulty Experiment](results/difficulty_experiment.png)

## 10. Google Calendar Integration

The application uses the Google Calendar API and OAuth 2.0 authentication.

The system checks the user's primary calendar for existing commitments before scheduling a study session. Study sessions are scheduled between 8 AM and 10 PM when a sufficiently long available block exists.

The rest action creates an all-day reminder without deleting existing calendar events.

The integration was successfully tested by creating a five-hour COSC 329 intensive study event in Google Calendar.

Authentication credentials and access tokens are excluded from the GitHub repository for security purposes.

## 11. Installation and Setup

Clone the repository:

```bash
git clone https://github.com/yashshah05/bayesian-study-planner.git
cd bayesian-study-planner
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### Google Calendar Setup

1. Create a project in Google Cloud Console.
2. Enable the Google Calendar API.
3. Configure the OAuth consent screen.
4. Add your Google account as a test user if the application is in testing mode.
5. Create a Desktop OAuth client.
6. Download the OAuth credentials JSON file.
7. Rename the file to `credentials.json`.
8. Place it inside the `credentials` folder.
9. Run the calendar authentication script.

```bash
python calendar_api.py
```

## 12. Running the Application

Run the complete application:

```bash
python main.py
```

Run the scenario simulations:

```bash
python scenarios.py
```

Run the automated tests:

```bash
python -m pytest tests -v
```

## 13. Testing

The project includes 10 automated tests covering:

- Bayesian network validity.
- Struggling student recommendations.
- Advanced student recommendations.
- Burned-out student recommendations.
- Effects of concept difficulty.
- Days remaining calculations.
- Invalid exam dates.
- Concept prioritization.
- Maximum expected utility selection.
- Complete study plan generation.

All 10 automated tests passed successfully. Google Calendar event creation was also tested manually.

## 14. Project Files

| File | Purpose |
|---|---|
| bayesian_network.py | Bayesian network structure and CPTs |
| utility.py | Bayesian inference and expected utility |
| study_planner.py | Personalized study plan generation |
| calendar_api.py | Google Calendar authentication and scheduling |
| scenarios.py | Student simulations and visualizations |
| main.py | Interactive application |
| tests/test_planner.py | Automated testing |
| requirements.txt | Python dependencies |
| results/ | Simulation graphs and CSV files |
| AI-usage.md | AI usage disclosure |

## 15. Limitations and Future Improvements

The current system uses handcrafted probability tables rather than probabilities learned from actual student performance data. Mastery is represented by one overall variable instead of individual mastery levels for each concept.

The system generates one day's study recommendation at a time and requires updated student information when circumstances change. It does not automatically monitor student progress or generate an entire multi-day study schedule.

Calendar scheduling currently checks the primary calendar and requires a continuous available time block. Future improvements could include multiple calendars, shorter study sessions, automatic rescheduling, and learning probability parameters from historical student performance.

## 16. Conclusion

The Bayesian Study Planner demonstrates how Bayesian inference and maximum expected utility can be combined to support personalized educational decision-making. The system successfully recommends different study actions based on student circumstances and integrates these recommendations with Google Calendar. The simulation results demonstrate that concept difficulty, mastery, preparation time, and stress influence the recommended study action.