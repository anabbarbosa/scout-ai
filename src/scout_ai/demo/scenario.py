"""A synthetic beauty-retail dataset for the Sephora concept: `scout demo` (guide Step 5).

Nothing here comes from Sephora or any real company: volumes, rates, campaigns, spend and
shopper switching are invented, in the same four tables `scout load` reads. The numbers
are shaped so the dashboard and the recommendations have real stories to find:

- Paid Social and creator campaigns bring many loyalty sign-ups that rarely become
  customers, while Email & CRM, the app and Paid Search convert best.
- North America spends the most, and its cost per new customer rises through the year;
  Asia-Pacific and Latin America grow on small budgets.
- One Paid Search campaign stops converting in the latest month.
- The first top-3 competitor wins more switching shoppers from Sephora than it loses,
  and more so in recent months; the others lose shoppers to Sephora.

The same seed gives the same tables. Funnel columns keep their CRM names: `mqls` are
loyalty sign-ups, `opportunities` shoppers who built a cart, `deals_won` new customers
(first orders) and `revenue` their first-order revenue. In `deals_competition`, each row
is one shopper from a (synthetic) panel: `won` moved from that competitor to Sephora,
`lost` moved the other way, `open` shops at both; `amount` is their yearly beauty spend.
"""

import random
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from typing import Any

import pyarrow as pa

from scout_ai.db.models import CompetitorTier, DealOutcome, Region
from scout_ai.db.seed import COMPETITORS
from scout_ai.demo.schema import SCHEMAS, TABLES

FIRST_MONTH = date(2026, 1, 1)
FUNNEL_MONTHS = 11  # January to November 2026; November is the month in progress
SPEND_MONTHS = 10  # spend exports end with the last complete month, October
CENT = Decimal("0.01")

# Monthly beauty retail seasonality: Valentine's, spring and holiday peaks.
SEASON = [0.86, 0.95, 1.0, 1.06, 1.02, 0.9, 0.86, 0.96, 1.0, 1.08, 1.32]


@dataclass(frozen=True)
class RegionPlan:
    region: Region
    signups: int  # loyalty sign-ups in an average month
    spend: int  # monthly Marketing spend, USD
    first_order: float  # average first-order value, USD
    growth: float  # monthly change in sign-ups
    spend_growth: float  # monthly change in spend
    conversion_drift: float  # monthly change in cart-to-order conversion


REGIONS = [
    RegionPlan(Region.NORTH_AMERICA, 92_000, 520_000, 72.0, 0.004, 0.022, -0.028),
    RegionPlan(Region.EUROPE, 61_000, 275_000, 64.0, 0.006, 0.008, 0.0),
    RegionPlan(Region.ASIA_PACIFIC, 36_000, 120_000, 58.0, 0.032, 0.012, 0.006),
    RegionPlan(Region.MIDDLE_EAST, 14_000, 52_000, 88.0, 0.012, 0.01, 0.002),
    RegionPlan(Region.LATIN_AMERICA, 33_000, 82_000, 44.0, 0.022, 0.01, 0.006),
]


@dataclass(frozen=True)
class ChannelPlan:
    name: str
    share: float  # of a region's sign-ups
    to_cart: float  # sign-up to cart
    to_order: float  # cart to first order


CHANNELS = [
    ChannelPlan("Paid Social", 0.25, 0.07, 0.17),
    ChannelPlan("Influencers & Creators", 0.14, 0.11, 0.21),
    ChannelPlan("Paid Search", 0.16, 0.33, 0.36),
    ChannelPlan("Email & CRM", 0.12, 0.41, 0.42),
    ChannelPlan("Organic Search", 0.1, 0.29, 0.31),
    ChannelPlan("App", 0.08, 0.39, 0.41),
    ChannelPlan("Affiliates", 0.07, 0.26, 0.33),
    ChannelPlan("In-store", 0.05, 0.48, 0.52),
    ChannelPlan("Referrals", 0.03, 0.34, 0.39),
]
# Paid Social grows its share in North America through the year (a short-video push).
SOCIAL_PUSH = 0.018


@dataclass(frozen=True)
class CampaignPlan:
    name: str
    channel: str
    regions: tuple[Region, ...]
    months: tuple[int, ...]  # 1-based months of 2026
    weight: float  # share of the channel's sign-ups in those cells
    to_order: float = 1.0  # multiplier on the channel's cart-to-order rate


ALL = tuple(r.region for r in REGIONS)
NA, EU, AP = (Region.NORTH_AMERICA,), (Region.EUROPE,), (Region.ASIA_PACIFIC,)
ME, LA = (Region.MIDDLE_EAST,), (Region.LATIN_AMERICA,)

CAMPAIGNS = [
    CampaignPlan(
        "Glow Up Challenge", "Paid Social", NA + EU, (3, 4, 5, 6, 7, 8, 9, 10, 11), 0.55, 0.45
    ),
    CampaignPlan("Valentine's Fragrance Sets", "Paid Social", ALL, (1, 2), 0.5),
    CampaignPlan("Holiday Gift Guide", "Paid Social", ALL, (10, 11), 0.6, 1.25),
    CampaignPlan("Lunar New Year Edit", "Paid Social", AP, (1, 2), 0.6, 1.2),
    CampaignPlan(
        "Creator Skincare Routines",
        "Influencers & Creators",
        ALL,
        (2, 3, 4, 5, 6, 7, 8, 9, 10, 11),
        0.5,
    ),
    CampaignPlan(
        "Fragrance Discovery Live", "Influencers & Creators", NA + EU + AP, (9, 10, 11), 0.45, 1.3
    ),
    CampaignPlan(
        "Fragrance Finder", "Paid Search", NA + EU, (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11), 0.35
    ),
    CampaignPlan("Clean Skincare Search", "Paid Search", ALL, (3, 4, 5, 6, 7, 8, 9, 10, 11), 0.3),
    CampaignPlan("Spring Savings Event", "Email & CRM", ALL, (4,), 0.7, 1.25),
    CampaignPlan("Fall Savings Event", "Email & CRM", ALL, (10, 11), 0.65, 1.3),
    CampaignPlan(
        "Birthday Gift Reminder", "Email & CRM", ALL, (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11), 0.25
    ),
    CampaignPlan("Mother's Day Gifts", "Email & CRM", ALL, (5,), 0.5, 1.15),
    CampaignPlan("Día de las Madres", "Paid Social", LA, (5,), 0.6, 1.3),
    CampaignPlan("Black Friday Early Access", "App", ALL, (11,), 0.75, 1.35),
    CampaignPlan("Shade Match AR", "App", NA + EU + AP, (6, 7, 8, 9, 10, 11), 0.4, 1.1),
    CampaignPlan("Back to School Minis", "Affiliates", (*NA, *LA), (8, 9), 0.55),
    CampaignPlan("Hair Care Week", "Affiliates", ALL, (6,), 0.5),
    CampaignPlan("Ramadan Beauty Edit", "Paid Social", ME, (2, 3), 0.6, 1.2),
    CampaignPlan("Singles' Day", "Paid Search", AP, (11,), 0.6, 1.2),
    CampaignPlan("Refer a Friend", "Referrals", ALL, (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11), 0.8),
    CampaignPlan("In-store Beauty Workshops", "In-store", ALL, (3, 4, 5, 9, 10, 11), 0.5, 1.1),
    CampaignPlan("Men's Grooming Launch", "Paid Search", NA + EU, (6, 7, 8), 0.3),
]
# The Paid Search campaign that stops converting in the latest complete month.
BROKEN = ("Fragrance Finder", 10, 0.12)


@dataclass(frozen=True)
class RivalPlan:
    won: int  # shoppers won from the rival over the year
    lost: int  # shoppers lost to it
    both: int  # shoppers who shop at both now
    spend: float  # average yearly beauty spend of those shoppers, USD
    recent_loss_tilt: float  # >1: losses lean to the latest months


# By position: the three top-3 competitors in seed order, then the watchlist.
RIVALS = [
    RivalPlan(118, 171, 236, 610.0, 1.6),
    RivalPlan(96, 81, 152, 540.0, 1.0),
    RivalPlan(64, 39, 88, 420.0, 0.9),
    RivalPlan(21, 24, 34, 690.0, 1.2),
    RivalPlan(11, 9, 17, 820.0, 1.0),
]


def generate(seed: int) -> dict[str, pa.Table]:
    """The four demo tables, in the shapes `write_dataset` and `scout load` expect."""
    rng = random.Random(seed)
    funnel = _funnel_rows(rng)
    rows: dict[str, list[dict[str, Any]]] = {
        "funnel_metrics": funnel,
        "campaigns": _campaign_rows(funnel),
        "marketing_spend": _spend_rows(rng),
        "deals_competition": _switching_rows(rng),
    }
    return {t: pa.Table.from_pylist(rows[t], schema=SCHEMAS[t]) for t in TABLES}


def _month(index: int) -> date:
    year, month = divmod(FIRST_MONTH.month - 1 + index, 12)
    return date(FIRST_MONTH.year + year, month + 1, 1)


def _noisy(rng: random.Random, value: float, spread: float = 0.06) -> float:
    return value * rng.uniform(1 - spread, 1 + spread)


def _count(rng: random.Random, value: float) -> int:
    """Round a fractional expectation to a whole number without losing small values."""
    whole = int(value)
    return whole + (1 if rng.random() < value - whole else 0)


def _shares(plan: RegionPlan, m: int) -> dict[str, float]:
    shares = {c.name: c.share for c in CHANNELS}
    if plan.region is Region.NORTH_AMERICA:
        push = SOCIAL_PUSH * m
        shares["Paid Social"] += push
        shares["Email & CRM"] -= push / 2
        shares["Organic Search"] -= push / 2
    return shares


def _funnel_rows(rng: random.Random) -> list[dict[str, Any]]:
    channels = {c.name: c for c in CHANNELS}
    rows: list[dict[str, Any]] = []
    for m in range(FUNNEL_MONTHS):
        period = _month(m)
        # November is only partly over: about a third of a month so far.
        progress = 0.35 if m == FUNNEL_MONTHS - 1 else 1.0
        for plan in REGIONS:
            base = plan.signups * SEASON[m] * (1 + plan.growth) ** m * progress
            drift = max(0.4, 1 + plan.conversion_drift * m)
            for name, share in _shares(plan, m).items():
                channel = channels[name]
                signups = _noisy(rng, base * share)
                active = [
                    c
                    for c in CAMPAIGNS
                    if c.channel == name and plan.region in c.regions and m + 1 in c.months
                ]
                parts: list[tuple[str, float, float]] = []
                left = 1.0
                for campaign in active:
                    weight = min(campaign.weight, left)
                    left -= weight
                    to_order = campaign.to_order
                    if (campaign.name, m + 1) == BROKEN[:2]:
                        to_order *= BROKEN[2]
                    parts.append((campaign.name, weight, to_order))
                if left > 0:
                    parts.append(("", left, 1.0))
                for campaign_name, weight, to_order in parts:
                    n_signups = _count(rng, signups * weight)
                    carts = _count(rng, n_signups * _noisy(rng, channel.to_cart, 0.12))
                    orders = _count(
                        rng,
                        carts * min(0.95, _noisy(rng, channel.to_order * drift * to_order, 0.12)),
                    )
                    revenue = Decimal(str(orders * _noisy(rng, plan.first_order, 0.08)))
                    if not (n_signups or carts or orders):
                        continue
                    rows.append(
                        {
                            "period": period,
                            "region": plan.region.value,
                            "channel": name,
                            "campaign": campaign_name,
                            "leads": 0,
                            "mqls": n_signups,
                            "sqls": 0,
                            "opportunities": carts,
                            "deals_won": orders,
                            "revenue": revenue.quantize(CENT),
                        }
                    )
    return rows


def _campaign_rows(funnel: list[dict[str, Any]]) -> list[dict[str, Any]]:
    channel = {c.name: c.channel for c in CAMPAIGNS}
    months: dict[str, list[date]] = {}
    for row in funnel:
        if row["campaign"] and row["mqls"]:
            months.setdefault(row["campaign"], []).append(row["period"])
    rows = []
    for name in sorted(months):
        first, last = min(months[name]), max(months[name])
        end = (last + timedelta(days=32)).replace(day=1) - timedelta(days=1)
        rows.append(
            {"name": name, "channel": channel[name], "first_mql_at": first, "last_mql_at": end}
        )
    return rows


def _spend_rows(rng: random.Random) -> list[dict[str, Any]]:
    rows = []
    for m in range(SPEND_MONTHS):
        for plan in REGIONS:
            amount = _noisy(rng, plan.spend * SEASON[m] * (1 + plan.spend_growth) ** m, 0.04)
            rows.append(
                {
                    "period": _month(m),
                    "region": plan.region.value,
                    "amount": Decimal(str(amount)).quantize(CENT),
                }
            )
    return rows


def rivals() -> list[str]:
    """Competitor names in the order RIVALS describes them: top 3 first, then the watchlist."""
    top = [c.name for c in COMPETITORS if c.tier is CompetitorTier.TOP3]
    watch = [c.name for c in COMPETITORS if c.tier is CompetitorTier.WATCHLIST]
    return (top + watch)[: len(RIVALS)]


def _switching_rows(rng: random.Random) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    last_closed = SPEND_MONTHS  # switching is measured through October
    for name, plan in zip(rivals(), RIVALS, strict=False):
        shoppers = (
            [DealOutcome.WON] * plan.won
            + [DealOutcome.LOST] * plan.lost
            + [DealOutcome.OPEN] * plan.both
        )
        for outcome in shoppers:
            closed_at = None
            if outcome is not DealOutcome.OPEN:
                tilt = plan.recent_loss_tilt if outcome is DealOutcome.LOST else 1.0
                # Later months weigh more when tilt > 1.
                weights = [
                    (1 + m / last_closed) ** (tilt - 1) * SEASON[m] for m in range(last_closed)
                ]
                m = rng.choices(range(last_closed), weights)[0]
                closed_at = _month(m) + timedelta(days=rng.randrange(28))
            amount = None
            if rng.random() > 0.08:  # the panel does not know everyone's spend
                amount = Decimal(str(rng.lognormvariate(0, 0.45) * plan.spend)).quantize(CENT)
            rows.append(
                {
                    "deal_id": "",
                    "competitor": name,
                    "outcome": outcome.value,
                    "amount": amount,
                    "closed_at": closed_at,
                }
            )
    rng.shuffle(rows)
    for index, row in enumerate(rows, 1):
        row["deal_id"] = f"panel-{index:04d}"
    return rows
