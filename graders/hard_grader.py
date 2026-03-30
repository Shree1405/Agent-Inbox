"""
Hard Grader: Value Maximization Under Constraints
---------------------------------------------------
Measures how much business value the agent achieved relative to the theoretical maximum.
Score = achieved_value / maximum_possible_value (0.0 – 1.0)
"""

from typing import List
from models import Task
from tasks.hard import MAXIMUM_POSSIBLE_VALUE


def grade(tasks: List[Task], execution_log: List[dict]) -> dict:
    """
    execution_log: list of {"task_id": int, "step": int, "within_deadline": bool}
    Returns score and explanation.
    """
    task_map = {t.id: t for t in tasks}
    achieved_value = 0.0
    details = []

    completed_ids = set()
    for entry in execution_log:
        tid = entry["task_id"]
        within_deadline = entry.get("within_deadline", False)
        task = task_map.get(tid)
        if task is None or tid in completed_ids:
            continue
        completed_ids.add(tid)
        if within_deadline:
            achieved_value += task.value
            details.append(
                f"Task {tid} ('{task.name}'): +{task.value:.2f} value (on time)"
            )
        else:
            partial = task.value * 0.3  # partial credit for late completion
            achieved_value += partial
            details.append(
                f"Task {tid} ('{task.name}'): +{partial:.2f} value (LATE, partial credit)"
            )

    score = round(min(achieved_value / MAXIMUM_POSSIBLE_VALUE, 1.0), 4)

    return {
        "score": score,
        "achieved_value": round(achieved_value, 4),
        "maximum_possible_value": round(MAXIMUM_POSSIBLE_VALUE, 4),
        "tasks_completed": len(completed_ids),
        "details": details,
        "reason": (
            f"Agent achieved {achieved_value:.2f}/{MAXIMUM_POSSIBLE_VALUE:.2f} "
            f"total value ({score*100:.1f}%)."
        ),
    }
