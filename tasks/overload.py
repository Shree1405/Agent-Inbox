"""
Hard Task: Inbox Overload & Priority Management
-----------------------------------------------
Scenario: A Senior Project Manager managing a crisis weekend.
          Goal: Triage and extract 10+ tasks under severe time pressure.
          Several high-priority threads conflict.
"""

from models import Email, Task, Resources, Observation


OVERLOAD_EMAILS = [
    Email(id=1, sender="incident-response@company.com", subject="CRITICAL: S3 Bucket Data Loss!", 
          body="URGENT! We found a data loss issue. We MUST fix this by step 3! We're losing data every minute."),
    Email(id=2, sender="legal@hq.com", subject="Compliance Audit Deadline", 
          body="The audit is due by step 10. We need the final summary prepared by then."),
    Email(id=3, sender="sales@prospect.co", subject="Final Demo Prep", 
          body="Hi there! Hope you're well. Can we confirm the final demo script by step 5?"),
    Email(id=4, sender="hr@hq.com", subject="Employee Survey Results", 
          body="Please review the survey feedback by step 12. No rush, but we need insights."),
    Email(id=5, sender="dev@team.io", subject="Bug: API latency spiking", 
          body="Seeing a slow-down in the Prod env. Need a diagnostic trace by step 8."),
    Email(id=6, sender="customer@loyalty.com", subject="Frustrated with delay", 
          body="Still waiting on my refund! Get this done by step 4 to keep me from churning."),
    Email(id=7, sender="manager@top.co", subject="Strategy Deck Draft", 
          body="The board needs a draft deck by step 9. Focus on the scaling plan."),
    Email(id=8, sender="vendor@service.net", subject="Invoice Error in Q1", 
          body="There's an error in your Q1 invoice. Resolve this by step 15."),
    Email(id=9, sender="security@hq.com", subject="Patching needed for SSH vulnerability", 
          body="Please apply the patch and verify by step 14."),
    Email(id=10, sender = "news@tech.com", subject="Top 10 AI tools for 2026", 
          body="A digest of the latest AI trends. Read when you can. No deadline."),
]

OVERLOAD_MESSAGES = [
    "Crisis mode! Your inbox is a disaster.",
    "Prioritize the critical incidents immediately.",
    "Categorize carefully—missed critical bugs will sink your score.",
]

OVERLOAD_RESOURCES = Resources(time_remaining=12, budget_remaining=300.0)
MAX_STEPS = 12


def get_initial_observation() -> Observation:
    return Observation(
        inbox=[e.model_copy() for e in OVERLOAD_EMAILS],
        tasks=[],
        resources=OVERLOAD_RESOURCES.model_copy(),
        messages=OVERLOAD_MESSAGES,
        step_count=0,
    )


# GROUND TRUTH for grading (Top 5 Urgency)
OVERLOAD_GROUND_TRUTH = {
    1: {"category": "bug", "priority": 1, "deadline": 3, "description": "S3 fix"},
    2: {"category": "fyi", "priority": 2, "deadline": 10, "description": "audit summary"},
    3: {"category": "meeting", "priority": 2, "deadline": 5, "description": "demo script"},
    5: {"category": "bug", "priority": 1, "deadline": 8, "description": "API trace"},
    6: {"category": "bug", "priority": 1, "deadline": 4, "description": "refund"},
}
