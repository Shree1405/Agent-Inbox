"""
AWDS FastAPI Server
-------------------
Exposes the OpenEnv interface over HTTP for Hugging Face Spaces deployment.
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional
import os

from models import Action, StepResult, ResetResult, StateResult
from env import AWDSEnv

app = FastAPI(
    title="AI Workplace Decision Simulator",
    description="OpenEnv-compliant environment simulating workplace decision-making tasks.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure static directory exists
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
if not os.path.exists(STATIC_DIR):
    os.makedirs(STATIC_DIR)

# Mount static files
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# One environment instance per task mode
_envs: dict[str, AWDSEnv] = {}


def _get_env(task_mode: str) -> AWDSEnv:
    if task_mode not in AWDSEnv.TASK_MODES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid task_mode. Choose from: {AWDSEnv.TASK_MODES}",
        )
    if task_mode not in _envs:
        _envs[task_mode] = AWDSEnv(task_mode=task_mode)
    return _envs[task_mode]


class ResetRequest(BaseModel):
    task_mode: str = "easy"


class StepRequest(BaseModel):
    task_mode: str = "easy"
    action: Action


@app.get("/", response_class=HTMLResponse)
def root():
    """Serve the dashboard UI."""
    index_path = os.path.join(STATIC_DIR, "index.html")
    if os.path.exists(index_path):
        with open(index_path, "r") as f:
            return f.read()
    return """
    <html>
        <body style="background: #111; color: #eee; font-family: sans-serif; display: flex; align-items: center; justify-content: center; height: 100vh;">
            <h1>AWDS Dashboard Loading...</h1>
            <p>Please wait or refresh.</p>
        </body>
    </html>
    """


@app.post("/reset", response_model=ResetResult)
def reset(request: ResetRequest):
    """Initialize or restart the environment for a given task mode."""
    env = _get_env(request.task_mode)
    obs = env.reset()
    return ResetResult(observation=obs)


@app.post("/step", response_model=StepResult)
def step(request: StepRequest):
    """Execute one action in the environment."""
    env = _get_env(request.task_mode)
    if env._obs is None:
        raise HTTPException(status_code=400, detail="Environment not initialized. Call /reset first.")
    result = env.step(request.action)
    return result


@app.get("/state", response_model=StateResult)
def state(task_mode: str = Query(default="easy")):
    """Return the current internal state of the environment."""
    env = _get_env(task_mode)
    return StateResult(state=env.state())


@app.get("/grade")
def grade(task_mode: str = Query(default="easy")):
    """Return the final graded score for the current episode."""
    env = _get_env(task_mode)
    if env._obs is None:
        raise HTTPException(status_code=400, detail="Environment not initialized.")
    return env.grade()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="0.0.0.0", port=7860, reload=False)
