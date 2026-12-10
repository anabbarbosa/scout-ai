"""The synthetic beauty-retail demo dataset (scout_ai.demo.scenario)."""

from collections import defaultdict
from pathlib import Path

from scout_ai.db.models import DealOutcome
from scout_ai.demo.scenario import BROKEN, REGIONS, SPEND_MONTHS, generate, rivals
from scout_ai.demo.schema import SCHEMAS, TABLES, write_dataset


def test_tables_match_the_schema_and_repeat_with_the_seed(tmp_path: Path) -> None:
    tables = generate(7)
    assert set(tables) == set(TABLES)
    for name, table in tables.items():
        assert table.schema.equals(SCHEMAS[name])
        assert table.num_rows > 0
    assert all(generate(7)[t].equals(tables[t]) for t in TABLES)
    manifest = write_dataset(tables, tmp_path, seed=7)
    assert manifest.row_counts["marketing_spend"] == SPEND_MONTHS * len(REGIONS)


def test_funnel_never_grows_and_campaigns_match() -> None:
    tables = generate(1)
    funnel = tables["funnel_metrics"].to_pylist()
    assert all(r["mqls"] >= 0 and r["opportunities"] >= r["deals_won"] >= 0 for r in funnel)
    named = {r["campaign"] for r in funnel if r["campaign"]}
    assert named == {c["name"] for c in tables["campaigns"].to_pylist()}


def test_the_stories_are_in_the_data() -> None:
    tables = generate(42)
    funnel = tables["funnel_metrics"].to_pylist()
    by_channel: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    broken: dict[int, list[int]] = defaultdict(lambda: [0, 0])
    for r in funnel:
        by_channel[r["channel"]][0] += r["mqls"]
        by_channel[r["channel"]][1] += r["deals_won"]
        if r["campaign"] == BROKEN[0]:
            broken[r["period"].month][0] += r["opportunities"]
            broken[r["period"].month][1] += r["deals_won"]

    def rate(channel: str) -> float:
        signups, orders = by_channel[channel]
        return orders / signups

    assert rate("Paid Social") < rate("Email & CRM") / 5
    month = BROKEN[1]
    assert broken[month][1] / broken[month][0] < broken[month - 1][1] / broken[month - 1][0] / 3

    switching = tables["deals_competition"].to_pylist()
    first = rivals()[0]
    won = sum(1 for r in switching if r["competitor"] == first and r["outcome"] == "won")
    lost = sum(1 for r in switching if r["competitor"] == first and r["outcome"] == "lost")
    assert lost > won
    assert all(
        (r["closed_at"] is None) == (r["outcome"] == DealOutcome.OPEN.value) for r in switching
    )
    assert len({r["deal_id"] for r in switching}) == len(switching)
