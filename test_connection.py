import os
import anthropic

from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic(
	api_key=os.getenv("CLAUDE_KEY")
)

response = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=100,
    messages=[
        {"role": "user", "content": "Hello! How are you?"}
    ]
)

print(response)


