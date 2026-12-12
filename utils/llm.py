import json
import re
from typing import Any

from utils.config import OPENAI_API_KEY, OPENAI_MODEL, demo_mode_enabled


def invoke_json(prompt: str, system: str = "Return only valid JSON.") -> dict | list | None:
    if demo_mode_enabled():
        return None
    try:
        from langchain_openai import ChatOpenAI
        model = ChatOpenAI(
            api_key=OPENAI_API_KEY,
            model=OPENAI_MODEL,
            temperature=0.2,
        )
        response = model.invoke([
            ("system", system),
            ("human", prompt),
        ])
        content = response.content
        if isinstance(content, list):
            content = "".join(
                part.get("text", "") if isinstance(part, dict) else str(part)
                for part in content
            )
        match = re.search(r"\{.*\}|\[.*\]", content, flags=re.DOTALL)
        if not match:
            return None
        return json.loads(match.group(0))
    except Exception:
        return None


def invoke_text(prompt: str, system: str = "Answer only from the supplied context.") -> str | None:
    if demo_mode_enabled():
        return None
    try:
        from langchain_openai import ChatOpenAI
        model = ChatOpenAI(
            api_key=OPENAI_API_KEY,
            model=OPENAI_MODEL,
            temperature=0.2,
        )
        response = model.invoke([
            ("system", system),
            ("human", prompt),
        ])
        content = response.content
        if isinstance(content, list):
            return "".join(
                part.get("text", "") if isinstance(part, dict) else str(part)
                for part in content
            )
        return str(content)
    except Exception:
        return None
