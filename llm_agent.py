"""
AI Agent (LLM).

Wraps a Groq chat model with a tool-calling loop: the model can decide to
call one of the functions defined in tools.py, receive the result, and
then produce a final natural-language reply.
"""

import json
from groq import Groq
import config
from tools import TOOL_SCHEMAS, TOOL_FUNCTIONS

_client = Groq(api_key=config.GROQ_API_KEY)

SYSTEM_PROMPT = (
    "You are a Nemetron, a voice assistant. Your replies are converted "
    "to speech, so keep them short, natural, and conversational, the way a "
    "person would speak out loud. Do not use markdown, bullet points, or "
    "symbols that would sound strange when read aloud. Use the available "
    "tools whenever they would make your answer more accurate or current."
)

MAX_TOOL_ITERATIONS = 5


def get_agent_response(history: list[dict]) -> str:
    """
    Run the agent on a conversation history and return its final text reply.

    Parameters
    ----------
    history: list of {"role": "user" | "assistant", "content": str}

    Returns
    -------
    The assistant's final natural-language response.
    """
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history

    for _ in range(MAX_TOOL_ITERATIONS):
        response = _client.chat.completions.create(
            model=config.LLM_MODEL,
            messages=messages,
            tools=TOOL_SCHEMAS,
            tool_choice="auto",
            temperature=0.6,
        )
        message = response.choices[0].message

        if message.tool_calls:
            # Record the assistant's tool-call request, then execute each
            # tool and feed the results back for the model to read.
            messages.append(message.model_dump(exclude_unset=True))

            for call in message.tool_calls:
                fn_name = call.function.name
                try:
                    args = json.loads(call.function.arguments or "{}")
                except json.JSONDecodeError:
                    args = {}

                fn = TOOL_FUNCTIONS.get(fn_name)
                result = fn(args) if fn else f"Unknown tool: {fn_name}"

                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": call.id,
                        "content": str(result),
                    }
                )
            continue  # give the model another turn to use the tool result

        return (message.content or "").strip()

    return "Sorry, I had trouble completing that request."
