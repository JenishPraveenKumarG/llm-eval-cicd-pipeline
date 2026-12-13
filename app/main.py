"""ShopEase terminal interface (entry point).

Run from the repository root:
    python -m app.main

Type a question and press Enter. Type "exit" or "quit" (or press Ctrl+C) to leave.
"""

import sys

from app import llm

EXIT_COMMANDS = {"exit", "quit"}


def main() -> int:
    """Run the ShopEase assistant in the terminal. Returns an exit code."""
    try:
        llm.load_prompt_template()
        client = llm.create_client()
    except llm.ShopEaseError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print("=" * 60)
    print(" Welcome to ShopEase Customer Support")
    print("=" * 60)
    print(f" System prompt: {llm.PROMPT_PATH.relative_to(llm.REPO_ROOT)}")
    print(f" Model:         {llm.get_model()}")
    print(' Type your question, or "exit" (or "quit") to leave.')
    print()

    interactive = sys.stdin.isatty()

    while True:
        try:
            question = input("Ask ShopEase: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye! Thank you for contacting ShopEase.")
            return 0

        if not interactive:
            print(question)

        if not question:
            print('ShopEase: Please enter a question, or type "exit" to quit.\n')
            continue

        if question.lower() in EXIT_COMMANDS:
            print("Goodbye! Thank you for contacting ShopEase.")
            return 0

        try:
            answer = llm.ask_shopease(question, client=client)
        except llm.ShopEaseError as error:
            print(f"Error: {error}\n", file=sys.stderr)
            continue

        print(f"ShopEase: {answer}\n")


if __name__ == "__main__":
    sys.exit(main())
