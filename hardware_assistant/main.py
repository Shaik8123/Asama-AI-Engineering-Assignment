
from assistant import HardwareAssistant


def main():
    assistant = HardwareAssistant()

    print("=" * 50)
    print("       HARDWARE Q&A ASSISTANT")
    print("=" * 50)
    print("Ask questions about your laptop hardware.")
    print("Supported topics: CPU, RAM, Storage, GPU")
    print("Type 'help' for guidance or 'exit' to quit.")
    print("-" * 50)

    while True:
        try:
            question = input("\nYou: ").strip()

            if question.lower() in ["exit", "quit"]:
                print("\nAssistant: Goodbye! Have a great day.")
                break

            if not question:
                print("Assistant: Please enter a question.")
                continue

            if question.lower() == "help":
                print(
                    "\nTry these questions:\n"
                    "1. How much RAM do I have?\n"
                    "2. Tell me about my CPU.\n"
                    "3. Is my SSD NVMe?\n"
                    "4. What GPU do I have?\n"
                    "5. What about its details?"
                )
                continue

            answer = assistant.answer_question(question)
            print(f"\nAssistant: {answer}")

        except KeyboardInterrupt:
            print("\n\nAssistant: Chat session ended.")
            break


if __name__ == "__main__":
    main()
