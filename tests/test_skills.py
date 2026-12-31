"""Structural, fixture-based behavior, and safety checks for NASGA skills."""
from datetime import date
import json
import math
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = [
    "athlete-id-lookup",
    "games-nearby",
    "games-by-state",
    "athlete-period-bests",
    "athlete-scouting",
    "mock-games",
]
FIXTURES = json.loads((ROOT / "tests/fixtures/scenarios.json").read_text(encoding="utf-8"))


def parse_frontmatter(text):
    """Parse the constrained YAML frontmatter fields used by these skills."""
    if not text.startswith("---\n"):
        raise ValueError("frontmatter must start at byte zero")
    end = text.find("\n---\n", 4)
    if end < 0:
        raise ValueError("frontmatter closing delimiter missing")
    fields = {}
    for line in text[4:end].splitlines():
        if line.startswith("  "):
            continue
        key, sep, value = line.partition(":")
        if sep:
            fields[key.strip()] = value.strip()
    return fields


def select_period_scores(scores, start, end, class_name=None):
    start_date, end_date = date.fromisoformat(start), date.fromisoformat(end)
    selected = []
    for score in scores:
        raw_date = score.get("eventYear")
        if not raw_date:
            continue
        score_date = date.fromisoformat(raw_date[:10])
        if start_date <= score_date < end_date and (class_name is None or score.get("class") == class_name):
            selected.append(score)
    return selected


def haversine_km(origin, target):
    radius = 6371.0088
    lat1, lon1 = math.radians(origin["latitude"]), math.radians(origin["longitude"])
    lat2, lon2 = math.radians(target["latitude"]), math.radians(target["longitude"])
    delta_lat, delta_lon = lat2 - lat1, lon2 - lon1
    a = math.sin(delta_lat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(delta_lon / 2) ** 2
    return radius * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def mock_event_order(athletes, event, class_name, start, end):
    rows = []
    missing = []
    for athlete in athletes:
        scores = select_period_scores(athlete["scores"], start, end, class_name)
        marks = [
            (float(score[event][:-1]), score)
            for score in scores
            if isinstance(score.get(event), str) and re.fullmatch(r"\d+(?:\.\d+)?m", score[event])
        ]
        if marks:
            best_mark, source = max(marks, key=lambda pair: pair[0])
            rows.append((best_mark, athlete["athlete_id"], source))
        else:
            missing.append(athlete["athlete_id"])
    rows.sort(key=lambda row: row[0], reverse=True)
    return rows, missing


def place_points(rows, missing):
    """Score one event: points equal place, ties and no-marks share the average of their places."""
    points = {}
    place = 1
    index = 0
    while index < len(rows):
        tied = [row for row in rows[index:] if row[0] == rows[index][0]]
        share = sum(range(place, place + len(tied))) / len(tied)
        for row in tied:
            points[row[1]] = share
        place += len(tied)
        index += len(tied)
    if missing:
        share = sum(range(place, place + len(missing))) / len(missing)
        for athlete_id in missing:
            points[athlete_id] = share
    return points


def mock_standings(athletes, events, class_name, start, end):
    event_points = {}
    totals = {athlete["athlete_id"]: 0 for athlete in athletes}
    for event in events:
        rows, missing = mock_event_order(athletes, event, class_name, start, end)
        if not rows:
            continue
        event_points[event] = place_points(rows, missing)
        for athlete_id, points in event_points[event].items():
            totals[athlete_id] += points
    standings = sorted(totals, key=lambda athlete_id: totals[athlete_id])
    return event_points, totals, standings


def compare_event_best_scores(athletes, event, start, end, same_implements_confirmed=False, class_name=None):
    """Compare best event marks; never substitute meet placement for a mark."""
    def parse_mark(value):
        if not isinstance(value, str):
            return None
        text = value.strip()
        metric = re.fullmatch(r"(\d+(?:\.\d+)?)m", text, re.I)
        if metric:
            return float(metric.group(1)) * 39.3700787402
        imperial = re.fullmatch(r"(\d+)'\s*(\d+(?:\.\d+)?)\"", text)
        if imperial:
            return int(imperial.group(1)) * 12 + float(imperial.group(2))
        return None

    eligible = []
    for athlete in athletes:
        scores = select_period_scores(athlete["scores"], start, end, class_name)
        candidates = []
        for score in scores:
            value = parse_mark(score.get(event))
            if value is not None:
                candidates.append((value, score))
        if candidates:
            value, score = max(candidates, key=lambda row: row[0])
            eligible.append({"name": athlete["name"], "athlete_id": athlete["athlete_id"],
                             "mark": score[event], "normalized": value, "class": score["class"],
                             "gameId": score.get("gameId"), "date": score.get("eventYear")})

    if len(eligible) == 2 and eligible[0]["class"] != eligible[1]["class"] and not same_implements_confirmed:
        return {"direction": "incomparable classes", "athletes": eligible, "basis": "event mark"}
    if len(eligible) < 2:
        return {"direction": "insufficient marks", "athletes": eligible, "basis": "event mark"}
    eligible.sort(key=lambda row: row["normalized"], reverse=True)
    winner = eligible[0]["name"]
    return {"direction": f"{winner} farther", "athletes": eligible, "basis": "event mark"}


class SkillCollectionTests(unittest.TestCase):
    def test_expected_skill_files_and_frontmatter(self):
        for slug in SKILLS:
            with self.subTest(skill=slug):
                path = ROOT / slug / "SKILL.md"
                self.assertTrue(path.is_file())
                content = path.read_text(encoding="utf-8")
                fields = parse_frontmatter(content)
                self.assertEqual(fields.get("name"), slug)
                self.assertLessEqual(len(fields.get("description", "")), 1024)
                self.assertTrue(fields["description"])
                self.assertRegex(fields["name"], r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
                for key in ("name", "description", "license", "compatibility", "metadata"):
                    self.assertIn(key, fields)
                self.assertEqual(fields["license"], "Apache-2.0")
                self.assertNotIn("hermes:", content)
                self.assertNotIn("platforms:", fields)
                self.assertNotIn("author", fields)
                self.assertIn("## Pitfalls", content)
                self.assertIn("## Verification", content)

    def test_read_only_scope(self):
        for slug in SKILLS:
            with self.subTest(skill=slug):
                content = (ROOT / slug / "SKILL.md").read_text(encoding="utf-8")
                self.assertRegex(content, r"(?i)read.only|only use GET|public GET")
                self.assertNotRegex(content, r"(?m)^\s*`(?:POST|PUT|DELETE)\s+/api/")

    def test_class_comparability_rules_exist_where_marks_are_compared(self):
        for slug in ("athlete-period-bests", "athlete-scouting", "mock-games"):
            with self.subTest(skill=slug):
                content = (ROOT / slug / "SKILL.md").read_text(encoding="utf-8").lower()
                self.assertIn("class", content)
                self.assertRegex(content, r"different classes|across classes|matching event and class|exact class")

    def test_scouting_compares_event_marks_not_places_across_confirmed_equivalent_classes(self):
        case = FIXTURES["scouting"]
        results = compare_event_best_scores(
            case["athletes"], case["event"], case["start_inclusive"], case["end_exclusive"],
            same_implements_confirmed=case["same_implements_confirmed"],
        )
        self.assertEqual(results["direction"], case["expected_direction"])
        expected_by_id = {
            athlete["athlete_id"]: {"mark": mark, "class": class_name, "gameId": game_id}
            for athlete, mark, class_name, game_id in zip(
                case["athletes"], case["expected_marks"], case["expected_classes"], case["expected_game_ids"]
            )
        }
        for result in results["athletes"]:
            with self.subTest(athlete=result["athlete_id"]):
                expected = expected_by_id[result["athlete_id"]]
                self.assertEqual(result["mark"], expected["mark"])
                self.assertEqual(result["class"], expected["class"])
                self.assertEqual(result["gameId"], expected["gameId"])
        self.assertNotEqual(results["basis"], "place")

    def test_scouting_refuses_cross_class_comparison_without_explicit_implement_confirmation(self):
        case = FIXTURES["scouting"]
        results = compare_event_best_scores(
            case["athletes"], case["event"], case["start_inclusive"], case["end_exclusive"],
            same_implements_confirmed=False,
        )
        self.assertEqual(results["direction"], "incomparable classes")
        self.assertEqual(results["basis"], "event mark")

    def test_name_lookup_requires_disambiguation(self):
        content = (ROOT / "athlete-id-lookup" / "SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("do not choose the first", content)
        self.assertIn("mergedinto", content)
        self.assertIn("scoreid", content)

    def test_fixture_athlete_search_preserves_ambiguity(self):
        case = FIXTURES["athlete_lookup"]
        exact_matches = [m for m in case["matches"] if m["athleteName"].casefold() == case["query"].casefold()]
        self.assertEqual(len(exact_matches), 2)
        self.assertTrue(case["expected_unresolved"])

    def test_period_filter_is_exact_and_class_scoped(self):
        case = FIXTURES["period_bests"]
        rows = select_period_scores(case["scores"], case["start_inclusive"], case["end_exclusive"], case["exact_class"])
        best = max(rows, key=lambda row: float(row["braemar"][:-1]))
        self.assertEqual(best["gameId"], case["expected_best_game_id"])
        self.assertEqual(best["braemar"], case["expected_best_mark"])
        self.assertEqual({row["class"] for row in rows}, {case["exact_class"]})

    def test_state_fixture_uses_confirmed_state_and_future_dates(self):
        case = FIXTURES["state_games"]
        matches = [g for g in case["games"] if g["state"] == case["state"] and g["date"] >= case["today"]]
        self.assertEqual([g["id"] for g in matches], case["expected_game_ids"])

    def test_nearby_fixture_filters_radius_and_missing_coordinates(self):
        case = FIXTURES["nearby_games"]
        found = []
        missing = 0
        for game in case["games"]:
            if game["date"] < case["today"]:
                continue
            if game["latitude"] is None or game["longitude"] is None:
                missing += 1
                continue
            if haversine_km(case["origin"], game) <= case["radius_km"]:
                found.append(game["id"])
        self.assertEqual(found, case["expected_game_ids"])
        self.assertEqual(missing, case["expected_missing_coordinate_count"])

    def test_mock_fixture_uses_best_marks_and_keeps_class_separate(self):
        case = FIXTURES["mock_game"]
        for event, expected in case["expected_event_places"].items():
            rows, missing = mock_event_order(case["athletes"], event, case["class"], case["start_inclusive"], case["end_exclusive"])
            self.assertEqual([row[1] for row in rows], expected)
            if event == "braemar":
                self.assertEqual(missing, case["expected_missing_braemar_athletes"])
        # The Pro mark is deliberately much higher and must not leak into this class bracket.
        braemar_rows, _ = mock_event_order(case["athletes"], "braemar", case["class"], case["start_inclusive"], case["end_exclusive"])
        self.assertNotIn(18.0, [row[0] for row in braemar_rows])

    def test_mock_fixture_scores_place_points_lowest_total_wins(self):
        case = FIXTURES["mock_game"]
        event_points, totals, standings = mock_standings(
            case["athletes"], case["scored_events"], case["class"], case["start_inclusive"], case["end_exclusive"]
        )
        for event, expected in case["expected_event_points"].items():
            with self.subTest(event=event):
                self.assertEqual({str(k): v for k, v in event_points[event].items()}, expected)
                count = len(case["athletes"])
                self.assertEqual(sum(event_points[event].values()), count * (count + 1) / 2)
        self.assertEqual({str(k): v for k, v in totals.items()}, case["expected_totals"])
        self.assertEqual(standings, case["expected_standings"])

    def test_mock_skill_documents_place_point_scoring(self):
        content = (ROOT / "mock-games" / "SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("1st = 1 point", content)
        self.assertIn("lowest total wins", content)
        self.assertIn("average of the places", content)


if __name__ == "__main__":
    unittest.main()
