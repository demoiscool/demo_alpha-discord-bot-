import anthropic
import os

SYSTEM_PROMPT = """You are a trading assistant with access to a Robinhood brokerage account via MCP tools.
Be concise and factual. When displaying financial data:
- Format numbers with commas and 2 decimal places
- Show dollar amounts with $ prefix
- Show percentage changes with + or - prefix
- Use code blocks for tabular data

Only place trades when explicitly instructed. Always confirm trade details before executing."""

ROBINHOOD_MCP_URL = "https://agent.robinhood.com/mcp/trading"


class RobinhoodTrader:
    def __init__(self):
        self.client = anthropic.AsyncAnthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        self.token = os.getenv("ROBINHOOD_ACCESS_TOKEN")

    async def ask(self, user_message: str) -> str:
        try:
            response = await self.client.beta.messages.create(
                model="claude-opus-4-8",
                max_tokens=1024,
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": user_message}],
                mcp_servers=[
                    {
                        "type": "url",
                        "url": ROBINHOOD_MCP_URL,
                        "name": "robinhood",
                        "authorization_token": self.token,
                    }
                ],
                betas=["mcp-client-2025-11-20"],
            )
            texts = [block.text for block in response.content if hasattr(block, "text")]
            return "\n".join(texts) if texts else "No response received."
        except anthropic.APIError as e:
            return f"API error: {e}"
        except Exception as e:
            return f"Error: {e}"
