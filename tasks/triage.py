"""
Easy Task: Inbox Triage
----------------------
Scenario: A Junior Assistant is tasked with organizing a cluttered inbox.
          Goal: Categorize 5 new emails correctly (Bug, Feature, FYI, Spam, Meeting).
"""

from models import Email, Resources, Observation


TRIAGE_EMAILS = [
    Email(id=1, sender="qa@company.com", subject="Bug: Login page flickering", 
          body="Users report the login button flashes before loading. Urgency: High."),
    Email(id=2, sender="sales@partner.io", subject="Partnership Opportunity", 
          body="We would love to discuss a co-marketing campaign. Please reply if interested."),
    Email(id=3, sender="support@cloud.com", subject="Service Maintenance", 
          body="Scheduled server maintenance tonight at 10 PM. No action required."),
    Email(id=4, sender="no-reply@domain.com", subject="WIN A FREE IPHONE!", 
          body="Click here to claim your prize! Limited time only!!!"),
    Email(id=5, sender="manager@internal.com", subject="Q3 Planning Meeting", 
          body="Let's meet tomorrow at 2 PM to discuss the roadmap."),
]

TRIAGE_MESSAGES = [
    "Welcome to your inbox. Your first task is to organize these messages.",
    "Categorize each email based on its sender and content.",
    "Once triaged, you can archive or extract tasks for the team.",
]

TRIAGE_RESOURCES = Resources(time_remaining=10, budget_remaining=100.0)
MAX_STEPS = 10


def get_initial_observation() -> Observation:
    return Observation(
        inbox=[e.model_copy() for e in TRIAGE_EMAILS],
        tasks=[],
        resources=TRIAGE_RESOURCES.model_copy(),
        messages=TRIAGE_MESSAGES,
        step_count=0,
    )


# GROUND TRUTH for grading
TRIAGE_GROUND_TRUTH = {
    1: {"category": "bug", "priority": 1},
    2: {"category": "feature", "priority": 2},
    3: {"category": "fyi", "priority": 3},
    4: {"category": "spam", "priority": 3},
    5: {"category": "meeting", "priority": 2},
}
