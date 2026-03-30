"""
AWDS Heuristic Baseline - Email Assistant
------------------------------------------
Automated script that runs through all tasks using a simple rule-based strategy.
"""

from env import AWDSEnv
from models import Action


def solve_episode(task_mode: str):
    print(f"\nEvaluating mode: {task_mode.upper()}")
    env = AWDSEnv(task_mode=task_mode)
    obs = env.reset()
    step = 0

    while True:
        action = None
        
        # 1. Triage unread emails
        unread = [e for e in obs.inbox if e.status == "unread"]
        if unread:
            target = unread[0]
            cat = "fyi"
            prio = 3
            if "bug" in target.subject.lower() or "critical" in target.body.lower():
                cat, prio = "bug", 1
            elif "feature" in target.subject.lower() or "partnership" in target.body.lower():
                cat, prio = "feature", 2
            
            action = Action(action_type="triage_email", item_id=target.id, category=cat, priority=prio)
        
        # 2. Extract tasks for actionable emails (if not triaged yet but triaging first is better)
        # In this heuristic, we triage then extract.
        elif any(e.status == "triaged" for e in obs.inbox):
            # Find a triaged email that hasn't been extracted yet
            # For simplicity, we extract from the first triaged email if tasks list is small
            triaged = [e for e in obs.inbox if e.status == "triaged"]
            # Check if this email already has a task
            existing_email_ids = [t.email_id for t in obs.tasks]
            target = next((e for e in triaged if e.id not in existing_email_ids), None)
            
            if target:
                action = Action(action_type="extract_task", item_id=target.id, description=f"Handle {target.subject}", deadline=10)
            else:
                # 3. Execute tasks
                pending = [t for t in obs.tasks if t.status == "pending"]
                if pending:
                    action = Action(action_type="execute_task", item_id=pending[0].id)
                else:
                    # 4. Archive handled emails
                    to_archive = [e for e in obs.inbox if e.status == "triaged"]
                    if to_archive:
                        action = Action(action_type="archive_email", item_id=to_archive[0].id)
                    else:
                        break # Nothing left 
        else:
            break

        if not action: break
        
        res = env.step(action)
        step += 1
        obs = res.observation
        
        print(f"  Step {step:02d} | {action.action_type:<15} | Reward: {res.reward:+.3f}")
        if res.done: break

    grade = env.grade()
    print(f"Final Score: {grade['score']:.4f}\nReason: {grade['reason']}")
    return grade['score']


if __name__ == "__main__":
    scores = {}
    for mode in ["easy", "medium", "hard"]:
        scores[mode] = solve_episode(mode)
    
    print("\n" + "="*30)
    print("      FINAL SUMMARY")
    print("="*30)
    for mode, score in scores.items():
        print(f"{mode:<8} | Score: {score:.4f}")
