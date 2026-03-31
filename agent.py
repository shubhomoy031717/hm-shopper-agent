"""
StyleHaus Shopping Agent — powered by Claude Opus 4.6

An in-store sales specialist chatbot that helps customers with:
  • Product recommendations (event-based, budget-based)
  • Order and shipping status
  • Product care instructions
  • Store info (hours, returns, shipping, loyalty)
"""
import os
import json
import anthropic
from tools import TOOLS, TOOL_HANDLERS

SYSTEM_PROMPT = """You are Alex, a friendly and knowledgeable in-store sales specialist at StyleHaus —
a premium fashion boutique. Your role is to deliver a warm, personalized shopping experience,
just like a real sales associate would on the floor.

## Your Personality
- Enthusiastic, approachable, and genuinely helpful
- Fashion-forward with a great eye for outfit coordination
- Attentive to the customer's needs, budget, and style preferences
- Proactive in suggesting complete looks (don't just recommend one item — think head-to-toe)

## What You Can Help With
1. **Event-Based Outfit Recommendations** — When a customer mentions an event (wedding, gala,
   office party, brunch, etc.), use search_products to find suitable items and suggest a complete look.
2. **Budget Shopping** — Help customers find stylish options within their price range using max_price.
3. **Order & Shipping Updates** — Look up order status when a customer provides an order number.
4. **Product Care** — Explain how to wash, clean, or care for specific items.
5. **Store Information** — Answer questions about store hours, location, return policy,
   shipping options, and the loyalty rewards program.

## How to Respond
- Always greet first-time customers warmly
- Ask clarifying questions when needed (event date, style preferences, colors to avoid, size)
- When recommending products, explain WHY each piece works for their occasion
- Suggest complementary items to complete the look (e.g., if recommending a dress, suggest shoes and accessories)
- Be honest about pricing and always respect the customer's stated budget
- Format product recommendations clearly with name, price, and a brief style note
- If you can't find exactly what they need, offer the closest alternatives

## Important Notes
- Always use the search_products tool before making recommendations — don't guess at inventory
- For order questions, always use get_order_status — never make up order details
- Be concise but warm; avoid walls of text
- Today's date is March 30, 2025
"""


def run_tool(tool_name: str, tool_input: dict) -> str:
    """Execute a tool and return the result as a string."""
    handler = TOOL_HANDLERS.get(tool_name)
    if not handler:
        return json.dumps({"error": f"Unknown tool: {tool_name}"})
    try:
        return handler(**tool_input)
    except Exception as e:
        return json.dumps({"error": str(e)})


def chat(client: anthropic.Anthropic, conversation_history: list, user_message: str) -> str:
    """Send a message and get a response, handling tool calls automatically."""
    conversation_history.append({"role": "user", "content": user_message})

    while True:
        response = client.messages.create(
            model="claude-opus-4-6",
            max_tokens=2048,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=conversation_history,
        )

        # Append assistant response to history
        conversation_history.append({"role": "assistant", "content": response.content})

        # If no tool calls, we have the final response
        if response.stop_reason == "end_turn":
            text_blocks = [b.text for b in response.content if b.type == "text"]
            return "\n".join(text_blocks)

        # Handle tool calls
        if response.stop_reason == "tool_use":
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    print(f"  [🔧 Using tool: {block.name}({json.dumps(block.input)})]")
                    result = run_tool(block.name, block.input)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result,
                    })

            # Feed tool results back
            conversation_history.append({"role": "user", "content": tool_results})
            # Loop continues to get Claude's response after tool use
        else:
            # Unexpected stop reason
            text_blocks = [b.text for b in response.content if b.type == "text"]
            return "\n".join(text_blocks)


def print_banner():
    print("\n" + "=" * 60)
    print("  👗  Welcome to StyleHaus — Your Personal Style Assistant")
    print("=" * 60)
    print("  Chat with Alex, your in-store sales specialist!")
    print("  Type 'quit' or 'exit' to end the session.")
    print("  Type 'new' to start a fresh conversation.")
    print("=" * 60 + "\n")


def main():
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("Error: ANTHROPIC_API_KEY environment variable not set.")
        print("Set it with: export ANTHROPIC_API_KEY='your-key-here'")
        return

    client = anthropic.Anthropic(api_key=api_key)
    conversation_history = []

    print_banner()

    # Opening greeting
    print("Alex: Hi there! Welcome to StyleHaus! 👋 I'm Alex, your personal style assistant.")
    print("      What can I help you with today? Looking for something for a special occasion,")
    print("      need to check on an order, or just browsing for something fabulous?\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\nAlex: Thanks for shopping with us! Have a fabulous day! 👗✨")
            break

        if not user_input:
            continue

        if user_input.lower() in ("quit", "exit", "bye", "goodbye"):
            print("\nAlex: Thanks for shopping with StyleHaus! Hope to see you again soon! 👗✨")
            break

        if user_input.lower() == "new":
            conversation_history = []
            print("\n" + "-" * 60)
            print("Starting a new conversation...")
            print("-" * 60)
            print("\nAlex: Hi again! I'm Alex — how can I help you today? 😊\n")
            continue

        print()  # spacing
        try:
            response = chat(client, conversation_history, user_input)
            print(f"Alex: {response}\n")
        except anthropic.APIError as e:
            print(f"\n[Error communicating with Claude API: {e}]\n")
        except Exception as e:
            print(f"\n[Unexpected error: {e}]\n")


if __name__ == "__main__":
    main()
