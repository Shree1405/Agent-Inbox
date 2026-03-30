"""
AWDS Environment Configuration
-------------------------------
Contains constants for costs, resource limits, and simulation parameters.
Includes support for hackathon-required environment variables.
"""

import os

# ── Simulation Costs ──────────────────────────────────────────────────────────
ACTION_BUDGET_COST = 25.0
EXECUTE_TIME_COST_BASE = 1
PLANNING_TIME_COST = 1

# ── Reward Parameters ─────────────────────────────────────────────────────────
REWARD_TASK_COMPLETION_MULTIPLIER = 0.5
REWARD_PRIORITY_1_BONUS = 0.2
REWARD_DEADLINE_MISS_PENALTY = -0.3
REWARD_EFFICIENCY_BONUS = 0.2
REWARD_INVALID_ACTION_PENALTY = -0.5
REWARD_ZERO_COMPLETION_PENALTY = -0.3

# ── Hackathon / Infrastructure Required ENV Vars ─────────────────────────────
HF_TOKEN = os.environ.get("HF_TOKEN", "")
MODEL_NAME = os.environ.get("MODEL_NAME", "gpt-4o-mini")
API_BASE_URL = os.environ.get("API_BASE_URL", "https://api.openai.com/v1")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")

# ── Efficiency Thresholds ─────────────────────────────────────────────────────
EFFICIENCY_BUDGET_THRESHOLD = 0.7  
