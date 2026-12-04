import os

import anthropic
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic(api_key=os.getenv("CLAUDE_KEY"))

MODEL = "claude-sonnet-5-5"


# --- The actual tool code -------------------------------------------------

def get_revenue(ticker: str, year: str) -> int:
    """Placeholder: always returns 21 until we hook up a real data source."""
    return 21


def get_net_income(ticker: str, year: str) -> int:
    """Placeholder: always returns 5 until we hook up a real data source."""
    return 5


# Maps the tool name Claude asks for -> the Python function that runs it.
TOOL_FUNCTIONS = {
    "get_revenue": get_revenue,
    "get_net_income": get_net_income,
}


# --- The tool description Claude sees -------------------------------------

tools = [
    {
        "name": "get_revenue",
        "description": "Get the revenue for a given stock ticker for a specific year.",
        "input_schema": {
            "type": "object",
            "properties": {
                "ticker": {
                    "type": "string",
                    "description": "Stock ticker symbol, e.g. AAPL",
                },
                "year": {
                    "type": "string",
                    "description": "The year to get revenue for, e.g. 2024",
                },
            },
            "required": ["ticker", "year"],
        },
    },
    {
        "name": "get_net_income",
        "description": "Get the net income (profit after all expenses) for a given stock ticker for a specific year.",
        "input_schema": {
            "type": "object",
            "properties": {
                "ticker": {
                    "type": "string",
                    "description": "Stock ticker symbol, e.g. AAPL",
                },
                "year": {
                    "type": "string",
                    "description": "The year to get net income for, e.g. 2024",
                },
            },
            "required": ["ticker", "year"],
        },
    },
]


# --- The conversation loop ------------------------------------------------

def run_tool(block) -> dict:
    """Run one tool call from Claude and package the result to send back."""
    func = TOOL_FUNCTIONS.get(block.name)
    if func is None:
        return {
            "type": "tool_result",
            "tool_use_id": block.id,
            "content": f"Unknown tool: {block.name}",
            "is_error": True,
        }
    try:
        result = func(**block.input)
        return {"type": "tool_result", "tool_use_id": block.id, "content": str(result)}
    except Exception as e:
        return {
            "type": "tool_result",
            "tool_use_id": block.id,
            "content": f"Error: {e}",
            "is_error": True,
        }


def ask(question: str, max_steps: int = 10) -> str:
    messages = [{"role": "user", "content": question}]

    for step in range(max_steps):
        response = client.messages.create(
            model=MODEL,
            max_tokens=16000,
            tools=tools,
            messages=messages,
        )

        # Keep Claude's full reply in the history (not just the text).
        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason != "tool_use":
            break

        # Claude asked for one or more tools: run them all and send the
        # results back together in a single user message.
        tool_results = [run_tool(b) for b in response.content if b.type == "tool_use"]
        messages.append({"role": "user", "content": tool_results})
    else:
        # The for-loop ran out of steps without Claude finishing.
        return f"Stopped after {max_steps} steps without a final answer."

    if response.stop_reason == "refusal":
        return "Claude declined to answer this request."
    if response.stop_reason == "max_tokens":
        return "Response was cut off (hit max_tokens)."

    return "".join(b.text for b in response.content if b.type == "text")


if __name__ == "__main__":
    print(ask("What was Apple's profit margin (net income / revenue) in 2023?"))
