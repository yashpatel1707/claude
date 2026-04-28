import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

TECHZIE_DIR = Path.home() / ".techzie"
HISTORY_FILE = TECHZIE_DIR / "history.json"
PINNED_FILE = TECHZIE_DIR / "pinned.json"
REJECTED_FILE = TECHZIE_DIR / "rejected.json"


def init_storage() -> None:
    TECHZIE_DIR.mkdir(exist_ok=True)
    for path, default in [
        (HISTORY_FILE, []),
        (PINNED_FILE, []),
        (REJECTED_FILE, []),
    ]:
        if not path.exists():
            path.write_text(json.dumps(default, indent=2))


def _load(path: Path) -> list:
    if not path.exists():
        return []
    try:
        return json.loads(path.read_text())
    except json.JSONDecodeError:
        return []


def _save(path: Path, data: list) -> None:
    TECHZIE_DIR.mkdir(exist_ok=True)
    path.write_text(json.dumps(data, indent=2))


def save_session(
    user_inputs: dict,
    ingredients_sampled: dict,
    ideas_generated: list[dict],
    seed: int,
) -> list[dict]:
    """Stamp each idea with a UUID, append the session, return the stamped ideas."""
    session_id = str(uuid.uuid4())
    stamped_ideas = [
        {**idea, "idea_id": str(uuid.uuid4())} for idea in ideas_generated
    ]
    session = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "session_id": session_id,
        "seed": seed,
        "user_inputs": user_inputs,
        "ingredients_sampled": ingredients_sampled,
        "ideas_generated": stamped_ideas,
    }
    history = _load(HISTORY_FILE)
    history.append(session)
    _save(HISTORY_FILE, history)
    return stamped_ideas


def load_history() -> list[dict]:
    return _load(HISTORY_FILE)


def last_n_ideas(n: int = 20) -> list[dict]:
    """Return the most recent n ideas across all sessions, newest first."""
    history = _load(HISTORY_FILE)
    ideas = []
    for session in reversed(history):
        for idea in reversed(session.get("ideas_generated", [])):
            ideas.append(
                {
                    "idea_id": idea.get("idea_id", ""),
                    "title": idea.get("title", ""),
                    "thesis": idea.get("thesis", ""),
                    "timestamp": session.get("timestamp", ""),
                    "session_id": session.get("session_id", ""),
                }
            )
            if len(ideas) >= n:
                return ideas
    return ideas


def search_history(keyword: str) -> list[dict]:
    kw = keyword.lower()
    history = _load(HISTORY_FILE)
    results = []
    for session in reversed(history):
        for idea in session.get("ideas_generated", []):
            haystack = (
                idea.get("title", "")
                + " "
                + idea.get("thesis", "")
                + " "
                + idea.get("cold_open", "")
            ).lower()
            if kw in haystack:
                results.append(
                    {
                        "idea_id": idea.get("idea_id", ""),
                        "title": idea.get("title", ""),
                        "thesis": idea.get("thesis", ""),
                        "timestamp": session.get("timestamp", ""),
                        "session_id": session.get("session_id", ""),
                    }
                )
    return results


def _find_idea(idea_id: str) -> dict | None:
    history = _load(HISTORY_FILE)
    for session in history:
        for idea in session.get("ideas_generated", []):
            if idea.get("idea_id", "").startswith(idea_id):
                return idea
    return None


def pin_idea(idea_id: str) -> dict | None:
    idea = _find_idea(idea_id)
    if not idea:
        return None
    pinned = _load(PINNED_FILE)
    full_id = idea["idea_id"]
    if full_id not in pinned:
        pinned.append(full_id)
        _save(PINNED_FILE, pinned)
    return idea


def reject_idea(idea_id: str) -> dict | None:
    idea = _find_idea(idea_id)
    if not idea:
        return None
    rejected = _load(REJECTED_FILE)
    full_id = idea["idea_id"]
    existing_ids = [r["idea_id"] for r in rejected]
    if full_id not in existing_ids:
        rejected.append(
            {
                "idea_id": full_id,
                "title": idea.get("title", ""),
                "thesis": idea.get("thesis", ""),
                "angle": idea.get("ingredients_used", {}).get("angle", ""),
            }
        )
        _save(REJECTED_FILE, rejected)
    return idea


def load_pinned_ids() -> list[str]:
    return _load(PINNED_FILE)


def load_rejected_summaries() -> list[dict]:
    return _load(REJECTED_FILE)


def is_storage_initialized() -> bool:
    return TECHZIE_DIR.exists() and HISTORY_FILE.exists()
