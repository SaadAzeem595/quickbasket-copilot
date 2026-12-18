"""Fake chat model for offline unit tests (S6)."""

from copy import deepcopy
from typing import Any, Callable, Sequence
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_core.runnables import Runnable, RunnableLambda
from pydantic import BaseModel, Field


class FakeChatModel(BaseChatModel):
    """A deterministic fake chat model for testing create_agent without network calls.

    Scripted responses can be:
    - str: converted to AIMessage(content=...)
    - AIMessage: returned as-is (can include tool_calls)
    - dict with {"tool_call": {"name": ..., "args": ..., "id": ...}}: converted to AIMessage with tool_calls
    - BaseModel: for structured output tests
    """

    responses: list[Any] = Field(default_factory=list)
    received_messages: list[list[BaseMessage]] = Field(default_factory=list)
    call_count: int = 0

    @property
    def _llm_type(self) -> str:
        return "fake-chat-model"

    def _generate(
        self,
        messages: list[BaseMessage],
        stop: list[str] | None = None,
        run_manager: Any = None,
        **kwargs: Any,
    ) -> ChatResult:
        # Keep earlier calls intact even if a later step edits a message.
        self.received_messages.append(deepcopy(messages))
        self.call_count += 1

        if not self.responses:
            reply = AIMessage(content="(no more scripted responses)")
        else:
            item = self.responses.pop(0)
            if isinstance(item, AIMessage):
                reply = item
            elif isinstance(item, str):
                reply = AIMessage(content=item)
            elif isinstance(item, dict) and "tool_call" in item:
                tc = item["tool_call"]
                reply = AIMessage(
                    content="",
                    tool_calls=[
                        {
                            "name": tc["name"],
                            "args": tc.get("args", {}),
                            "id": tc.get("id", f"call_{self.call_count}"),
                            "type": "tool_call",
                        }
                    ],
                )
            else:
                reply = AIMessage(content=str(item))

        return ChatResult(generations=[ChatGeneration(message=reply)])

    def bind_tools(
        self,
        tools: Sequence[dict[str, Any] | type | Callable[..., Any] | Any],
        *,
        tool_choice: str | None = None,
        **kwargs: Any,
    ) -> Runnable[Any, BaseMessage]:
        """Return self so create_agent can bind tools and invoke this fake model."""
        return self

    def with_structured_output(
        self,
        schema: dict[str, Any] | type[BaseModel],
        **kwargs: Any,
    ) -> Runnable[Any, Any]:
        """Return a runnable that records input and pops the next scripted structured object."""

        def _invoke(input_val: Any) -> Any:
            if isinstance(input_val, list):
                self.received_messages.append(list(input_val))
            else:
                self.received_messages.append([input_val])
            self.call_count += 1
            if not self.responses:
                raise RuntimeError("FakeChatModel has no scripted structured output left.")
            return self.responses.pop(0)

        return RunnableLambda(_invoke)
