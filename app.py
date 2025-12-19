# app.py

import streamlit as st
import asyncio
import os
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Verify the API key is loaded
if not os.getenv("GROQ_API_KEY"):
    st.error("⚠️ GROQ_API_KEY not found in environment variables. Please check your .env file.")
    st.stop()

# Import agent
from script.agent import ReasoningAgent
from langchain_groq import ChatGroq

# Initialize LLM
try:
    llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)
except Exception as e:
    st.error(f"Failed to initialize ChatGroq: {e}")
    st.stop()

# Streamlit page configuration
st.set_page_config(page_title="Reasoning Agent", layout="centered")
st.title("🧠 Multi-Step Reasoning Agent")
st.write("Enter a question and the agent will plan, execute, and verify the solution with self-checking.")

# User input
question = st.text_area("Enter your question:", height=120, placeholder="E.g., If a train leaves at 14:30 and arrives at 18:05, how long is the journey?")
run_button = st.button("Solve", type="primary")

# Initialize agent
agent = ReasoningAgent(llm, max_retries=2)

if run_button and question.strip():
    try:
        # Run async agent
        with st.spinner("🤔 Thinking..."):
            result = asyncio.run(agent.solve(question))

        # Display status
        if result["status"] == "success":
            st.success("✅ Solution Found!")
        else:
            st.error("❌ Failed to Solve")

        # Display main answer
        st.subheader("📝 Answer")
        st.info(result["answer"])

        # Display reasoning
        st.subheader("💡 Reasoning")
        st.write(result["reasoning_visible_to_user"])

        # Expandable metadata
        with st.expander("🔍 Debug Information (Metadata)"):
            st.markdown("**Plan:**")
            st.json(result["metadata"]["plan"])
            
            st.markdown("**Verification Checks:**")
            for check in result["metadata"]["checks"]:
                status_icon = "✅" if check["passed"] else "❌"
                st.markdown(f"{status_icon} **{check['check_name']}**: {check['details']}")
            
            st.markdown(f"**Retries:** {result['metadata']['retries']}")
        
        # Show full JSON
        with st.expander("📄 Full JSON Response"):
            st.json(result)
    
    except Exception as e:
        st.error(f"❌ Error running agent: {str(e)}")
        st.exception(e)