"""
Medium Grader: On-Time Task Completion
----------------------------------------
Measures how many tasks were completed before their deadlines.
Score = on_time_tasks / total_tasks (0.0 – 1.0)
"""

from typing import List
from models import Task


def grade(tasks: List[Task], execution_log: List[dict]) -> dict:
    """
    execution_log: list of {"task_id": int, "step": int} in order executed
    Returns score and explanation.
    """
    total_tasks = len(tasks)
    if total_tasks == 0:
        return {"score": 0.0, "reason": "No tasks defined."}

    task_map = {t.id: t for t in tasks}
    on_time = 0
    missed = 0
    details = []

    for entry in execution_log:
        tid = entry["task_id"]
        step = entry["step"]
        task = task_map.get(tid)
        if task is None:
            continue
        if step <= task.deadline:
            on_time += 1
            details.append(f"Task {tid} ('{task.name}'): completed at step {step}, deadline {task.deadline} ✓")
        else:
            missed += 1
            details.append(f"Task {tid} ('{task.name}'): completed at step {step}, MISSED deadline {task.deadline} ✗")

    # Tasks never attempted count as missed
    attempted_ids = {e["task_id"] for e in execution_log}
    for task in tasks:
        if task.id not in attempted_ids:
            missed += 1
            details.append(f"Task {task.id} ('{task.name}'): never attempted ✗")

    score = round(on_time / total_tasks, 4)

    return {
        "score": score,
        "on_time_tasks": on_time,
        "missed_tasks": missed,
        "total_tasks": total_tasks,
        "details": details,
        "reason": f"{on_time}/{total_tasks} tasks completed on time.",
    }
