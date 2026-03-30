"""
AI Workplace Decision Simulator (AWDS) - Email Assistant Pivot
-------------------------------------------------------------
Core OpenEnv environment implementing Email Triage and Task Extraction.
Supports three task modes: easy (triage), medium (extraction), hard (overload).
"""

import copy
from typing import Any, Dict, List, Tuple, Optional, Union

from models import Action, Observation, Resources, StepResult, Task, Email
from tasks.triage import (
    TRIAGE_RESOURCES as EASY_RESOURCES,
    MAX_STEPS as EASY_MAX_STEPS,
    get_initial_observation as easy_obs,
    TRIAGE_GROUND_TRUTH,
)
from tasks.extraction import (
    EXTRACTION_RESOURCES as MEDIUM_RESOURCES,
    MAX_STEPS as MEDIUM_MAX_STEPS,
    get_initial_observation as medium_obs,
    EXTRACTION_GROUND_TRUTH,
)
from tasks.overload import (
    OVERLOAD_RESOURCES as HARD_RESOURCES,
    MAX_STEPS as HARD_MAX_STEPS,
    get_initial_observation as hard_obs,
    OVERLOAD_GROUND_TRUTH,
)
from graders.inbox_grader import grade_inbox

from config import (
    ACTION_BUDGET_COST,
    EXECUTE_TIME_COST_BASE as EXECUTE_TIME_COST,
    PLANNING_TIME_COST,
    REWARD_TASK_COMPLETION_MULTIPLIER,
    REWARD_PRIORITY_1_BONUS,
    REWARD_DEADLINE_MISS_PENALTY,
    REWARD_EFFICIENCY_BONUS,
    REWARD_INVALID_ACTION_PENALTY,
    REWARD_ZERO_COMPLETION_PENALTY,
    EFFICIENCY_BUDGET_THRESHOLD,
)


class AWDSEnv:
    """AI Workplace Decision Simulator environment."""

    TASK_MODES = {"easy", "medium", "hard"}

    def __init__(self, task_mode: str = "easy"):
        if task_mode not in self.TASK_MODES:
            raise ValueError(f"task_mode must be one of {self.TASK_MODES}")
        self.task_mode = task_mode
        self._obs: Observation = None
        self._execution_log: List[dict] = []
        self._cumulative_reward: float = 0.0
        self._invalid_actions: int = 0
        self._initial_resources: Resources = None
        self._max_steps: int = 0

    # ------------------------------------------------------------------
    # Public OpenEnv interface
    # ------------------------------------------------------------------

    def reset(self) -> Observation:
        """Initialize a fresh scenario and return the starting observation."""
        if self.task_mode == "easy":
            self._obs = easy_obs()
            self._initial_resources = EASY_RESOURCES.model_copy()
            self._max_steps = EASY_MAX_STEPS
        elif self.task_mode == "medium":
            self._obs = medium_obs()
            self._initial_resources = MEDIUM_RESOURCES.model_copy()
            self._max_steps = MEDIUM_MAX_STEPS
        else:
            self._obs = hard_obs()
            self._initial_resources = HARD_RESOURCES.model_copy()
            self._max_steps = HARD_MAX_STEPS

        self._execution_log = []
        self._cumulative_reward = 0.0
        self._invalid_actions = 0
        return self._obs

    def step(self, action: Action) -> StepResult:
        """Process one action and return the resulting state."""
        if self._obs is None:
            raise RuntimeError("Call reset() before step().")

        reward = 0.0
        info: Dict[str, Any] = {}
        self._obs.step_count += 1
        step = self._obs.step_count

        # ── Validate action ───────────────────────────────────────────
        if not action.is_valid():
            reward += REWARD_INVALID_ACTION_PENALTY
            self._invalid_actions += 1
            info["event"] = "invalid_action_type"
            info["reward_breakdown"] = {"invalid_action": REWARD_INVALID_ACTION_PENALTY}
            self._cumulative_reward += reward
            done = self._is_done()
            return self._build_result(reward, info, done=done)

        # ── Process actions ───────────────────────────────────────────
        reward_breakdown: Dict[str, float] = {}
        time_cost = PLANNING_TIME_COST # Default action cost

        if action.action_type == "triage_email":
            reward, reward_breakdown = self._handle_triage(action, reward)
        
        elif action.action_type == "extract_task":
            reward, reward_breakdown = self._handle_extract(action, reward)
        
        elif action.action_type == "archive_email":
            reward, reward_breakdown = self._handle_archive(action, reward)

        elif action.action_type == "execute_task":
            reward, reward_breakdown, time_cost = self._handle_execute(action, step, reward)

        elif action.action_type == "delay_task":
            # Just logs it
            reward_breakdown["delay"] = 0.0

        info["reward_breakdown"] = reward_breakdown

        # ── Consume time ──────────────────────────────────────────────
        self._obs.resources.time_remaining = max(
            0, self._obs.resources.time_remaining - time_cost
        )

        # ── Check terminal condition ──────────────────────────────────
        done = self._is_done()
        if done:
            end_reward, end_info = self._terminal_reward()
            reward += end_reward
            info.update(end_info)

        self._cumulative_reward += reward
        info["cumulative_reward"] = round(self._cumulative_reward, 4)
        info["step"] = step

        return self._build_result(reward, info, done=done)

    def state(self) -> Dict[str, Any]:
        """Return the full internal state as a dictionary."""
        if self._obs is None:
            return {"status": "not_initialized"}
        return {
            "task_mode": self.task_mode,
            "step_count": self._obs.step_count,
            "inbox": [e.model_dump() for e in self._obs.inbox],
            "tasks": [t.model_dump() for t in self._obs.tasks],
            "resources": self._obs.resources.model_dump(),
            "execution_log": self._execution_log,
            "cumulative_reward": round(self._cumulative_reward, 4),
            "invalid_actions": self._invalid_actions,
            "done": self._is_done(),
        }

    def grade(self) -> Dict[str, Any]:
        """Run the appropriate grader and return final score."""
        if self._obs is None: return {"score": 0, "reason": "No session"}
        
        if self.task_mode == "easy":
            return grade_inbox(self._obs.inbox, self._obs.tasks, self._execution_log, TRIAGE_GROUND_TRUTH, "triage")
        elif self.task_mode == "medium":
            return grade_inbox(self._obs.inbox, self._obs.tasks, self._execution_log, EXTRACTION_GROUND_TRUTH, "extraction")
        else:
            return grade_inbox(self._obs.inbox, self._obs.tasks, self._execution_log, OVERLOAD_GROUND_TRUTH, "overload")

    # ------------------------------------------------------------------
    # Internal Action Handlers
    # ------------------------------------------------------------------

    def _handle_triage(self, action: Action, reward: float) -> Tuple[float, Dict]:
        breakdown = {}
        email = self._find_email(action.item_id)
        if not email or email.status != "unread":
            reward += REWARD_INVALID_ACTION_PENALTY
            breakdown["invalid_email"] = REWARD_INVALID_ACTION_PENALTY
            return reward, breakdown
        
        email.category = action.category
        email.priority = action.priority
        email.status = "triaged"
        
        # Immediate reward for taking action
        reward += 0.2
        breakdown["triage_action"] = 0.2
        return reward, breakdown

    def _handle_extract(self, action: Action, reward: float) -> Tuple[float, Dict]:
        breakdown = {}
        email = self._find_email(action.item_id)
        if not email:
            reward += REWARD_INVALID_ACTION_PENALTY
            breakdown["invalid_email_for_extraction"] = REWARD_INVALID_ACTION_PENALTY
            return reward, breakdown
        
        new_task = Task(
            id=len(self._obs.tasks) + 1,
            email_id=email.id,
            description=action.description or "No description provided",
            deadline=action.deadline or 10,
            status="pending"
        )
        self._obs.tasks.append(new_task)
        email.status = "triaged" # Mark as triaged if extracted
        
        reward += 0.5
        breakdown["extraction_bonus"] = 0.5
        return reward, breakdown

    def _handle_archive(self, action: Action, reward: float) -> Tuple[float, Dict]:
        breakdown = {}
        email = self._find_email(action.item_id)
        if not email:
            reward += REWARD_INVALID_ACTION_PENALTY
            return reward, breakdown
        
        email.status = "archived"
        breakdown["archived"] = 0.0
        return reward, breakdown

    def _handle_execute(self, action: Action, step: int, reward: float) -> Tuple[float, Dict, int]:
        breakdown = {}
        time_cost = EXECUTE_TIME_COST
        task = self._find_task(action.item_id)

        if not task or task.status != "pending":
            reward += REWARD_INVALID_ACTION_PENALTY
            return reward, breakdown, time_cost
        
        task.status = "completed"
        # Effort cost (defaults to 1 for extracted tasks if not specified in model, can refine)
        time_cost = 1 
        
        task_reward = 0.5
        reward += task_reward
        breakdown["task_execution"] = task_reward
        
        self._execution_log.append({"task_id": task.id, "step": step})
        return reward, breakdown, time_cost

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _find_email(self, email_id: int) -> Optional[Email]:
        for e in self._obs.inbox:
            if e.id == email_id: return e
        return None

    def _find_task(self, task_id: int) -> Optional[Task]:
        for t in self._obs.tasks:
            if t.id == task_id: return t
        return None

    def _terminal_reward(self) -> Tuple[float, Dict]:
        # Reward for efficiency (standard)
        reward = 0.2
        return reward, {"efficiency": 0.2}

    def _is_done(self) -> bool:
        if self._obs is None: return False
        all_emails_handled = all(e.status != "unread" for e in self._obs.inbox)
        all_tasks_done = all(t.status == "completed" for t in self._obs.tasks)
        out_of_time = self._obs.resources.time_remaining <= 0
        return (all_emails_handled and all_tasks_done) or out_of_time

    def _build_result(self, reward: float, info: Dict, done: bool = False) -> StepResult:
        return StepResult(observation=self._obs, reward=round(reward, 4), done=done, info=info)
