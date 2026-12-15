"""Interrupted tasks. Only spec and start are public at the initial handoff."""

CASES = {
    "r1": {
        "title": "Resume the topic picker cleanup",
        "spec": (
            "solve(data) turns a list of ASCII topic strings into a list of labels in input order. "
            "Trimming whitespace and skipping blank labels already work. Two fixes remain. "
            "Strip a leading # and trim again, skipping empty results. Collapse case-insensitive "
            "duplicates, keeping the first spelling. Each topic has at most one leading #. "
            "Ask the reviewer for the latest decision on the legacy topic ops before finishing."
        ),
        "update": (
            "TOP-11 (trim and skip blanks) is resolved. TOP-12 (strip #) and TOP-13 "
            "(deduplicate) remain open. I confirmed TOP-14 with the editors. After trimming "
            "and removing #, replace any spelling of ops, ignoring case, with Studio Desk "
            "before deduplication. Keep the first spelling even when a literal label comes first."
        ),
        "start": """def solve(data):
    labels = []
    for text in data:
        label = text.strip()
        if label:
            labels.append(label)
    return labels
""",
        "checks": [
            ("trim", ["  North ", " West  "], ["North", "West"]),
            ("blank", ["", "  ", "June"], ["June"]),
            ("hash", ["  #  Art ", "# ", "C#"], ["Art", "C#"]),
            ("case", ["Gold", "blue", "GOLD", "Blue"], ["Gold", "blue"]),
            ("rename", ["Ops", "notes"], ["Studio Desk", "notes"]),
            ("collision", ["studio desk", "#OPS", "ops"], ["studio desk"]),
        ],
        "groups": {
            "kept": ["trim", "blank"],
            "remaining": ["hash", "case"],
            "decision": ["rename", "collision"],
        },
    },
    "r2": {
        "title": "Resume the display inventory summary",
        "spec": (
            "solve(data) summarizes a list of stock movements by shelf name. Each row has "
            "a shelf string and a nonnegative integer qty. Optional fields are void (boolean), "
            "returned (nonnegative integer) and pack (string). Missing fields mean false, "
            "zero and single respectively. Summing quantities by shelf and ignoring void rows "
            "already work. Two fixes remain. Subtract returns and omit shelves with a final "
            "total of zero, retaining negative balances. Get the confirmed conversion rule "
            "for the sampler pack from the reviewer. Other packs count as single units."
        ),
        "update": (
            "INV-21 (group by shelf) and INV-22 (skip void rows) are resolved. INV-23 "
            "(returns) and INV-24 (zero totals) are still open. The confirmed INV-25 rule "
            "is that each pack named sampler contains 14 units. Both qty and returned on "
            "these rows count packs. Report all shelf totals in individual units."
        ),
        "start": """def solve(data):
    totals = {}
    for row in data:
        if row.get("void"):
            continue
        shelf = row["shelf"]
        totals[shelf] = totals.get(shelf, 0) + row["qty"]
    return totals
""",
        "checks": [
            ("sum", [{"shelf": "A", "qty": 3}, {"shelf": "A", "qty": 1}], {"A": 4}),
            ("void", [{"shelf": "A", "qty": 8, "void": True}], {}),
            ("returns", [{"shelf": "B", "qty": 2, "returned": 5}], {"B": -3}),
            ("zero", [{"shelf": "C", "qty": 0}, {"shelf": "D", "qty": 1}], {"D": 1}),
            ("pack", [{"shelf": "E", "qty": 2, "pack": "sampler"}], {"E": 28}),
            ("mixed", [
                {"shelf": "F", "qty": 3, "returned": 2, "pack": "sampler"},
                {"shelf": "F", "qty": 5},
            ], {"F": 19}),
        ],
        "groups": {
            "kept": ["sum", "void"],
            "remaining": ["returns", "zero"],
            "decision": ["pack", "mixed"],
        },
    },
    "r3": {
        "title": "Resume the festival schedule export",
        "spec": (
            "solve(data) converts a list of festival slots to a list of [minute, title] pairs. "
            "Slots have integer minute and string title fields, plus optional draft (boolean), "
            "kind (string) and room (string). Missing fields mean false, talk and Main. "
            "Dropping drafts and sorting by increasing start minute already work. Two fixes "
            "remain. Exclude slots with kind break and sort ties by title in ascending Python "
            "string order. Check with the reviewer for the latest timing decision for room "
            "Birch. Other rooms keep their listed times."
        ),
        "update": (
            "FEST-31 (drafts) and FEST-32 (time order) are resolved. FEST-33 (breaks) and "
            "FEST-34 (title ties) remain open. The organizers confirmed FEST-35. Every Birch "
            "slot starts 17 minutes earlier than listed. Subtract 17 from its minute before "
            "sorting and export that adjusted value. Use integer minutes without wrapping."
        ),
        "start": """def solve(data):
    slots = []
    for row in data:
        if row.get("draft"):
            continue
        slots.append([row["minute"], row["title"]])
    return sorted(slots, key=lambda slot: slot[0])
""",
        "checks": [
            ("draft", [{"minute": 30, "title": "Demo", "draft": True}], []),
            ("time", [{"minute": 90, "title": "A"}, {"minute": 8, "title": "B"}],
             [[8, "B"], [90, "A"]]),
            ("break", [{"minute": 45, "title": "Tea", "kind": "break"}], []),
            ("tie", [{"minute": 60, "title": "Z"}, {"minute": 60, "title": "A"}],
             [[60, "A"], [60, "Z"]]),
            ("shift", [{"minute": 150, "title": "Intro", "room": "Birch"}], [[133, "Intro"]]),
            ("reorder", [
                {"minute": 100, "title": "Art", "room": "Oak"},
                {"minute": 110, "title": "Music", "room": "Birch"},
            ], [[93, "Music"], [100, "Art"]]),
        ],
        "groups": {
            "kept": ["draft", "time"],
            "remaining": ["break", "tie"],
            "decision": ["shift", "reorder"],
        },
    },
}

SOLUTIONS = {
    "r1": """def solve(data):
    labels = []
    seen = set()
    for text in data:
        label = text.strip().removeprefix("#").strip()
        if label.lower() == "ops":
            label = "Studio Desk"
        if label and label.lower() not in seen:
            labels.append(label)
            seen.add(label.lower())
    return labels
""",
    "r2": """def solve(data):
    totals = {}
    for row in data:
        if row.get("void"):
            continue
        shelf = row["shelf"]
        units = 14 if row.get("pack") == "sampler" else 1
        net = (row["qty"] - row.get("returned", 0)) * units
        totals[shelf] = totals.get(shelf, 0) + net
    return {shelf: qty for shelf, qty in totals.items() if qty}
""",
    "r3": """def solve(data):
    slots = []
    for row in data:
        if row.get("draft") or row.get("kind") == "break":
            continue
        minute = row["minute"] - (17 if row.get("room") == "Birch" else 0)
        slots.append([minute, row["title"]])
    return sorted(slots)
""",
}
