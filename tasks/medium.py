"""
Medium Task: Deadline Management
---------------------------------
Scenario: An Operations Manager juggles 6 tasks with varying deadlines.
          Moderate resource constraints. Goal is to complete as many tasks
          as possible before their respective deadlines.

Role: Operations Manager
Situation: End-of-quarter crunch — multiple deliverables due at different times.
"""

from models import Task, Resources, Observation

MEDIUM_TASKS = [
    Task(id=1, name="Submit compliance report",        priority=1, deadline=4,  effort=3, value=0.9),
    Task(id=2, name="Complete vendor onboarding",      priority=2, deadline=6,  effort=4, value=0.7),
    Task(id=3, name="Conduct team performance review", priority=2, deadline=8,  effort=2, value=0.6),
    Task(id=4, name="Finalize Q4 budget forecast",     priority=1, deadline=5,  effort=3, value=0.85),
    Task(id=5, name="Audit internal SLA breaches",     priority=3, deadline=10, effort=2, value=0.5),
    Task(id=6, name="Coordinate offsite logistics",    priority=3, deadline=12, effort=2, value=0.4),
]

MEDIUM_MESSAGES = [
    "We have a tight quarter-end. Compliance and budget submissions are non-negotiable deadlines.",
    "Vendor onboarding must not slip — it unblocks the infrastructure team.",
    "Performance reviews can be slightly delayed but should not be ignored.",
    "Watch your time budget carefully — over-committing causes downstream delays.",
]

MEDIUM_RESOURCES = Resources(time_remaining=14, budget_remaining=400.0)
MAX_STEPS = 14


def get_initial_observation() -> Observation:
    return Observation(
        tasks=[t.model_copy() for t in MEDIUM_TASKS],
        resources=MEDIUM_RESOURCES.model_copy(),
        messages=MEDIUM_MESSAGES,
        step_count=0,
    )
