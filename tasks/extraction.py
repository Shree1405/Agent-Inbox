"""
Medium Task: Action Extraction
------------------------------
Scenario: An AI Assistant must read complex email threads and extract specific "Next Steps."
          Goal: Convert 3 emails into detailed Task objects with correct deadlines.
"""

from models import Email, Task, Resources, Observation


EXTRACTION_EMAILS = [
    Email(id=1, sender="client@bigcorp.com", subject="Project Update Request", 
          body="Hi Team, Thanks for the work so far. Could you please send a high-level update report by step 6? We need this for our board meeting."),
    Email(id=2, sender="dev@team.io", subject="Database migration risk", 
          body="Hey, we found a potential data loss risk in the upcoming migration. We MUST run a backup check by step 4 to be safe."),
    Email(id=3, sender="hr@company.com", subject="New hire onboarding", 
          body="Please review the onboarding document and share feedback by step 8."),
]

EXTRACTION_MESSAGES = [
    "Your inbox is quiet for now, but there are actions hidden in these threads.",
    "Extract the 'Next Step' for each email as a new task.",
    "Deadlines are critical—missing them will penalize your final score.",
]

EXTRACTION_RESOURCES = Resources(time_remaining=10, budget_remaining=100.0)
MAX_STEPS = 10


def get_initial_observation() -> Observation:
    return Observation(
        inbox=[e.model_copy() for e in EXTRACTION_EMAILS],
        tasks=[],
        resources=EXTRACTION_RESOURCES.model_copy(),
        messages=EXTRACTION_MESSAGES,
        step_count=0,
    )


# GROUND TRUTH for grading (IDs will match the order of extraction)
EXTRACTION_GROUND_TRUTH = {
    1: {"description": "high-level update report", "deadline": 6},
    2: {"description": "backup check", "deadline": 4},
    3: {"description": "onboarding document review", "deadline": 8},
}
