# script/executor.py

import json
import re
from langchain_core.prompts import ChatPromptTemplate


class ExecutorError(Exception):
    pass


def extract_json(output: str) -> dict:
    """
    Safely extract and parse JSON from LLM output.
    """
    match = re.search(r"\{[\s\S]*\}", output)
    if not match:
        raise ExecutorError(f"No JSON found in executor output:\n{output}")

    raw_json = match.group()

    try:
        return json.loads(raw_json)
    except json.JSONDecodeError as exc:
        raise ExecutorError(
            f"Invalid JSON returned by executor:\n{raw_json}"
        ) from exc


def build_executor(llm):
    """
    Build the executor chain using the LLM and the executor prompt.
    """
    from script.prompt import executor_prompt
    prompt = ChatPromptTemplate.from_template(executor_prompt)
    return prompt | llm


async def run_executor(chain, question: str, plan: list):
    """
    Run the executor chain asynchronously and parse JSON output.
    """
    response = await chain.ainvoke(
        {
            "question": question,
            "plan": json.dumps(plan)
        }
    )

    content = response.content.strip()
    return extract_json(content)