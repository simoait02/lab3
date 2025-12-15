import re
from typing import Any

import requests

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover
    load_dotenv = None  # type: ignore[assignment]

if load_dotenv is not None:
    load_dotenv()

MCP_BASE_URLS: dict[str, str] = {
    "budget": "http://localhost:3333",
    "destination": "http://localhost:3334",
    "weather": "http://localhost:3335",
    "currency": "http://localhost:3336",
}

DEFAULT_DESTINATION = "Barcelona"
DEFAULT_DAYS = 5

KNOWN_DESTINATIONS: dict[str, str] = {
    "barcelona": "Barcelona",
    "paris": "Paris",
    "tokyo": "Tokyo",
    "new york": "New York",
    "london": "London",
    "rome": "Rome",
    "bangkok": "Bangkok",
    "dubai": "Dubai",
    "singapore": "Singapore",
    "amsterdam": "Amsterdam",
    "berlin": "Berlin",
    "madrid": "Madrid",
    "vienna": "Vienna",
    "prague": "Prague",
    "lisbon": "Lisbon",
}


def _post_json(base_url: str, path: str, payload: dict[str, Any], *, timeout_s: int = 5) -> dict[str, Any]:
    """POST JSON to an MCP service and return JSON response or an error dict."""
    try:
        response = requests.post(f"{base_url}{path}", json=payload, timeout=timeout_s)
        response.raise_for_status()
        data: Any = response.json()
        return data if isinstance(data, dict) else {"data": data}
    except requests.RequestException as exc:
        return {"error": str(exc)}


def estimate_budget_tool(destination: str, days: int) -> dict[str, Any]:
    """Estimate travel budget."""
    return _post_json(
        MCP_BASE_URLS["budget"],
        "/estimate_budget",
        {"destination": destination, "days": days},
    )


def search_destination_tool(destination: str) -> dict[str, Any]:
    """Search for attractions."""
    return _post_json(
        MCP_BASE_URLS["destination"],
        "/search_destination",
        {"destination": destination},
    )


def get_weather_tool(destination: str, month: int | None = None) -> dict[str, Any]:
    """Get weather info."""
    payload: dict[str, Any] = {"destination": destination}
    if month is not None:
        payload["month"] = month
    return _post_json(MCP_BASE_URLS["weather"], "/get_weather", payload)


def convert_currency_tool(amount: float, from_currency: str, to_currency: str) -> dict[str, Any]:
    """Convert currency."""
    return _post_json(
        MCP_BASE_URLS["currency"],
        "/convert",
        {"amount": amount, "from_currency": from_currency, "to_currency": to_currency},
    )


def extract_destination_and_days(user_request: str) -> tuple[str, int]:
    """Extract destination and days from user request using simple pattern matching."""
    user_text = user_request.lower()

    destination = DEFAULT_DESTINATION
    for key, pretty_name in KNOWN_DESTINATIONS.items():
        if key in user_text:
            destination = pretty_name
            break

    days = DEFAULT_DAYS
    day_match = re.search(r"(\d+)\s*-?\s*day", user_text)
    if day_match:
        requested_days = int(day_match.group(1))
        days = requested_days

    return destination, days


def format_travel_plan(
        destination: str,
        days: int,
        budget_info: dict[str, Any],
        destination_info: dict[str, Any],
        weather_info: dict[str, Any],
) -> str:
    """Format a comprehensive travel plan from the gathered information."""
    plan = f"# 🌍 {destination} Travel Plan - {days} Days\n\n"

    # Overview
    plan += "## 📍 Overview\n\n"
    plan += f"Welcome to your {days}-day adventure in {destination}! "
    plan += "This vibrant destination offers a perfect blend of culture, cuisine, and unforgettable experiences.\n\n"

    # Budget Breakdown
    plan += "## 💰 Budget Breakdown\n\n"
    if "error" not in budget_info:
        if "total_budget" in budget_info:
            plan += f"**Total Estimated Budget:** ${budget_info.get('total_budget', 'N/A')}\n\n"

        if "breakdown" in budget_info:
            plan += "### Daily Costs:\n"
            breakdown = budget_info["breakdown"]
            if isinstance(breakdown, dict):
                for category, amount in breakdown.items():
                    plan += f"- **{str(category).replace('_', ' ').title()}:** ${amount}\n"
            plan += "\n"
    else:
        plan += f"⚠️ Budget service unavailable: {budget_info.get('error', 'Unknown error')}\n\n"

    # Attractions & Activities
    plan += "## 🎯 Suggested Activities & Attractions\n\n"
    if "error" not in destination_info:
        attractions = destination_info.get("attractions", [])
        if isinstance(attractions, list):
            for i, attraction in enumerate(attractions[:10], 1):
                if isinstance(attraction, dict):
                    name = attraction.get("name", "Unnamed")
                    desc = attraction.get("description", "")
                    plan += f"{i}. **{name}**"
                    if desc:
                        plan += f" - {desc}"
                    plan += "\n"
                else:
                    plan += f"{i}. {attraction}\n"
            plan += "\n"
    else:
        plan += f"⚠️ Destination service unavailable: {destination_info.get('error', 'Unknown error')}\n\n"

    # Weather
    plan += "## 🌤️ Weather Considerations\n\n"
    if "error" not in weather_info:
        if "temperature" in weather_info:
            plan += f"**Temperature:** {weather_info.get('temperature', 'N/A')}\n"
        if "conditions" in weather_info:
            plan += f"**Conditions:** {weather_info.get('conditions', 'N/A')}\n"
        if "recommendation" in weather_info:
            plan += f"\n💡 **Tip:** {weather_info.get('recommendation', '')}\n"
        plan += "\n"
    else:
        plan += f"⚠️ Weather service unavailable: {weather_info.get('error', 'Unknown error')}\n\n"

    # Practical Tips
    plan += "## 📌 Practical Tips\n\n"
    plan += f"- **Duration:** {days} days is a great amount of time to explore {destination}\n"
    plan += "- **Transportation:** Consider getting a local transit pass for savings\n"
    plan += "- **Booking:** Book accommodations and major attractions in advance\n"
    plan += "- **Local Currency:** Exchange some cash for small purchases\n"
    plan += "- **Safety:** Keep copies of important documents\n\n"

    plan += "---\n\n"
    plan += "✨ **Have a wonderful trip!** Safe travels!\n"
    return plan


def run_travel_agent(user_request: str) -> str:
    """Run the travel planning agent with a user request."""
    try:
        destination, days = extract_destination_and_days(user_request)

        print(f"\n🎯 Planning trip to {destination} for {days} days...\n")

        print("📊 Fetching budget information...")
        budget_info = estimate_budget_tool(destination, days)

        print("🏛️ Searching for attractions...")
        destination_info = search_destination_tool(destination)

        print("🌤️ Checking weather conditions...")
        weather_info = get_weather_tool(destination)

        print("✍️ Generating travel plan...\n")
        return format_travel_plan(destination, days, budget_info, destination_info, weather_info)

    except Exception as e:
        return f"""❌ **Error running agent:** {str(e)}

**Troubleshooting:**
- Make sure all MCP servers are running on ports 3333-3337
- Check that your OpenAI API key is set in the .env file
- Verify the servers are responding at:
  - http://localhost:3333 (Budget)
  - http://localhost:3334 (Destination)
  - http://localhost:3335 (Weather)
  - http://localhost:3336 (Currency)
  - http://localhost:3337 (Calculator)
"""