# Agent-Inbox

An **OpenEnv-compliant benchmark environment** that simulates real-world professional email management and task scheduling for AI agent evaluation.

---

## 🚀 Motivation: Why This Project?

Most AI benchmarks use abstract games or simple logic puzzles. However, the most common task for a professional AI assistant is **Inbox Management** — triaging high volumes of unorganized communication, extracting actionable requirements, and prioritizing execution under pressure.

This project provides a rigorous, reproducible environment for evaluating how well an AI agent can:
1. **Understand Intent**: Correctly categorize bugs, features, and spam from raw email text.
2. **Handle Context**: Extract precise tasks and deadlines from complex threads.
3. **Prioritize**: Manage a crisis "Inbox Overload" scenario where time is limited and deadlines conflict.

---

## 📋 Task Descriptions

### 🟢 Easy — Inbox Triage
**Role:** Junior Assistant  
**Scenario:** A cluttered inbox with 5 unread messages.  
**Goal:** Categorize each email correctly (Bug, Feature, FYI, Spam, Meeting) and assign appropriate priorities.  
**Grader:** `correct_categories / total_emails`

### 🟡 Medium — Action Extraction
**Role:** Mid-Level Assistant  
**Scenario:** Complex email threads containing hidden actionable requests.  
**Goal:** Extract detailed `Task` objects with correct descriptions and deadlines.  
**Grader:** `correct_extractions / expected_tasks`

### 🔴 Hard — Inbox Overload Crisis
**Role:** Senior Project Manager  
**Scenario:** A "Friday Afternoon Crisis" with 10+ competing emails, tight deadlines, and critical production bugs.  
**Goal:** Triage, extract, and execute as many critical tasks as possible within a strict "Time Remaining" limit.  
**Grader:** Weighted score of triage accuracy + high-priority task extraction + completion rate.

---

## 📊 Baseline Scores (Heuristic)

The following scores were achieved using a **Rule-Based Heuristic** (`runner.py`) that uses simple keyword matching. This sets the floor that a sophisticated LLM (like GPT-4o) should aim to beat.

| Scenario | Mode | Metric | Heuristic Score |
| :--- | :--- | :--- | :--- |
| **Easy** | Triage | Accuracy | **0.4000** |
| **Medium** | Extraction | Extraction Rate | **0.0000** |
| **Hard** | Overload | Weighted Performance | **0.1200** |

---

## 🔍 OpenEnv Observation & Action Space

### Observation Space (JSON)
```json
{
  "inbox": [
    {
      "id": 1,
      "sender": "qa@company.com",
      "subject": "Bug: Login flickering",
      "body": "Users report the button flashes. Urgency: High.",
      "category": null,
      "status": "unread"
    }
  ],
  "tasks": [],
  "resources": {
    "time_remaining": 10,
    "budget_remaining": 100.0
  },
  "step_count": 0
}
```

### Action Space (JSON)
| Action Type | Payload Requirements | Effect |
| :--- | :--- | :--- |
| `triage_email` | `item_id`, `category`, `priority` | Sets metadata for an unread email |
| `extract_task` | `item_id`, `description`, `deadline` | Creates a new Task from an email |
| `execute_task` | `item_id` | Completes a pending task |
| `archive_email`| `item_id` | Removes email from active view |

---

## 🛠️ Setup & Usage

### Running Locally
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start the API & Dashboard
python api.py
# Environment available at http://localhost:7860
```

### Running the Benchmark
```bash
# 1. Run the Heuristic Baseline
python runner.py

# 2. Run the LLM Inference (Requires OpenAI Key)
export OPENAI_API_KEY=sk-...
python inference.py
```

### Docker
```bash
docker build -t workplace-assistant .
docker run -p 7860:7860 workplace-assistant
```

---

## 🏗️ Project Structure
```
agent-inbox/
├── env.py              # Core OpenEnv logic (reset, step, state)
/Users/shubaashreesuresh/Downloads/meta /files/
```

## ⚖️ License
MIT
