"""
Hard Task: Resource-Constrained Value Maximization
----------------------------------------------------
Scenario: A Project Coordinator manages 8 tasks under severe time and budget constraints.
          Several high-value tasks conflict for the same resources.
          Goal: maximize total business value achieved within constraints.

Role: Project Coordinator
Situation: Post-acquisition integration sprint — tight budget, limited staff hours,
           competing stakeholder demands, and strategic value trade-offs.
"""

from models import Task, Resources, Observation

HARD_TASKS = [
    Task(id=1, name="Migrate legacy authentication system",   priority=1, deadline=6,  effort=5, value=1.0),
    Task(id=2, name="Integrate CRM data pipelines",           priority=1, deadline=7,  effort=4, value=0.9),
    Task(id=3, name="Decommission redundant cloud infra",     priority=2, deadline=8,  effort=3, value=0.7),
    Task(id=4, name="Deliver executive integration summary",  priority=1, deadline=5,  effort=2, value=0.85),
    Task(id=5, name="Train staff on new procurement system",  priority=2, deadline=9,  effort=3, value=0.65),
    Task(id=6, name="Negotiate vendor SLA renegotiations",    priority=2, deadline=8,  effort=4, value=0.75),
    Task(id=7, name="Update data governance documentation",   priority=3, deadline=12, effort=2, value=0.4),
    Task(id=8, name="Resolve cross-team access permissions",  priority=1, deadline=6,  effort=3, value=0.8),
]

HARD_MESSAGES = [
    "Budget cap is $300. Every action costs from this pool — plan accordingly.",
    "Authentication migration and CRM integration are must-haves for the integration milestone.",
    "Executive summary is time-critical — leadership needs it by step 5.",
    "Staff training unlocks downstream tasks but competes with high-value tech work.",
    "You cannot do everything. Prioritize ruthlessly. Missed deadlines will be penalized.",
]

HARD_RESOURCES = Resources(time_remaining=12, budget_remaining=300.0)
MAX_STEPS = 12

# Maximum achievable value under time constraints (found via optimal search in runner.py)
# Total effort budget: 12. Best subset: [4, 8, 2, 3] = 0.85 + 0.8 + 0.9 + 0.7 = 3.25
MAXIMUM_POSSIBLE_VALUE = 3.25


def get_initial_observation() -> Observation:
    return Observation(
        tasks=[t.model_copy() for t in HARD_TASKS],
        resources=HARD_RESOURCES.model_copy(),
        messages=HARD_MESSAGES,
        step_count=0,
    )
