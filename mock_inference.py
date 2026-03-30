"""
AWDS Mock Inference Script - Email Assistant Edition
---------------------------------------------------
Verifies the full evaluation flow using a mocked LLM.
No OpenAI API key required. Perfect for testing when quota is exceeded.
"""

import json
from env import AWDSEnv
from models import Action


def get_mock_action(obs, mode):
    """Simple rule-based logic to mimic a smart AI."""
    # 1. Triage unread emails
    unread = [e for e in obs.inbox if e.status == "unread"]
    if unread:
        e = unread[0]
        # "Reasoning": We triage based on keywords
        cat = "bug" if "bug" in e.subject.lower() else "feature"
        return Action(action_type="triage_email", item_id=e.id, category=cat, priority=1)
    
    # 2. Extract tasks from triaged emails
    triaged_no_task = [e for e in obs.inbox if e.status == "triaged" and e.id not in [t.email_id for t in obs.tasks]]
    if triaged_no_task:
        e = triaged_no_task[0]
        return Action(action_type="extract_task", item_id=e.id, description=f"Handle {e.subject}", deadline=8)
    
    # 3. Execute tasks
    pending = [t for t in obs.tasks if t.status == "pending"]
    if pending:
        return Action(action_type="execute_task", item_id=pending[0].id)
    
    # 4. Archive handled emails
    to_archive = [e for e in obs.inbox if e.status == "triaged"]
    if to_archive:
        return Action(action_type="archive_email", item_id=to_archive[0].id)
        
    return None


def run_mock_episode(task_mode: str):
    print(f"\n{'='*60}\n  MOCK EVALUATION: {task_mode.upper()}\n{'='*60}")
    env = AWDSEnv(task_mode=task_mode)
    obs = env.reset()
    step = 0
    total_reward = 0.0

    while True:
        action = get_mock_action(obs, task_mode)
        if not action: break
        
        step_result = env.step(action)
        step += 1
        total_reward += step_result.reward
        
        # Mock reasoning log
        print(f"  Step {step:02d} | {action.action_type:<15} | id={action.item_id:<4} | reward={step_result.reward:+.3f} | AI Reasoning: Managing inbox stream.")
        
        obs = step_result.observation
        if step_result.done: break

    grade = env.grade()
    print(f"\n  Final Score: {grade['score']:.4f}\n  Reason: {grade['reason']}")
    return grade['score']


if __name__ == "__main__":
    print("\nStarting Mock Benchmark (No API Key Required)...\n")
    for mode in ["easy", "medium", "hard"]:
        run_mock_episode(mode)
