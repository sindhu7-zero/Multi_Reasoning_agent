# script/test.py

import asyncio
import json
from langchain_groq import ChatGroq
from script.agent import ReasoningAgent


# ------------------------
# LLM Configuration
# ------------------------

llm = ChatGroq(
    model="mixtral-8x7b-32768",
    temperature=0
)


# ------------------------
# Test Suite
# ------------------------

async def run_test_suite():
    agent = ReasoningAgent(llm, max_retries=2)
    
    easy_cases = [
        "A train leaves at 14:30 and arrives at 18:05. How long is the journey?",
        "Alice has 3 red apples and twice as many green apples. Total apples?",
        "Tom has 4 chocolates and gets 3 more. How many chocolates?",
        "Divide 100 rupees equally among 4 people. How much each?",
        "A meeting needs 60 minutes. Does 10:00–11:00 fit?",
    ]

    edge_cases = [
        "Train leaves at 23:30 and arrives next day at 01:15. Duration?",
        "A shop gives 30% discount on 500 rupees. What is the final price?",
        "If a meeting starts 09:00 and ends 09:30, does a 30-minute meeting fit exactly?",
        "Alice has 1 red apple and half as many green apples. How many total apples?",
        "A worker earns ₹500/day for 5 days and ₹750/day for 2 days. Total earnings?",
    ]

    print("\n" + "="*60)
    print("MULTI-STEP REASONING AGENT - TEST SUITE")
    print("="*60)

    print("\n### EASY TESTS ###\n")
    for i, case in enumerate(easy_cases, 1):
        result = await agent.solve(case)
        print(f"\n--- Test {i} ---")
        print(f"Question: {case}")
        print(f"Answer: {result['answer']}")
        print(f"Status: {result['status']}")
        print(f"Retries: {result['metadata']['retries']}")
        print(f"Checks Passed: {sum(1 for c in result['metadata']['checks'] if c['passed'])}/{len(result['metadata']['checks'])}")

    print("\n\n### EDGE / TRICKY TESTS ###\n")
    for i, case in enumerate(edge_cases, 1):
        result = await agent.solve(case)
        print(f"\n--- Test {i} ---")
        print(f"Question: {case}")
        print(f"Answer: {result['answer']}")
        print(f"Status: {result['status']}")
        print(f"Retries: {result['metadata']['retries']}")
        print(f"Checks Passed: {sum(1 for c in result['metadata']['checks'] if c['passed'])}/{len(result['metadata']['checks'])}")


# ------------------------
# Entry Point
# ------------------------

if __name__ == "__main__":
    asyncio.run(run_test_suite())