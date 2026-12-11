import json

import pytest

from profilekit import metrics


def days(*counts, start="2026-01-01"):
    from datetime import date, timedelta
    d0 = date.fromisoformat(start)
    return [((d0 + timedelta(i)).isoformat(), c) for i, c in enumerate(counts)]


# --- streaks ---------------------------------------------------------------

@pytest.mark.parametrize("counts, expected", [
    ((), (0, 0)),
    ((0, 0, 0), (0, 0)),
    ((1, 1, 1), (3, 3)),
    ((1, 1, 0, 1, 1, 1, 0, 1), (3, 1)),
    ((2, 3, 0, 5), (2, 1)),
])
def test_streaks(counts, expected):
    assert metrics.streaks(days(*counts)) == expected


def test_quiet_today_keeps_current_streak():
    # Today (last day) has nothing yet: the streak up to yesterday survives.
    assert metrics.streaks(days(1, 1, 1, 0)) == (3, 3)


def test_quiet_yesterday_breaks_current_streak():
    assert metrics.streaks(days(1, 1, 0, 0)) == (2, 0)


def test_longest_streak_can_be_in_the_past():
    assert metrics.streaks(days(1, 1, 1, 1, 0, 1)) == (4, 1)


# --- monthly totals --------------------------------------------------------

def test_monthly_totals_cover_last_12_months_oldest_first():
    data = [("2025-12-31", 4), ("2026-01-15", 2), ("2026-01-16", 3), ("2026-11-30", 7)]
    months = metrics.monthly_totals(data)
    assert len(months) == 12
    assert months[0] == ("2025-12", 4)
    assert months[1] == ("2026-01", 5)
    assert months[-1] == ("2026-11", 7)
    assert months[5] == ("2026-05", 0)


def test_monthly_totals_cross_year_boundary():
    months = metrics.monthly_totals([("2026-02-01", 1)], months=3)
    assert [k for k, _ in months] == ["2025-12", "2026-01", "2026-02"]


def test_monthly_totals_empty():
    assert metrics.monthly_totals([]) == []


# --- language share --------------------------------------------------------

def test_flutter_scaffold_is_dropped_only_in_flutter_repos():
    flutter = {"Dart": 8_000, "C++": 25_000, "CMake": 20_000, "Swift": 2_000, "HTML": 1_000}
    assert metrics.drop_flutter_scaffold(flutter) == {"Dart": 8_000, "HTML": 1_000}
    native = {"C++": 25_000, "CMake": 3_000}
    assert metrics.drop_flutter_scaffold(native) == native


def test_language_share_excludes_markup_and_folds_small_languages():
    repos = [
        {"languages": {"Python": 600, "HTML": 10_000, "CSS": 500}},
        {"languages": {"Dart": 300, "C++": 9_000, "CMake": 9_000}},   # Flutter app
        {"languages": {"Go": 60, "Rust": 40}},
    ]
    share = dict(metrics.language_share(repos, {}, {"HTML", "CSS"}, top=2))
    assert set(share) == {"Python", "Dart", "Other"}
    assert share["Python"] == pytest.approx(0.6)
    assert share["Dart"] == pytest.approx(0.3)
    assert share["Other"] == pytest.approx(0.1)


def test_notebooks_count_only_code_cells():
    repos = [{"languages": {"Jupyter Notebook": 1_000_000, "Python": 100}, "notebooks": ["a"]}]
    notebooks = {"a": {"language": "Python", "code_bytes": 300}}
    share = metrics.language_share(repos, notebooks, set())
    assert share == [("Python", pytest.approx(1.0))]


def test_notebook_kernel_language_is_credited():
    repos = [{"languages": {"Jupyter Notebook": 5_000, "Python": 300}, "notebooks": ["r"]}]
    notebooks = {"r": {"language": "R", "code_bytes": 100}}
    share = dict(metrics.language_share(repos, notebooks, set()))
    assert share["Python"] == pytest.approx(0.75)
    assert share["R"] == pytest.approx(0.25)


def test_tiny_remainder_is_not_shown_as_other():
    repos = [{"languages": {"Python": 9_990, "Go": 10}}]
    share = metrics.language_share(repos, {}, set(), top=1)
    assert share == [("Python", pytest.approx(1.0))]


def test_language_share_empty():
    assert metrics.language_share([], {}, set()) == []


def test_percentages_add_up_to_100():
    shares = [("a", 1 / 3), ("b", 1 / 3), ("c", 1 / 3)]
    assert sum(metrics.percentages(shares)) == 100
    assert metrics.percentages([("a", 0.666), ("b", 0.334)]) == [67, 33]


# --- notebook parsing ------------------------------------------------------

def notebook(cells, language="python"):
    return json.dumps({"metadata": {"kernelspec": {"language": language}}, "cells": cells})


def test_notebook_code_ignores_markdown_and_outputs():
    nb = notebook([
        {"cell_type": "code", "source": ["import os\n", "x = 1"],
         "outputs": [{"data": {"image/png": "A" * 100_000}}]},
        {"cell_type": "markdown", "source": "# Title"},
        {"cell_type": "code", "source": "print(x)"},
    ])
    assert metrics.notebook_code(nb) == ("Python", len("import os\nx = 1") + len("print(x)"))


def test_notebook_code_counts_utf8_bytes_and_reads_language():
    assert metrics.notebook_code(notebook([{"cell_type": "code", "source": "é"}], "R")) == ("R", 2)


def test_notebook_code_reads_nbformat_3():
    nb = json.dumps({"metadata": {"language_info": {"name": "julia"}},
                     "worksheets": [{"cells": [{"cell_type": "code", "input": "1+1"}]}]})
    assert metrics.notebook_code(nb) == ("Julia", 3)


def test_notebook_code_survives_bad_json():
    assert metrics.notebook_code(b"not json") == ("Python", 0)


def test_streak_spans_give_dates():
    days = [("2026-01-01", 1), ("2026-01-02", 2), ("2026-01-03", 0),
            ("2026-01-04", 1), ("2026-01-05", 1), ("2026-01-06", 0)]
    runs = metrics.streak_spans(days)
    # a tie goes to the later streak; a quiet last day keeps the current one alive
    assert runs["longest"] == (2, "2026-01-04", "2026-01-05")
    assert runs["current"] == (2, "2026-01-04")
    assert runs["active"] == 4


def test_streak_spans_with_no_activity():
    runs = metrics.streak_spans([("2026-01-01", 0), ("2026-01-02", 0)])
    assert runs["longest"] == (0, None, None)
    assert runs["current"] == (0, None)
    assert runs["active"] == 0
