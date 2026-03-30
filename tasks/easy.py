"""
Easy Task: Priority Ordering
----------------------------
Scenario: A Product Manager receives 4 tasks with clear priorities.
          No resource constraints. Goal is to execute highest-priority tasks first.

Role: Product Manager
Situation: Sprint planning — clear backlog with explicit priority labels.
"""

from models import Task, Resources, Observation

EASY_TASKS = [
    Task(id=1, name="Fix critical production bug", priority=1, deadline=5, effort=2, value=1.0),
    Task(id=2, name="Write Q3 roadmap document",  priority=2, deadline=8, effort=3, value=0.7),
    Task(id=3, name="Update internal wiki",        priority=3, deadline=10, effort=1, value=0.3),
    Task(id=4, name="Respond to partner emails",   priority=2, deadline=7, effort=1, value=0.5),
]

EASY_MESSAGES = [
    "Priority 1 tasks must be handled immediately — any production issues block revenue.",
    "Priority 2 tasks are business-important but not on fire.",
    "Priority 3 tasks can be deferred if needed.",
    "You have plenty of time and budget for this sprint. Focus on doing things in the right order.",
]

EASY_RESOURCES = Resources(time_remaining=12, budget_remaining=500.0)
MAX_STEPS = 12


def get_initial_observation() -> Observation:
    return Observation(
        tasks=[t.model_copy() for t in EASY_TASKS],
        resources=EASY_RESOURCES.model_copy(),
        messages=EASY_MESSAGES,
        step_count=0,
    )
