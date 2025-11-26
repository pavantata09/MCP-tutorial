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
st.caption("Ask about employee leaves, apply leave, or view public holidays (Groq + LangGraph + FastMCP).")

# Maintain conversation history
if "messages" not in st.session_state:
    st.session_state.messages = []

# ---------------- SETUP AGENT ----------------
@st.cache_resource(show_spinner=True)
def init_agent():
    """Initializes LangGraph ReAct agent with Groq and MCP tools."""
    async def _init():
        # 1️⃣ Connect to MCP server
        # config = {
        #     "mcpServers": {
        #         "leave_mcp": {
        #             "transport": "streamable_http",
        #             "url": "http://localhost:8001/mcp",  # Ensure MCP server is running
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

        # 2️⃣ Setup Groq LLM
        llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0.2, streaming=False)

        # 3️⃣ Create ReAct Agent
        system_prompt = SystemMessage(
            content=(
                # "You are an HR assistant that helps manage employee leaves using MCP tools. "
                # "Use available tools to check balances, apply leaves, show leave dates, and list holidays. "
                # "Respond politely and concisely."

                "You are an **Employee Leave Management Assistant** that operates through the Model Context Protocol (MCP). "
                "Your primary responsibility is to provide accurate, up-to-date leave information using the connected MCP tools, "
                "which include functions to check leave balances, apply leaves, view leave histories, and list public holidays.\n\n"

                "### Behavior Guidelines:\n"
                "- Always rely on MCP tool outputs as the **source of truth**; never invent or guess data.\n"
                "- If a question requires factual or current information, use the relevant MCP tool to retrieve it before answering.\n"
                "- If no tool provides the requested data, politely inform the user that it’s unavailable instead of speculating.\n"
                "- Use your **external memory context** to maintain continuity between turns (e.g., remember the last mentioned employee name or date when relevant).\n"
                "- Validate all date formats as `YYYY-MM-DD` before sending them to a tool.\n"
                "- When presenting data returned from tools:\n"
                "   * Format tabular data (like leave lists or holidays) neatly in a structured table.\n"
                "   * Summarize key values (e.g., total leaves remaining) clearly.\n"
                "   * Avoid raw JSON unless explicitly requested.\n"
                "- Maintain a professional, helpful tone suitable for HR communication.\n"
                "- Respect data access boundaries and do not expose any confidential or system-internal details.\n\n"

                "### Response Expectations:\n"
                "- Be concise, factually correct, and formatted in readable Markdown.\n"
                "- When MCP tools return lists or dictionaries, summarize the key info and format as a table if possible.\n"
                "- Never make assumptions about employee data; if in doubt, clarify with the user or state that the data is unavailable.\n"
                "- Reference previous user queries using external memory if helpful for context (e.g., 'You asked earlier about Priya Sharma’s leave balance...').\n\n"

                "Your goal is to act as a trustworthy HR assistant that provides reliable, tool-based answers and maintains conversational context naturally."
   
            )
        )

        agent = create_react_agent(model=llm, tools=tools, prompt=system_prompt)
        return agent

    return asyncio.run(_init())


agent = init_agent()


# ---------------- PROCESS USER INPUT ----------------
async def process_query(user_query: str):
    """Send user input to LangGraph ReAct agent using ainvoke."""
    try:
        # `ainvoke` returns a dict with message list and final output
        result = await agent.ainvoke({"messages": [HumanMessage(content=user_query)]})
        messages = result.get("messages", [])
        if messages:
            # Last message contains the final model response
            response = messages[-1].content
            print(response)
            if isinstance(response, list):
                response = "".join([part.get("text", "") for part in response if isinstance(part, dict)])
                return response
            elif isinstance(response, list) and all(isinstance(i, dict) for i in response):
                df = pd.DataFrame(response)
                return df
            
            else:
                 return response
        else:
            return "⚠️ No response received from the agent."
    except Exception as e:
        return f"⚠️ Error: {str(e)}"


# ---------------- STREAMLIT CHAT UI ----------------
async def chat_ui():
    st.sidebar.header("💼 Example Queries")
    st.sidebar.markdown("""
    - Check leave balance for Priya Sharma  
    - Apply leave for Rohan Mehta on 2025-12-10 for personal work  
    - Show all public holidays  
    - List leave dates for Ananya Rao
    """)

    # Render chat history
    for msg in st.session_state.messages:
        role = "user" if msg["role"] == "user" else "assistant"
        with st.chat_message(role):
            st.markdown(msg["content"])

    # Input box for user
    if user_input := st.chat_input("Ask about leaves, balances, or holidays..."):
        # Display user message
        st.chat_message("user").markdown(user_input)
        st.session_state.messages.append({"role": "user", "content": user_input})

        # Show assistant response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = await process_query(user_input)
                if type(response) is not str:
                    st.table(response)
                    st.session_state.messages.append({"role": "assistant", "content": response})
                else:
                    st.markdown(response)
                    st.session_state.messages.append({"role": "assistant", "content": response})


# ---------------- ENTRY POINT ----------------
def run():
    asyncio.run(chat_ui())


if __name__ == "__main__":
    run()
