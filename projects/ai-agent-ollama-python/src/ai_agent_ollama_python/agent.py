from collections.abc import Iterator
import ollama
from ollama import Message

SYSTEM_MESSAGE = Message(
    role="system",
    content=(
        "You are an intelligent assistant skilled at summarization and tool calling. "
        "Follow tool schemas strictly, call tools instead of guessing facts, and keep summaries factual, grounded, and free of speculation."
    ),
)

messages: list[Message] = [SYSTEM_MESSAGE]
OLLAMA_OPTIONS = {"temperature": 0.2, "num_gpu": 999, "num_ctx": 4096}


def clear_conversation() -> None:
    messages.clear()
    messages.append(SYSTEM_MESSAGE)


def stream(prompt: str, model: str = "llama3.2:1b") -> Iterator[str]:
    messages.append(Message(role="user", content=prompt))
    chunks: list[str] = []

    try:
        for part in ollama.chat(
            model=model,
            messages=messages,
            stream=True,
            options=OLLAMA_OPTIONS,
        ):
            token = part.message.content or ""
            if token:
                chunks.append(token)
                yield token
    except Exception:
        # Roll back the unanswered user message if streaming fails early
        if messages and messages[-1].role == "user" and messages[-1].content == prompt:
            messages.pop()
        raise

    messages.append(Message(role="assistant", content="".join(chunks)))


def run(prompt: str, model: str = "llama3.2:1b") -> str:
    messages.append(Message(role="user", content=prompt))
    response = ollama.chat(
        model=model,
        messages=messages,
        options=OLLAMA_OPTIONS,
    )
    messages.append(response.message)
    return response.message.content
