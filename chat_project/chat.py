"""
Interactive CLI chat with Claude (claude-opus-4-6).

Run:
    python chat.py

Commands during chat:
    /clear   - Start a new conversation
    /quit    - Exit
"""

import anthropic

MODEL = "claude-opus-4-6"
SYSTEM_PROMPT = "You are a helpful assistant."
MAX_TOKENS = 16000


def print_divider():
    print("-" * 50)


def chat():
    client = anthropic.Anthropic()
    messages: list[anthropic.types.MessageParam] = []

    print("Claude Chat  (model: {})".format(MODEL))
    print("Commands: /clear  /quit")
    print_divider()

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue

        if user_input == "/quit":
            print("Goodbye!")
            break

        if user_input == "/clear":
            messages = []
            print("[Conversation cleared]")
            print_divider()
            continue

        messages.append({"role": "user", "content": user_input})

        try:
            with client.messages.stream(
                model=MODEL,
                max_tokens=MAX_TOKENS,
                system=SYSTEM_PROMPT,
                messages=messages,
                thinking={"type": "adaptive"},
            ) as stream:
                print("Claude: ", end="", flush=True)
                collected_text = []

                for event in stream:
                    if event.type == "content_block_delta":
                        if event.delta.type == "text_delta":
                            print(event.delta.text, end="", flush=True)
                            collected_text.append(event.delta.text)

                print()  # newline after response

            # Append assistant reply to history
            assistant_text = "".join(collected_text)
            messages.append({"role": "assistant", "content": assistant_text})

        except anthropic.AuthenticationError:
            print("\nError: Invalid API key. Set ANTHROPIC_API_KEY and retry.")
            break
        except anthropic.RateLimitError:
            print("\nError: Rate limited. Please wait and try again.")
        except anthropic.APIConnectionError:
            print("\nError: Could not connect to the API. Check your network.")
        except anthropic.APIStatusError as e:
            print(f"\nAPI error {e.status_code}: {e.message}")

        print_divider()


if __name__ == "__main__":
    chat()
