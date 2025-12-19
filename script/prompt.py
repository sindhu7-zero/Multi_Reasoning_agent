# script/prompt.py

from pathlib import Path


PROMPTS_DIR = Path(__file__).resolve().parents[1] / "prompt"


def read_prompt(name: str) -> str:
    """
    Read a prompt template from the prompt directory.
    """
    prompt_path = PROMPTS_DIR / name

    if not prompt_path.is_file():
        raise FileNotFoundError(f"Missing prompt file: {prompt_path}")

    return prompt_path.read_text(encoding="utf-8")


# Load prompt templates
planner_prompt = read_prompt("planner_prompt.txt")
executor_prompt = read_prompt("executor_prompt.txt")
verifier_prompt = read_prompt("verifier_prompt.txt")