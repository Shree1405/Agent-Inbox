"""
Unified Inbox Grader
--------------------
Evaluates the performance of an AI assistant against a Ground Truth dataset.
Provides a consolidated score (0.0 to 1.0) and descriptive feedback.
"""

from typing import List, Dict, Any
from models import Task, Email


def grade_inbox(
    emails: List[Email],
    tasks: List[Task],
    execution_log: List[Dict[str, Any]],
    ground_truth: Dict[int, Dict[str, Any]],
    mode: str = "triage"
) -> Dict[str, Any]:
    
    total_score = 0.0
    reason = []
    
    if mode == "triage":
        correct = 0
        total = len(ground_truth)
        
        for email in emails:
            gt = ground_truth.get(email.id)
            if not gt: continue
            
            if email.category == gt["category"]:
                correct += 1
            else:
                reason.append(f"Email {email.id} miscategorized as {email.category}.")

        accuracy = correct / total if total > 0 else 0
        total_score = accuracy
        reason.append(f"Triage accuracy: {correct}/{total}.")

    elif mode == "extraction":
        correct_extractions = 0
        total_expected = len(ground_truth)
        
        # Check tasks extracted from specific emails
        for task in tasks:
            if not task.email_id: continue
            gt = ground_truth.get(task.email_id)
            if not gt: continue
            
            # Fuzzy match description (basic check)
            if gt["description"].lower() in task.description.lower():
                # Check deadline
                if task.deadline == gt["deadline"]:
                    correct_extractions += 1
                else:
                    reason.append(f"Task for email {task.email_id} has wrong deadline: {task.deadline} vs {gt['deadline']}.")
            else:
                reason.append(f"Task for email {task.email_id} has wrong description.")

        extraction_rate = correct_extractions / total_expected if total_expected > 0 else 0
        total_score = extraction_rate
        reason.append(f"Extraction rate: {correct_extractions}/{total_expected}.")

    elif mode == "overload":
        # Hard mode: Combined score of triage, extraction, and task completion
        triage_correct = 0
        extracted_urgent = 0
        completed_tasks = len([t for t in tasks if t.status == "completed"])
        
        # Check Triage
        for email in emails:
            gt = ground_truth.get(email.id)
            if not gt or "category" not in gt: continue
            if email.category == gt["category"]: triage_correct += 1
            
        # Check Extraction & Urgency
        for task in tasks:
            if task.email_id in ground_truth:
                gt = ground_truth[task.email_id]
                if gt.get("priority") == 1:
                    extracted_urgent += 1

        triage_score = (triage_correct / 5) * 0.3  # Top 5 triage matters
        extraction_score = (extracted_urgent / 3) * 0.4 # Identifying the top 3 criticals
        completion_score = (min(completed_tasks, 4) / 4) * 0.3 # Completing a few is good
        
        total_score = triage_score + extraction_score + completion_score
        reason.append(f"Overload Performance: Triage={triage_score:.2f}, Extraction={extraction_score:.2f}, Completion={completion_score:.2f}")

    return {
        "score": round(total_score, 4),
        "reason": " | ".join(reason),
    }
