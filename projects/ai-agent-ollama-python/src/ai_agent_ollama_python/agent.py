import inspect
from typing import Any, Callable, TypedDict

import ollama
from ollama import Message

from ai_agent_ollama_python.tools.datetime import get_current_timestamp
from ai_agent_ollama_python.tools.web_scraper import scrape_url


class RunResult(TypedDict):
    reply: str
    duration: int
    tokens_used: int


SYSTEM_MESSAGE = Message(
    role="system",
    content=(
        "You are an intelligent assistant skilled at summarization and tool calling. "
        "Follow tool schemas strictly, call tools instead of guessing facts, and keep summaries factual, grounded, and free of speculation."
    ),
)

messages = [SYSTEM_MESSAGE]
TOOLS = [scrape_url, get_current_timestamp]
TOOL_MAP = {"scrape_url": scrape_url, "get_current_timestamp": get_current_timestamp}


def _normalize_tool_args(fn: Callable[..., Any], raw_args: Any) -> dict[str, Any]:
    if not isinstance(raw_args, dict):
        return {}

    # Unwrap nested envelopes emitted by small models like llama3.2:1b
    payload = raw_args
    for key in ("parameters", "arguments"):
        nested = payload.get(key)
        if isinstance(nested, dict):
            payload = nested
            break

    sig = inspect.signature(fn)
    params = sig.parameters
    has_var_kw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())
    if has_var_kw:
        return payload

    return {k: v for k, v in payload.items() if k in params}


def clear_conversation():
    messages.clear()
    messages.append(SYSTEM_MESSAGE)


def run(
    prompt: str, model: str = "qwen3.5:0.8b", max_tool_rounds: int = 10
) -> RunResult:
    user_msg = Message(role="user", content=prompt)
    print(user_msg)
    messages.append(user_msg)

    total_duration = 0
    total_tokens = 0

    for _ in range(max_tool_rounds):
        response = ollama.chat(
            model=model,
            messages=messages,
            tools=TOOLS,
            options={"temperature": 0.2, "num_gpu": 999, "num_ctx": 8192},
        )
        total_duration += response.total_duration or 0
        total_tokens += (response.prompt_eval_count or 0) + (response.eval_count or 0)

        llm_msg = response.message
        print(llm_msg)
        messages.append(llm_msg)

        if not llm_msg.tool_calls:
            return {
                "reply": llm_msg.content or "Empty response from agent.",
                "duration": total_duration,
                "tokens_used": total_tokens,
            }

        for call in llm_msg.tool_calls:
            fn_name = call.function.name
            fn = TOOL_MAP.get(fn_name)
            if fn is None:
                tool_output = f"Error: unknown tool '{fn_name}'"
            else:
                try:
                    args = _normalize_tool_args(fn, call.function.arguments)
                    tool_output = fn(**args)
                except Exception as exc:
                    tool_output = f"Error running {fn_name}: {exc}"

            tool_msg = Message(
                role="tool",
                tool_name=fn_name,
                content=str(tool_output),
            )
            print(tool_msg)
            messages.append(tool_msg)

    return {
        "reply": "Stopped after reaching maximum tool call rounds.",
        "duration": total_duration,
        "tokens_used": total_tokens,
    }
