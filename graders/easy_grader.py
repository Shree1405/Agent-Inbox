"""
Easy Grader: Priority Ordering Score
--------------------------------------
Measures whether the agent executed tasks in correct priority order.
Score = correct_priority_actions / total_priority_tasks (0.0 – 1.0)
"""

from typing import List
from models import Task


def grade(tasks: List[Task], execution_log: List[dict]) -> dict:
    """
    execution_log: list of {"task_id": int, "step": int} in order executed
    Returns score and explanation.
    """
    if not execution_log:
        return {"score": 0.0, "reason": "No tasks were executed."}

    # Build priority order: sort by priority ascending (1=highest)
    priority_order = sorted([t for t in tasks], key=lambda t: t.priority)
    priority_sequence = [t.id for t in priority_order]

    executed_ids = [e["task_id"] for e in execution_log]

    correct = 0
    total = min(len(executed_ids), len(priority_sequence))

    for i, tid in enumerate(executed_ids[:total]):
        if tid == priority_sequence[i]:
            correct += 1

    score = correct / len(priority_sequence) if priority_sequence else 0.0
    score = round(min(score, 1.0), 4)

    return {
        "score": score,
        "correct_priority_actions": correct,
        "total_priority_tasks": len(priority_sequence),
        "expected_order": priority_sequence,
        "actual_order": executed_ids,
        "reason": f"Agent executed {correct}/{len(priority_sequence)} tasks in correct priority order.",
    }
