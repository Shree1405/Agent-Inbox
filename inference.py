"""
AWDS Baseline Inference Script - Email Assistant Edition
-------------------------------------------------------
Runs an LLM agent (via OpenAI-compatible API) through the Email Triage scenarios.
Reads credentials from environment variables.
"""

import os
# Prevent proxies crash
os.environ.pop("HTTP_PROXY", None)
os.environ.pop("HTTPS_PROXY", None)

import httpx
import json
import re
import sys
import time
from openai import OpenAI

from env import AWDSEnv
from models import Action

# ── Config ────────────────────────────────────────────────────────────────────
http_client = httpx.Client(trust_env=False)
API_KEY = os.environ.get("OPENAI_API_KEY", "")
MODEL_NAME = os.environ.get("MODEL_NAME", "gpt-4o-mini")
API_BASE_URL = os.environ.get("API_BASE_URL", "https://api.openai.com/v1")

if not API_KEY:
    print("ERROR: OPENAI_API_KEY is not set.")
    sys.exit(1)

client = OpenAI(api_key=API_KEY, base_url=API_BASE_URL, http_client=http_client)

# ── Prompt templates ──────────────────────────────────────────────────────────
SYSTEM_PROMPT = """You are a professional AI Inbox Assistant.
You will receive a JSON observation of an Inbox and a list of Extracted Tasks.

YOUR GOAL: Organize the inbox and extract tasks to maximize throughput.
YOUR FIRST TASK: Any email with status "unread" MUST be triaged.

Actions you can take:
1. triage_email: Set category and priority for an unread email.
   Payload: {"action_type": "triage_email", "item_id": <id>, "category": "<bug|feature|fyi|spam|meeting>", "priority": <1-3>}
2. extract_task: Convert a triaged email thread into a concrete task.
   Payload: {"action_type": "extract_task", "item_id": <id>, "description": "<text>", "deadline": <int>}
3. execute_task: Complete a pending task.
   Payload: {"action_type": "execute_task", "item_id": <id>}
4. archive_email: Remove a triaged email from view.
   Payload: {"action_type": "archive_email", "item_id": <id>}

Rules:
- Respond ONLY with raw JSON including an "action_type" and "item_id".
- You must include "reasoning": "<your strategy>".
- Priority 1 is most urgent. High value for critical triage!
"""

def parse_action(raw: str) -> Action:
    try:
        # Strip code blocks
        clean = re.sub(r"```(?:json)?|```", "", raw).strip()
        data = json.loads(clean)
        # Handle reasoning separately if needed, but Action model will ignore it safely
        return Action(**data)
    except Exception as e:
        print(f"      [DEBUG] Parsing failed: {e} | Raw: {raw[:100]}...")
        return Action(action_type="delay_task", item_id=None)

def run_episode(task_mode: str) -> dict:
    print(f"\n{'='*60}\n  MODE: {task_mode.upper()}\n{'='*60}")
    env = AWDSEnv(task_mode=task_mode)
    obs = env.reset()
    total_reward = 0.0
    step = 0

    while True:
        obs_dict = obs.model_dump()
        try:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": json.dumps(obs_dict)},
                ],
                max_tokens=300,
                temperature=0.0,
            )
            raw = response.choices[0].message.content or ""
        except Exception as e:
            print(f"      [Step {step+1}] API Error: {e}")
            raw = '{"action_type": "delay_task"}'

        action = parse_action(raw)
        step_result = env.step(action)
        step += 1
        total_reward += step_result.reward

        # Try to extract reasoning for logs
        reasoning = "N/A"
        try:
            reasoning = json.loads(re.sub(r"```(?:json)?|```", "", raw).strip()).get("reasoning", "N/A")
        except: pass

        print(f"  Step {step:02d} | {action.action_type:<15} | id={action.item_id or 'N/A'} | reward={step_result.reward:+.3f} | {reasoning}")
        
        obs = step_result.observation
        if step_result.done: break
        time.sleep(0.1)

    grade = env.grade()
    print(f"  Final Score: {grade['score']:.4f} | Reason: {grade['reason']}")
    return {"mode": task_mode, "grade": grade}

if __name__ == "__main__":
    for mode in ["easy", "medium", "hard"]:
        run_episode(mode)
