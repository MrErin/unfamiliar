"""Provider-agnostic structured output from LLM responses.

Models that support tool/function calling use `with_structured_output`.
All others get prompt-based JSON instructions with Pydantic parsing.
This keeps generators decoupled from provider-specific APIs.
"""

from __future__ import annotations

import json
import logging
import re
from typing import TYPE_CHECKING, TypeVar

from pydantic import BaseModel, ValidationError

if TYPE_CHECKING:
    from langchain_core.language_models.chat_models import BaseChatModel
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_core.runnables import Runnable

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)

# Models whose with_structured_output does NOT work reliably.
# Most providers support tool calling; we denylist the exceptions.
_NO_TOOL_CALLING_MODELS: set[str] = {
    "ChatZhipuAI",
}


def create_structured_chain(
    model: BaseChatModel,
    prompt: ChatPromptTemplate,
    schema: type[T],
) -> Runnable:
    """Build a chain that returns validated structured output.

    For models with reliable function calling, uses with_structured_output.
    Otherwise, appends JSON format instructions to the prompt and parses
    the text response with Pydantic.

    Args:
        model: Any BaseChatModel instance.
        prompt: The ChatPromptTemplate (system + human messages).
        schema: Pydantic model class for the expected response shape.

    Returns:
        A Runnable whose .invoke() returns a validated schema instance.
    """
    if _supports_tool_calling(model):
        structured_model = model.with_structured_output(schema)
        return prompt | structured_model

    # JSON fallback: augment prompt and parse text response
    from langchain_core.runnables import RunnableLambda

    augmented_prompt = _augment_prompt_with_json_instructions(prompt, schema)
    parser = _JsonOutputParser(schema)
    return augmented_prompt | model | RunnableLambda(parser.invoke)


def _supports_tool_calling(model: BaseChatModel) -> bool:
    """Check whether a model implementation reliably handles function calling."""
    model_class = type(model).__name__
    return model_class not in _NO_TOOL_CALLING_MODELS


def _augment_prompt_with_json_instructions(
    prompt: ChatPromptTemplate,
    schema: type[BaseModel],
) -> ChatPromptTemplate:
    """Return a new prompt with JSON schema instructions appended to the human message."""
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_core.prompts.chat import HumanMessagePromptTemplate

    example = _build_example_structure(schema)
    example_text = json.dumps(example, indent=2)
    # Escape braces so LangChain doesn't treat JSON as template variables
    example_escaped = example_text.replace("{", "{{").replace("}", "}}")

    json_instructions = (
        "\n\n---\n"
        "## CRITICAL: Response Format\n\n"
        "Respond with ONLY valid JSON. No markdown fences, no commentary — pure JSON.\n"
        "Fill in every field with real content based on your analysis.\n"
        "Do NOT echo the schema back. Produce actual values.\n\n"
        f"Example structure (replace ALL placeholder values with your analysis):\n"
        f"{example_escaped}"
    )

    # Rebuild with augmented human message
    rebuilt: list[tuple[str, str]] = []
    for msg in prompt.messages:
        template_text = msg.prompt.template
        if isinstance(msg, HumanMessagePromptTemplate):
            rebuilt.append(("human", template_text + json_instructions))
        else:
            rebuilt.append(("system", template_text))

    return ChatPromptTemplate.from_messages(rebuilt)


def _build_example_structure(schema: type[BaseModel]) -> dict:
    """Build a concrete example JSON from a Pydantic model.

    Produces placeholder values that show the LLM what shape to fill in,
    rather than dumping the raw JSON Schema (which models tend to echo back).
    """
    json_schema = schema.model_json_schema()
    defs = json_schema.get("$defs", {})
    return _example_from_schema(json_schema, defs)


def _example_from_schema(
    schema: dict,
    defs: dict,
) -> dict | list | str | int | float | bool | None:
    """Recursively build an example value from a JSON Schema node."""
    # Resolve $ref
    if "$ref" in schema:
        ref_name = schema["$ref"].split("/")[-1]
        if ref_name in defs:
            return _example_from_schema(defs[ref_name], defs)
        return "..."

    schema_type = schema.get("type")

    if schema_type == "object":
        result = {}
        for prop_name, prop_schema in schema.get("properties", {}).items():
            desc = prop_schema.get("description", "")
            hint = desc[:60] + "..." if len(desc) > 60 else desc
            result[prop_name] = _example_from_property(prop_name, prop_schema, defs, hint)
        return result

    if schema_type == "array":
        items = schema.get("items", {})
        return [_example_from_schema(items, defs)]

    if schema_type == "string":
        return "<your value here>"
    if schema_type == "integer":
        return 0
    if schema_type == "number":
        return 0.0
    if schema_type == "boolean":
        return False

    # anyOf / oneOf (e.g. Optional fields)
    for key in ("anyOf", "oneOf"):
        variants = schema.get(key, [])
        non_null = [v for v in variants if v.get("type") != "null"]
        if non_null:
            return _example_from_schema(non_null[0], defs)

    return "..."


def _example_from_property(
    name: str,
    prop_schema: dict,
    defs: dict,
    hint: str,
) -> dict | list | str | int | float | bool | None:
    """Build an example for a single property, using the hint for strings."""
    # Resolve $ref
    if "$ref" in prop_schema:
        return _example_from_schema(prop_schema, defs)

    prop_type = prop_schema.get("type")

    if prop_type == "array":
        items = prop_schema.get("items", {})
        return [_example_from_schema(items, defs)]

    if prop_type == "object":
        return _example_from_schema(prop_schema, defs)

    if prop_type == "string":
        return f"<{hint}>" if hint else "<your value here>"

    if prop_type == "integer":
        return 0
    if prop_type == "number":
        return 0.0
    if prop_type == "boolean":
        return False

    # anyOf / oneOf
    for key in ("anyOf", "oneOf"):
        variants = prop_schema.get(key, [])
        non_null = [v for v in variants if v.get("type") != "null"]
        if non_null:
            return _example_from_schema(non_null[0], defs)

    return "..."


class _JsonOutputParser:
    """Parse LLM text response as JSON and validate against a Pydantic schema."""

    def __init__(self, schema: type[T]) -> None:
        self._schema = schema

    def invoke(self, message: object) -> BaseModel:
        """Extract JSON from LLM response and validate against schema."""
        # LangChain messages have a .content attribute
        text = message.content if hasattr(message, "content") else str(message)
        json_str = _extract_json(text)
        try:
            return self._schema.model_validate_json(json_str)
        except ValidationError as exc:
            raise ValueError(
                f"LLM response did not match expected schema "
                f"{self._schema.__name__}: {exc}"
            ) from exc


def _extract_json(text: str) -> str:
    """Extract a JSON object or array from LLM text output.

    Handles common LLM response patterns:
    - Pure JSON
    - JSON wrapped in markdown code fences
    - JSON preceded/followed by commentary
    """
    text = text.strip()

    # Try the raw text first
    if text.startswith("{") or text.startswith("["):
        return text

    # Strip markdown code fences
    fence_match = re.search(
        r"```(?:json)?\s*\n?(.*?)\n?\s*```",
        text,
        re.DOTALL,
    )
    if fence_match:
        return fence_match.group(1).strip()

    # Find the outermost JSON object
    brace_start = text.find("{")
    if brace_start != -1:
        # Walk forward to find the matching closing brace
        depth = 0
        in_string = False
        escape_next = False
        for i in range(brace_start, len(text)):
            char = text[i]
            if escape_next:
                escape_next = False
                continue
            if char == "\\":
                escape_next = True
                continue
            if char == '"':
                in_string = not in_string
                continue
            if in_string:
                continue
            if char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
                if depth == 0:
                    return text[brace_start : i + 1]

    raise ValueError(
        f"Could not extract JSON from LLM response. First 200 chars: {text[:200]}"
    )
