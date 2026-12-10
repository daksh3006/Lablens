import json
import re
from pathlib import Path

from app.models.schemas import CuratedTestInfo

_KB_PATH = Path(__file__).resolve().parent.parent / "data" / "knowledge_base.json"


def normalize_test_key(text: str) -> str:
    """Normalize lab test names while preserving % vs # distinctions."""
    s = text.lower().replace("%", " pct ").replace("#", " abs ")
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def load_knowledge_base() -> tuple[list[dict], dict[str, CuratedTestInfo]]:
    """Load the curated lab test knowledge base and build a normalized alias index."""
    raw_items: list[dict] = json.loads(_KB_PATH.read_text(encoding="utf-8"))
    alias_index: dict[str, CuratedTestInfo] = {}

    for item in raw_items:
        info = CuratedTestInfo(
            test_id=item["test_id"],
            display_name=item["display_name"],
            panel=item["panel"],
            what_it_measures=item["what_it_measures"],
            why_ordered=item["why_ordered"],
            review_status=item.get("review_status", "pending_clinician_review"),
            reviewed_by=item.get("reviewed_by"),
            reviewed_at=item.get("reviewed_at"),
        )
        alias_index[normalize_test_key(item["display_name"])] = info
        alias_index[normalize_test_key(item["test_id"].replace("_", " "))] = info
        for alias in item.get("aliases", []):
            alias_index[normalize_test_key(alias)] = info

    return raw_items, alias_index
