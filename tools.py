"""
Tools the AI agent can call.

Each tool has:
  1. A JSON schema describing it to the LLM (TOOL_SCHEMAS), following the
     OpenAI/Groq function-calling format.
  2. A plain Python function that actually executes it (TOOL_FUNCTIONS).

Add new tools by writing a function + schema and registering both below.
"""

from datetime import datetime
import requests


def get_current_time(_args: dict | None = None) -> str:
    """Return the current date and time."""
    return datetime.now().strftime("%A, %d %B %Y, %I:%M %p")


def get_weather(args: dict) -> str:
    """Look up current weather for a city using the free Open-Meteo API."""
    city = (args or {}).get("city", "").strip()
    if not city:
        return "Please specify a city."

    try:
        geo = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city, "count": 1},
            timeout=10,
        ).json()

        if not geo.get("results"):
            return f"I couldn't find a location called {city}."

        place = geo["results"][0]
        lat, lon = place["latitude"], place["longitude"]

        weather = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={"latitude": lat, "longitude": lon, "current_weather": True},
            timeout=10,
        ).json()

        current = weather.get("current_weather", {})
        temp = current.get("temperature")
        wind = current.get("windspeed")
        return (
            f"It's currently {temp} degrees Celsius in {place['name']}, "
            f"with wind speeds around {wind} kilometers per hour."
        )
    except Exception as exc:  # noqa: BLE001
        return f"I couldn't fetch the weather right now ({exc})."


def calculate(args: dict) -> str:
    """Safely evaluate a basic arithmetic expression."""
    expression = (args or {}).get("expression", "").strip()
    allowed_chars = set("0123456789+-*/(). ")

    if not expression or not set(expression).issubset(allowed_chars):
        return "That doesn't look like a valid arithmetic expression."

    try:
        result = eval(expression, {"__builtins__": {}}, {})  # noqa: S307
        return f"The result is {result}."
    except Exception:  # noqa: BLE001
        return "I couldn't calculate that."


TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get the current date and time.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get the current weather conditions for a given city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "City name, e.g. 'Karachi'"}
                },
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Evaluate a basic arithmetic expression (add, subtract, multiply, divide).",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "Arithmetic expression, e.g. '12 * 7 + 3'",
                    }
                },
                "required": ["expression"],
            },
        },
    },
]

TOOL_FUNCTIONS = {
    "get_current_time": get_current_time,
    "get_weather": get_weather,
    "calculate": calculate,
}
