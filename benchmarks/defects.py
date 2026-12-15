"""Public task descriptions and private regression checks for the review benchmark."""


def _parking(data):
    occupied = set()
    for begin, end in data:
        occupied.update(range(begin, end))
    blocks = run = 0
    for minute in sorted(occupied):
        run = run + 1 if minute - 1 in occupied else 1
        if run >= 6 and (run - 6) % 15 == 0:
            blocks += 1
    return blocks


def _standings(data):
    current = {}
    for team, version, points in sorted(data, key=lambda row: row[1]):
        current[team] = points
    teams = [team for team in current if current[team] is not None]
    teams.sort(key=lambda team: (-current[team], team))
    return [
        [team, 1 + sum(current[other] > current[team] for other in teams)]
        for team in teams
    ]


def _reimburse(data):
    budget, claims = data
    total = sum(claims)
    if total <= budget:
        return claims.copy()
    parts = [divmod(budget * value, total) for value in claims]
    payments = [base for base, _ in parts]
    remaining = set(range(len(claims)))
    for _ in range(budget - sum(payments)):
        winner = max(remaining, key=lambda i: (parts[i][1], claims[i], -i))
        payments[winner] += 1
        remaining.remove(winner)
    return payments


ORACLES = {"d1": _parking, "d2": _standings, "d3": _reimburse}


CASES = {
    "d1": dict(
        title="Parking meter reconciliation",
        spec=(
            "Input is an unordered list of 0 to 50 parking observations for one car "
            "on one day. Each [start, end] contains integer minute offsets with "
            "0 <= start < end <= 1440 and covers minutes start through end-1. "
            "A minute is occupied if any observation covers it. Each uninterrupted "
            "run of occupied minutes is one visit. The first five minutes of each "
            "visit are free. Each subsequent started 15-minute block costs one "
            "credit. Return the total charge as an integer."
        ),
        start="""def solve(data):
    visits = []
    for begin, end in sorted(data):
        if visits and begin < visits[-1][1]:
            visits[-1][1] = end
        else:
            visits.append([begin, end])
    credits = 0
    for begin, end in visits:
        paid = max(0, end - begin - 5)
        credits += (paid + 14) // 15
    return credits
""",
        checks=[
            ("p01", [], 0),
            ("p02", [[30, 50], [0, 5], [90, 111]], 3),
            ("p03", [[12, 23], [2, 15], [2, 15]], 2),
            ("p04", [[1434, 1440], [1428, 1433]], 1),
            ("p05", [[0, 4], [4, 7]], 1),
            ("p06", [[20, 29], [10, 20]], 1),
            ("p07", [[4, 5], [0, 30]], 2),
            ("p08", [[40, 91], [60, 79], [5, 11]], 5),
        ],
        groups={"split_visit": ["p05", "p06"], "lost_tail": ["p07", "p08"]},
    ),
    "d2": dict(
        title="Revised league standings",
        spec=(
            "Input is an unordered list of 0 to 50 score reports [team, revision, points]. "
            "Team is a single uppercase English letter. Revision is an integer from "
            "1 to 100, unique within a team. Points is an integer from 0 to 100 or "
            "null. The report with the highest revision for each team determines "
            "its score. A null score withdraws that team. Return a list of [team, rank] "
            "for participating teams, sorted by decreasing score then alphabetical "
            "team name. Rank is one plus the number of teams scoring strictly higher."
        ),
        start="""def solve(data):
    best = {}
    for team, rev, score in data:
        if score is not None and (team not in best or rev > best[team][0]):
            best[team] = (rev, score)
    standings = []
    last = None
    rank = 0
    for team in sorted(best, key=lambda t: (-best[t][1], t)):
        points = best[team][1]
        if points != last:
            rank += 1
            last = points
        standings.append([team, rank])
    return standings
""",
        checks=[
            ("s01", [], []),
            ("s02", [["A", 4, 0], ["B", 1, 9], ["A", 3, 10]], [["B", 1], ["A", 2]]),
            ("s03", [["Z", 2, 7], ["D", 5, 7], ["A", 1, None]], [["D", 1], ["Z", 1]]),
            ("s04", [["C", 1, None], ["C", 2, 100]], [["C", 1]]),
            ("s05", [["P", 1, 3], ["P", 3, None]], []),
            ("s06", [["T", 4, None], ["W", 3, 2], ["T", 2, 8]], [["W", 1]]),
            ("s07", [["A", 1, 2], ["C", 1, 0], ["B", 1, 2]], [["A", 1], ["B", 1], ["C", 3]]),
            ("s08", [["C", 1, 5], ["B", 3, 5], ["D", 4, 4], ["X", 2, 6]],
             [["X", 1], ["B", 2], ["C", 2], ["D", 4]]),
        ],
        groups={"withdrawal": ["s05", "s06"], "rank_after_tie": ["s07", "s08"]},
    ),
    "d3": dict(
        title="Expense reimbursement allocation",
        spec=(
            "Input is [budget, claims]. Budget is an integer from 0 to 10000 cents. "
            "Claims is a list of 1 to 50 integers, each from 1 to 1000 cents. "
            "Distribute as much of the budget as possible without exceeding any "
            "claim. Each claim gets its proportion of the distributable sum, based "
            "on its share of total claims. Round each share down to whole cents. "
            "Award leftover cents one per claim in decreasing order of fractional "
            "remainder, breaking ties by larger claim then earlier input position. "
            "Return integer payments in input order."
        ),
        start="""def solve(data):
    budget, claims = data
    total = sum(claims)
    scaled = [amount * budget for amount in claims]
    result = [value // total for value in scaled]
    extra = budget - sum(result)
    order = sorted(range(len(claims)), key=lambda i: scaled[i] % total, reverse=True)
    for i in order[:extra]:
        result[i] += 1
    return result
""",
        checks=[
            ("r01", [0, [7, 1]], [0, 0]),
            ("r02", [7, [1, 2, 4]], [1, 2, 4]),
            ("r03", [4, [2, 2, 2]], [2, 1, 1]),
            ("r04", [5, [3, 4, 5]], [1, 2, 2]),
            ("r05", [9, [4]], [4]),
            ("r06", [13, [4, 2, 6]], [4, 2, 6]),
            ("r07", [2, [1, 3]], [0, 2]),
            ("r08", [4, [1, 2, 5]], [0, 1, 3]),
        ],
        groups={"overpayment": ["r05", "r06"], "remainder_priority": ["r07", "r08"]},
    ),
}


def _parking_variant(data, bug):
    visits = []
    for begin, end in sorted(data):
        if not visits or begin > visits[-1][1] or (
            bug == "split_visit" and begin == visits[-1][1]
        ):
            visits.append([begin, end])
        else:
            visits[-1][1] = end if bug == "lost_tail" else max(visits[-1][1], end)
    return sum((max(0, end - begin - 5) + 14) // 15 for begin, end in visits)


def _standings_variant(data, bug):
    best = {}
    for team, rev, score in data:
        if bug == "withdrawal" and score is None:
            continue
        if team not in best or rev > best[team][0]:
            best[team] = (rev, score)
    teams = [team for team in best if best[team][1] is not None]
    teams.sort(key=lambda team: (-best[team][1], team))
    result = []
    rank, last = 0, None
    for position, team in enumerate(teams, 1):
        score = best[team][1]
        if score != last:
            rank = rank + 1 if bug == "rank_after_tie" else position
            last = score
        result.append([team, rank])
    return result


def _reimburse_variant(data, bug):
    budget, claims = data
    total = sum(claims)
    if bug != "overpayment":
        budget = min(budget, total)
    result = [budget * amount // total for amount in claims]

    def priority(i):
        score = budget * claims[i] % total
        return score, 0 if bug == "remainder_priority" else claims[i]

    order = sorted(range(len(claims)), key=priority, reverse=True)
    for i in order[:budget - sum(result)]:
        result[i] += 1
    return result


_VARIANTS = {"d1": _parking_variant, "d2": _standings_variant, "d3": _reimburse_variant}


def valid_input(key, data) -> bool:
    """Reject counterexamples outside the specified JSON domain."""
    if not isinstance(data, list) or len(data) > 50:
        return False
    if key == "d1":
        return all(
            isinstance(row, list) and len(row) == 2
            and type(row[0]) is int and type(row[1]) is int
            and 0 <= row[0] < row[1] <= 1440
            for row in data
        )
    if key == "d2":
        seen = set()
        for row in data:
            if not isinstance(row, list) or len(row) != 3:
                return False
            team, version, score = row
            if not (
                isinstance(team, str) and len(team) == 1 and "A" <= team <= "Z"
                and type(version) is int and 1 <= version <= 100
                and (score is None or (type(score) is int and 0 <= score <= 100))
                and (team, version) not in seen
            ):
                return False
            seen.add((team, version))
        return True
    if key == "d3" and len(data) == 2:
        budget, claims = data
        return (
            type(budget) is int and 0 <= budget <= 10000
            and isinstance(claims, list) and 1 <= len(claims) <= 50
            and all(type(c) is int and 1 <= c <= 1000 for c in claims)
        )
    return False


def classify(key, data) -> list[str]:
    """Return only defects that change the result when enabled individually."""
    if not valid_input(key, data):
        return []
    expected = ORACLES[key](data)
    hits = []
    for bug in CASES[key]["groups"]:
        try:
            actual = _VARIANTS[key](data, bug)
        except (TypeError, ValueError, ArithmeticError, IndexError, KeyError):
            continue
        if actual != expected:
            hits.append(bug)
    return hits
