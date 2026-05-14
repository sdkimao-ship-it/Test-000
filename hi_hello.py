"""Display a greeting based on user input."""


def respond(message: str) -> str:
    """Return 'hello' when the input is 'hi'."""
    if message.strip().lower() == "hi":
        return "hello"
    return ""


if __name__ == "__main__":
    user_input = input("Enter text: ")
    print(respond(user_input))
