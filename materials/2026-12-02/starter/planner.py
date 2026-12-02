def build_plan(catalog, max_minutes, max_items=None):
    eligible = [row for row in catalog if not row["is_read"] and row["minutes"] <= max_minutes]
    shown = eligible
    return {
        "ids": [row["id"] for row in shown],
        "shown_count": len(shown),
        "eligible_count": len(eligible),
        "total_minutes": sum(row["minutes"] for row in shown),
    }
