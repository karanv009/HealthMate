"""SQLite-backed long-term preference memory for HealthMate.

This starter intentionally stores non-clinical preferences and goals only.
Do not store diagnoses, symptoms, medications, allergies, lab results, or
other sensitive clinical history in this simple demo memory store.
"""

from __future__ import annotations

import re
import sqlite3
from pathlib import Path
from typing import Literal

from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import BaseModel, Field


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "healthmate_memory.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)


class MemoryFact(BaseModel):
    key: str = Field(description="Short stable key, e.g. diet_preference")
    value: str = Field(description="The preference or goal explicitly stated")
    category: Literal[
        "diet_preference",
        "food_preference",
        "fitness_goal",
        "activity_preference",
        "response_preference",
        "lifestyle_preference",
    ]


class MemoryExtraction(BaseModel):
    facts: list[MemoryFact] = Field(default_factory=list)


def _connect() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    return connection


def init_memory_db() -> None:
    with _connect() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS memories (
                user_id TEXT NOT NULL,
                memory_key TEXT NOT NULL,
                memory_value TEXT NOT NULL,
                category TEXT NOT NULL,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (user_id, memory_key)
            )
            """
        )


def save_memory(
    user_id: str,
    key: str,
    value: str,
    category: str,
) -> None:
    if not user_id.strip() or not key.strip() or not value.strip():
        return

    with _connect() as connection:
        connection.execute(
            """
            INSERT INTO memories (user_id, memory_key, memory_value, category)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id, memory_key) DO UPDATE SET
                memory_value = excluded.memory_value,
                category = excluded.category,
                updated_at = CURRENT_TIMESTAMP
            """,
            (user_id, key, value, category),
        )


def get_memories(user_id: str) -> list[dict[str, str]]:
    with _connect() as connection:
        rows = connection.execute(
            """
            SELECT memory_key, memory_value, category, updated_at
            FROM memories
            WHERE user_id = ?
            ORDER BY updated_at DESC
            """,
            (user_id,),
        ).fetchall()

    return [dict(row) for row in rows]


def delete_user_memories(user_id: str) -> int:
    with _connect() as connection:
        cursor = connection.execute(
            "DELETE FROM memories WHERE user_id = ?",
            (user_id,),
        )
        return int(cursor.rowcount)


def format_memories_for_prompt(memories: list[dict[str, str]]) -> str:
    if not memories:
        return ""

    lines = [
        "The following user preferences were explicitly shared and saved "
        "with consent. Use them only when relevant; do not treat them as "
        "medical facts or infer anything beyond what is written:"
    ]
    for memory in memories:
        lines.append(f"- {memory['memory_key']}: {memory['memory_value']}")
    return "\n".join(lines)


def _safe_fact(fact: MemoryFact) -> tuple[str, str, str] | None:
    key = re.sub(r"[^a-z0-9_]+", "_", fact.key.lower()).strip("_")[:60]
    value = " ".join(fact.value.split())[:240]
    if not key or not value:
        return None

    # The demo intentionally excludes clinical/sensitive details.
    restricted_terms = (
        "diagnos", "disease", "disorder", "symptom", "medication", "medicine",
        "drug", "allerg", "intoleran", "blood_test", "lab_result", "pregnan",
        "medical_history", "condition", "prescription", "treatment",
        "diabet", "cancer", "hypertension", "asthma", "cholesterol",
        "epilep", "hiv", "heart_disease", "kidney_disease", "depress",
    )
    combined = f"{key} {value}".lower()
    if any(term in combined for term in restricted_terms):
        return None

    return key, value, fact.category


def extract_and_save_memories(user_id: str, user_message: str, llm) -> list[dict[str, str]]:
    """Extract explicitly stated non-clinical preferences and persist them.

    Call this function only after the user has opted in to long-term memory.
    """
    message = user_message.strip()
    if not message:
        return []

    extractor = llm.with_structured_output(MemoryExtraction)
    result = extractor.invoke(
        [
            SystemMessage(
                content=(
                    "Extract only stable, non-clinical preferences or goals "
                    "that the user explicitly states in the message. Allowed "
                    "examples: vegetarian diet preference, food preferences, "
                    "preferred exercise activities, fitness goals, preferred "
                    "answer style, or lifestyle preferences. Do not infer. "
                    "Do not save questions or temporary events. Never save "
                    "diagnoses, conditions, symptoms, medicines, allergies, "
                    "lab results, pregnancy information, or clinical history. "
                    "Return an empty facts list when there is nothing suitable."
                )
            ),
            HumanMessage(content=message),
        ]
    )

    if isinstance(result, dict):
        result = MemoryExtraction.model_validate(result)

    saved: list[dict[str, str]] = []
    for fact in result.facts:
        safe = _safe_fact(fact)
        if safe is None:
            continue
        key, value, category = safe
        save_memory(user_id, key, value, category)
        saved.append({"key": key, "value": value, "category": category})

    return saved


init_memory_db()
