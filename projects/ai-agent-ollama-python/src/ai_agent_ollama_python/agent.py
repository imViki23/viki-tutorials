import ollama
from ollama import Message

SYSTEM_MESSAGE = Message(
    role="system",
    content=(
        "You are an intelligent assistant skilled at summarization and tool calling. "
        "Follow tool schemas strictly, call tools instead of guessing facts, and keep summaries factual, grounded, and free of speculation."
    ),
)

messages = [SYSTEM_MESSAGE]

def clear_conversation():
    messages.clear()
    messages.append(SYSTEM_MESSAGE)

def run(prompt, model="llama3.2:1b"):
    messages.append(Message(role="user", content=prompt))
    response = ollama.chat(
        model=model,
        messages=messages,
        options={"temperature": 0.2, "num_gpu": 999, "num_ctx": 4096},
    )
    messages.append(response.message)
    return response.message.content
