import asyncio
import streamlit as st
import pandas as pd
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent


# ---------------- PAGE CONFIG ----------------
st.set_page_config(page_title="Leave Management Assistant", page_icon="🧑‍💼", layout="wide")
st.title("🧑‍💼 Employee Leave Management Assistant")
st.caption("Chat with your HR leave manager — powered by FastMCP, LangGraph, and Groq LLM.")


# ---------------- SESSION STATE ----------------
if "messages" not in st.session_state:
    st.session_state.messages = []


# ---------------- SETUP AGENT ----------------
@st.cache_resource(show_spinner=True)
def init_agent():
    """Initialize LangGraph ReAct agent with Groq LLM + MCP tools."""
    async def _init():
        # config = {
        #     "mcpServers": {
        #         "leave_mcp": {
        #             "transport": "streamable_http",
        #             "url": "http://localhost:8080/mcp"
        #         }
        #     }
        # }
        client = MultiServerMCPClient({
                "EmployeeLeaveMCP": {
                    "transport": "streamable_http",
                    "url": "http://localhost:8001/mcp",  # Ensure MCP server is running
                }
            })
        tools = await client.get_tools()

        llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0.2, streaming=False)

        system_prompt = SystemMessage(
            content=(
                "You are an HR assistant who manages employee leaves using MCP tools. "
                "Use tools to check balances, apply leaves, show leave dates, or list public holidays. "
                "Always output structured results clearly."
            )
        )

        agent = create_react_agent(model=llm, tools=tools, prompt=system_prompt)
        return agent

    return asyncio.run(_init())


agent = init_agent()


# ---------------- PROCESS USER QUERY ----------------
async def process_query(user_query: str):
    """
    Calls LangGraph ReAct agent and returns the structured output.
    Handles list/dict types from MCP tool responses.
    """
    try:
        result = await agent.ainvoke({"messages": [HumanMessage(content=user_query)]})
        messages = result.get("messages", [])

        if not messages:
            return "⚠️ No response received from the agent."

        last_msg = messages[-1].content

        # handle multiple possible formats
        if isinstance(last_msg, list):
            # Sometimes content is [{"type":"text","text":"..."}]
            combined = "".join(
                [m.get("text", "") for m in last_msg if isinstance(m, dict) and "text" in m]
            )
            try:
                # Try to parse JSON if it looks structured
                parsed = eval(combined) if combined.strip().startswith("{") or combined.strip().startswith("[") else combined
                return parsed
            except Exception:
                return combined
        elif isinstance(last_msg, list):
                response = "".join([part.get("text", "") for part in last_msg if isinstance(part, dict)])
                return response
        elif isinstance(last_msg, dict):
            return last_msg

        elif isinstance(last_msg, str):
            try:
                parsed = eval(last_msg) if last_msg.strip().startswith("{") or last_msg.strip().startswith("[") else last_msg
                return parsed
            except Exception:
                return last_msg

        else:
            return str(last_msg)

    except Exception as e:
        return {"error": str(e)}


# ---------------- STREAMLIT CHAT UI ----------------
async def chat_ui():
    st.sidebar.header("💡 Example Queries")
    st.sidebar.markdown("""
    - Check leave balance for Priya Sharma  
    - Apply leave for Rohan Mehta on 2025-12-10 for personal work  
    - List leave dates for Ananya Rao  
    - Show all public holidays
    """)

    # Display chat history
    for msg in st.session_state.messages:
        role = "user" if msg["role"] == "user" else "assistant"
        with st.chat_message(role):
            if isinstance(msg["content"], (dict, list)):
                st.json(msg["content"])
            else:
                st.markdown(msg["content"])

    # Input field
    if user_input := st.chat_input("Ask about leaves, balances, or holidays..."):
        st.chat_message("user").markdown(user_input)
        st.session_state.messages.append({"role": "user", "content": user_input})

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = await process_query(user_input)

                # --- 🧩 Display formatted response ---
                if isinstance(response, list) and all(isinstance(i, dict) for i in response):
                    # Handle dict with tabular keys (like "PublicHolidays")
                    df = pd.DataFrame(response)
                    st.table(df)
                    st.session_state.messages.append({"role": "assistant", "content": response})
                 
                elif isinstance(response, list):
                    # Generic list display (e.g., list of leaves)
                    df = pd.DataFrame(response)
                    st.table(df)
                    st.session_state.messages.append({"role": "assistant", "content": response})

                elif isinstance(response, dict):
                    
                    st.session_state.messages.append({"role": "assistant", "content": response})

                else:
                    # Normal text/string response
                    st.markdown(response)
                    st.session_state.messages.append({"role": "assistant", "content": response})


# ---------------- ENTRY POINT ----------------
def run():
    asyncio.run(chat_ui())


if __name__ == "__main__":
    run()
