"""Policy: shortest unread first, then ID; cumulative budget and count cap."""


def select_plan(catalog, budget, max_items=3):
    if type(budget) is not int or not 1 <= budget <= 60:
        raise ValueError("预算必须是1到60的整数")
    if type(max_items) is not int or not 1 <= max_items <= 5:
        raise ValueError("篇数上限必须是1到5的整数")
    # Catalog records come from the controlled fixture in this lesson.
    # A real external catalog would require schema validation at its boundary.
    candidates = sorted(
        (row for row in catalog if row["is_read"] is False),
        key=lambda row: (row["minutes"], row["id"]),
    )
    selected = []
    total = 0
    for row in candidates:
        # Exercise: this compares one article with the whole budget.
        # Locate the cumulative-budget defect and add the max_items policy.
        if row["minutes"] <= budget:
            selected.append(dict(row))
            total += row["minutes"]
    return {"items": selected, "total_minutes": total}
