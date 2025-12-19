# script/planner.py

import json
import re
from langchain_core.prompts import ChatPromptTemplate


class PlannerError(Exception):
    pass


def parse_planner_output(text: str) -> dict:
    """
    Extract and parse JSON returned by the planner LLM.
    """
    match = re.search(r"\{[\s\S]*\}", text)
    if not match:
        raise PlannerError(f"No JSON found in planner output:\n{text}")

    raw_json = match.group()

    try:
        return json.loads(raw_json)
    except json.JSONDecodeError as exc:
        raise PlannerError(
            f"Invalid JSON returned by planner:\n{raw_json}"
        ) from exc


def build_planner(llm):
    """
    Build the planner chain: Prompt → LLM
    """
    from script.prompt import planner_prompt
    prompt = ChatPromptTemplate.from_template(planner_prompt)
    return prompt | llm


async def generate_plan(chain, question: str):
    """
    Invoke planner and return the ordered list of plan steps.
    """
    response = await chain.ainvoke({"question": question})
    content = response.content.strip()

    parsed = parse_planner_output(content)

    if "plan" not in parsed or not isinstance(parsed["plan"], list):
        raise PlannerError("Planner output missing 'plan' list")

    return parsed["plan"]