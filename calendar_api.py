
import os

from datetime import datetime, timedelta, time

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


# 1. Google Calendar configuration

SCOPES = [
    "https://www.googleapis.com/auth/calendar.events",
    "https://www.googleapis.com/auth/calendar.freebusy"
]

CREDENTIALS_FILE = "credentials/credentials.json"
TOKEN_FILE = "credentials/token.json"

TIMEZONE = "America/Vancouver"


# 2. Authenticate with Google Calendar

def connect_calendar():

    credentials = None

    if os.path.exists(TOKEN_FILE):

        credentials = Credentials.from_authorized_user_file(
            TOKEN_FILE,
            SCOPES
        )

    if not credentials or not credentials.valid:

        if (
            credentials
            and credentials.expired
            and credentials.refresh_token
        ):

            credentials.refresh(Request())

        else:

            if not os.path.exists(CREDENTIALS_FILE):

                raise FileNotFoundError(
                    "credentials/credentials.json was not found."
                )

            flow = InstalledAppFlow.from_client_secrets_file(
                CREDENTIALS_FILE,
                SCOPES
            )

            credentials = flow.run_local_server(port=0)

        with open(TOKEN_FILE, "w") as token:

            token.write(credentials.to_json())

    service = build(
        "calendar",
        "v3",
        credentials=credentials
    )

    return service


# 3. Retrieve busy periods from Google Calendar

def get_busy_periods(service, start, end):

    request_body = {
        "timeMin": start.isoformat(),
        "timeMax": end.isoformat(),
        "timeZone": TIMEZONE,
        "items": [
            {"id": "primary"}
        ]
    }

    response = service.freebusy().query(
        body=request_body
    ).execute()

    calendar = response["calendars"]["primary"]

    if calendar.get("errors"):
        raise RuntimeError(
            "Unable to retrieve calendar availability."
        )

    busy_periods = []

    for period in calendar["busy"]:

        busy_start = datetime.fromisoformat(
            period["start"].replace("Z", "+00:00")
        )

        busy_end = datetime.fromisoformat(
            period["end"].replace("Z", "+00:00")
        )

        busy_periods.append(
            (busy_start, busy_end)
        )

    return sorted(busy_periods)


# 4. Find an available study session

def find_available_slot(service, duration_hours):

    now = datetime.now().astimezone()

    day_start = datetime.combine(
        now.date(),
        time(8, 0)
    ).astimezone()

    day_end = datetime.combine(
        now.date(),
        time(22, 0)
    ).astimezone()

    candidate = max(now, day_start)

    candidate = candidate.replace(
        second=0,
        microsecond=0
    )

    # Round up to the next 15-minute interval
    candidate += timedelta(
        minutes=15 - candidate.minute % 15
    )

    duration = timedelta(hours=duration_hours)

    if candidate + duration > day_end:
        return None

    busy_periods = get_busy_periods(
        service,
        candidate,
        day_end
    )

    for busy_start, busy_end in busy_periods:

        if candidate + duration <= busy_start:

            return candidate, candidate + duration

        if candidate < busy_end:

            candidate = busy_end

    if candidate + duration <= day_end:

        return candidate, candidate + duration

    return None


# 5. Schedule the recommended study plan

def schedule_study_plan(service, plan):

    action = plan["action"]

    description = plan["description"]

    description += "\n\nConcept priorities:\n"

    for concept in plan["prioritized_concepts"]:

        description += (
            f"- {concept['name']} "
            f"({concept['difficulty']})\n"
        )

    description += (
        f"\nExpected Utility: "
        f"{plan['expected_utility']:.2f}"
    )

    description += (
        f"\nExam Success Probability: "
        f"{plan['success_probability']:.2%}"
    )

    description += (
        f"\nCramming Risk: "
        f"{plan['cramming_probability']:.2%}"
    )

    description += (
        f"\nPost-study Stress: "
        f"{plan['stress_probability']:.2%}"
    )

    # Rest action: create an all-day reminder
    if action == "Rest":

        today = datetime.now().date()
        tomorrow = today + timedelta(days=1)

        event = {
            "summary": plan["title"],
            "description": description,
            "start": {
                "date": today.isoformat()
            },
            "end": {
                "date": tomorrow.isoformat()
            },
            "transparency": "transparent",
            "colorId": "2"
        }

    else:

        slot = find_available_slot(
            service,
            plan["duration_hours"]
        )

        if slot is None:

            print(
                "No available study block was found today."
            )

            return None

        start, end = slot

        event = {
            "summary": plan["title"],
            "description": description,

            "start": {
                "dateTime": start.isoformat(),
                "timeZone": TIMEZONE
            },

            "end": {
                "dateTime": end.isoformat(),
                "timeZone": TIMEZONE
            },

            "colorId": (
                "11" if action == "Intensive" else "9"
            )
        }

    created_event = service.events().insert(
        calendarId="primary",
        body=event
    ).execute()

    print("\nCalendar event created successfully!")

    print(
        "Event:",
        created_event.get("summary")
    )

    print(
        "Calendar Link:",
        created_event.get("htmlLink")
    )

    return created_event


# 6. Test Google Calendar connection

if __name__ == "__main__":

    print("Connecting to Google Calendar...")

    service = connect_calendar()

    print("Google Calendar connected successfully!")
