# script/verifier.py

import json
import re
from langchain_core.prompts import ChatPromptTemplate


class VerifierError(Exception):
    pass


def parse_verifier_output(text: str) -> dict:
    """
    Extract and parse JSON returned by the verifier LLM.
    """
    match = re.search(r"\{[\s\S]*\}", text)
    if not match:
        raise VerifierError(f"No JSON found in verifier output:\n{text}")

    raw_json = match.group()

    try:
        return json.loads(raw_json)
    except json.JSONDecodeError as exc:
        raise VerifierError(
            f"Invalid JSON returned by verifier:\n{raw_json}"
        ) from exc


def build_verifier(llm):
    """
    Build the verifier chain: Prompt → LLM
    """
    from script.prompt import verifier_prompt
    prompt = ChatPromptTemplate.from_template(verifier_prompt)
    return prompt | llm


async def run_verifier(chain, question: str, solution: dict):
    """
    Invoke verifier and return verification result.
    """
    response = await chain.ainvoke(
        {
            "question": question,
            "solution_json": json.dumps(solution, indent=2)
        }
    )

    content = response.content.strip()
    result = parse_verifier_output(content)

    if "passed" not in result:
        raise VerifierError("Verifier output missing 'passed' field")

    return result