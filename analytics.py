from __future__ import annotations

from database import get_snapshots


def get_analytics(post_id: int) -> dict[str, object] | None:
    rows = get_snapshots(post_id)
    if not rows:
        return None

    first_views = int(rows[0]["views"])
    latest_views = int(rows[-1]["views"])
    previous_views = int(rows[-2]["views"]) if len(rows) > 1 else first_views

    return {
        "current_views": latest_views,
        "total_growth": latest_views - first_views,
        "recent_growth": latest_views - previous_views,
        "snapshot_count": len(rows),
        "history": [
            {"views": int(row["views"]), "recorded_at": row["recorded_at"]}
            for row in rows
        ],
    }
