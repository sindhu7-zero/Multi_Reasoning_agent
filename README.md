# Multi-Step Reasoning Agent with Self-Checking

This project implements a small **multi-step reasoning agent** that can solve structured word problems by planning, executing, and verifying its own solutions.  
The agent hides detailed chain-of-thought while still performing internal reasoning and validation.

This implementation is aligned with the interview assignment requirements and focuses on **clarity, modularity, and correctness**, not UI complexity.

---

## 🧠 Agent Architecture

The agent is divided into **three internal phases**:

### 1. Planner
- Reads the user question
- Produces a concise, ordered plan of actions
- Output is structured JSON (high-level steps only)

### 2. Executor
- Follows the plan step by step
- Performs calculations or logical deductions
- Returns intermediate results and a final answer (JSON only)

### 3. Verifier
- Independently checks the executor output
- Recomputes or validates constraints
- Decides whether the solution is correct or needs retry

The **full chain-of-thought is never exposed to the user**.

---

## 🧩 Prompts

All prompts are stored separately in the `prompt/` directory.

- `planner_prompt.txt` → Generates a step-by-step plan
- `executor_prompt.txt` → Executes the plan and computes results
- `verifier_prompt.txt` → Validates correctness

This separation makes prompts:
- Easy to edit
- Easy to debug
- Swappable with different LLMs

---






