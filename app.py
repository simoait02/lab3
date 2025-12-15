import streamlit as st
import requests

from agent import run_travel_agent

MCP_SERVERS: list[tuple[str, str]] = [
    ("Budget Calculator", "http://localhost:3333"),
    ("Destination Search", "http://localhost:3334"),
    ("Weather Service", "http://localhost:3335"),
    ("Currency Converter", "http://localhost:3336"),
    ("Calculator", "http://localhost:3337"),
]

EXAMPLE_REQUESTS: list[str] = [
    "Plan a 5-day trip to Barcelona with budget estimate",
    "I want to visit Paris for 7 days, show me attractions and estimate costs in EUR",
    "Suggest a 3-day Tokyo itinerary with weather considerations",
    "Plan a budget-friendly 4-day trip to Bangkok",
]


def render_mcp_server_status(servers: list[tuple[str, str]]) -> None:
    """Render sidebar section showing health of MCP servers."""
    st.sidebar.header("🛠️ MCP Server Status")

    for name, url in servers:
        try:
            response = requests.get(url, timeout=1)
        except requests.RequestException:
            st.sidebar.error(f"❌ {name}")
            continue

        if response.status_code == 200:
            st.sidebar.success(f"✅ {name}")
        else:
            st.sidebar.error(f"❌ {name}")

    st.sidebar.markdown("---")
    st.sidebar.info("💡 Make sure all MCP servers are running before using the agent!")


st.set_page_config(page_title="Travel Planning Assistant", page_icon="✈️", layout="wide")

st.title("✈️ Agentic Travel Planning Assistant")
st.markdown("*Powered by LangChain and MCP Tools*")

render_mcp_server_status(MCP_SERVERS)

# Main interface
st.header("Plan Your Trip")

st.markdown("### 📝 Example Requests:")
selected_example = st.selectbox("Try an example:", [""] + EXAMPLE_REQUESTS)

user_query = st.text_area(
    "Describe your trip:",
    value=selected_example or "",
    height=100,
    placeholder="E.g., Plan a 5-day trip to Barcelona with estimated budget and suggested activities",
)

col1, col2 = st.columns([1, 5])

with col1:
    plan_button = st.button("🚀 Plan My Trip", type="primary")

with col2:
    clear_button = st.button("🗑️ Clear")

if clear_button:
    st.rerun()

if plan_button and user_query:
    with st.spinner("🤔 Planning your trip... The agent is thinking and using tools..."):
        result = run_travel_agent(user_query)

    st.success("✅ Trip plan ready!")
    st.markdown("### 🗺️ Your Travel Plan")
    st.markdown(result)

    st.download_button(
        label="📥 Download Plan",
        data=result,
        file_name="travel_plan.txt",
        mime="text/plain",
    )

st.markdown("---")
st.markdown("Built with LangChain 🦜 | MCP Tools 🔧 | Streamlit 🎈")