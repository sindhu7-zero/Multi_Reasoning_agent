# script/agent.py

import asyncio
from langchain_groq import ChatGroq
from script.planner import build_planner, generate_plan
from script.executor import build_executor, run_executor
from script.verifier import build_verifier, run_verifier


class ReasoningAgent:
    """
    Multi-step reasoning agent with self-checking and retry logic.
    """
    
    def __init__(self, llm, max_retries=2):
        self.llm = llm
        self.max_retries = max_retries
        self.planner = build_planner(llm)
        self.executor = build_executor(llm)
        self.verifier = build_verifier(llm)
    
    async def solve(self, question: str) -> dict:
        """
        Solve a question with planning, execution, verification, and retry logic.
        
        Returns JSON matching the assignment spec:
        {
            "answer": str,
            "status": "success" | "failed",
            "reasoning_visible_to_user": str,
            "metadata": {
                "plan": list,
                "checks": list,
                "retries": int
            }
        }
        """
        retries = 0
        all_checks = []
        plan = None
        
        while retries <= self.max_retries:
            try:
                # Phase 1: Planning
                if plan is None or retries > 0:
                    plan = await generate_plan(self.planner, question)
                
                # Phase 2: Execution
                execution = await run_executor(self.executor, question, plan)
                
                # Phase 3: Verification
                verification = await run_verifier(self.verifier, question, execution)
                
                # Track this attempt's checks
                checks = verification.get("checks", [])
                all_checks.extend(checks)
                
                # Check if verification passed
                if verification.get("passed", False):
                    return {
                        "answer": execution.get("final_answer", "No answer provided"),
                        "status": "success",
                        "reasoning_visible_to_user": execution.get("explanation", ""),
                        "metadata": {
                            "plan": plan,
                            "checks": all_checks,
                            "retries": retries
                        }
                    }
                
                # Verification failed, retry
                retries += 1
                if retries <= self.max_retries:
                    # Add failure note
                    all_checks.append({
                        "check_name": f"retry_{retries}",
                        "passed": False,
                        "details": verification.get("recommendation", "Retrying due to verification failure")
                    })
                
            except Exception as e:
                retries += 1
                all_checks.append({
                    "check_name": f"error_attempt_{retries}",
                    "passed": False,
                    "details": str(e)
                })
                
                if retries > self.max_retries:
                    break
        
        # All retries exhausted
        return {
            "answer": "Unable to solve",
            "status": "failed",
            "reasoning_visible_to_user": f"Failed to solve after {self.max_retries} retries. Check metadata for details.",
            "metadata": {
                "plan": plan or [],
                "checks": all_checks,
                "retries": retries
            }
        }


async def solve_question(question: str, llm=None) -> dict:
    """
    Convenience function to solve a single question.
    """
    if llm is None:
        llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)
    
    agent = ReasoningAgent(llm, max_retries=2)
    return await agent.solve(question)