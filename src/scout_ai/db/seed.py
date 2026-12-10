"""Seed the monitored competitors and their sources (README §3). Safe to run repeatedly.

Competitors no longer listed here are removed with their sources, snapshots and signals.
"""

from dataclasses import dataclass, field

from sqlalchemy import select
from sqlalchemy.orm import Session

from scout_ai.db.models import Competitor, CompetitorTier, Frequency, Source, SourceType


@dataclass(frozen=True)
class SeedCompetitor:
    name: str
    website: str
    tier: CompetitorTier
    sources: list[tuple[SourceType, str, Frequency]] = field(default_factory=list)


W, M = Frequency.WEEKLY, Frequency.MONTHLY
MECCA = "https://www.mecca.com/en-au"

# Sephora's rivals for the portfolio concept (README §3). Every URL was fetched on
# 2026-12-02 with the collector's user agent: status 200, allowed by robots.txt, and the
# useful text is in the HTML. Top 3 sources are collected weekly, watchlist ones monthly.
# Left out: boots.com and douglas.de answer 403 to bots (Douglas's corporate site is open);
# Nordstrom renders with JavaScript only; Ulta's and MECCA's job lists are JavaScript-only
# (MECCA's openings live on Workday); Ulta's new-arrivals page is close to MAX_BYTES; its
# investor page repeats the press feed.
# MECCA's robots.txt asks for a 10-second crawl delay, which the client honours.
COMPETITORS = [
    SeedCompetitor(
        "Ulta Beauty",
        "https://www.ulta.com/",
        CompetitorTier.TOP3,
        [
            (SourceType.HOMEPAGE, "https://www.ulta.com/", W),
            (SourceType.PRESS, "https://www.ulta.com/investor/news-events/press-releases/rss", W),
            (SourceType.PRICING, "https://www.ulta.com/promotion/all", W),
            (SourceType.PRICING, "https://www.ulta.com/rewards/all", W),
            (SourceType.EVENTS, "https://www.ulta.com/beautyservices/store-events", W),
        ],
    ),
    SeedCompetitor(
        "Douglas",
        "https://douglas.group/en",
        CompetitorTier.TOP3,
        [
            (SourceType.HOMEPAGE, "https://douglas.group/en", W),
            (SourceType.PRESS, "https://douglas.group/en/newsroom/press-releases", W),
            (SourceType.PRESS, "https://douglas.group/en/investors/financial-news", W),
            (SourceType.SEGMENT_PAGE, "https://douglas.group/en/about-us", W),
        ],
    ),
    SeedCompetitor(
        "MECCA",
        "https://www.mecca.com/en-au/",
        CompetitorTier.TOP3,
        [
            (SourceType.HOMEPAGE, f"{MECCA}/", W),
            (SourceType.PRESS, f"{MECCA}/about-mecca/newsroom/", W),
            (SourceType.SEGMENT_PAGE, f"{MECCA}/new/", W),
            (SourceType.PRICING, f"{MECCA}/beauty-loop/", W),
        ],
    ),
    SeedCompetitor(
        "Space NK",
        "https://www.spacenk.com/uk/home",
        CompetitorTier.WATCHLIST,
        [
            (SourceType.HOMEPAGE, "https://www.spacenk.com/uk/home", M),
            (SourceType.SEGMENT_PAGE, "https://www.spacenk.com/uk/new", M),
            (SourceType.PRICING, "https://www.spacenk.com/uk/offers", M),
            (SourceType.PRICING, "https://www.spacenk.com/uk/NDULGE.html", M),
        ],
    ),
    SeedCompetitor(
        "LOOKFANTASTIC",
        "https://www.lookfantastic.com/",
        CompetitorTier.WATCHLIST,
        [
            (SourceType.HOMEPAGE, "https://www.lookfantastic.com/", M),
            (SourceType.PRICING, "https://www.lookfantastic.com/c/beauty-plus/hub/", M),
            (SourceType.PRICING, "https://www.lookfantastic.com/c/health-beauty/offers/", M),
        ],
    ),
]


def seed(session: Session) -> None:
    """Insert missing competitors and sources; existing rows are updated in place.

    Competitors and sources that are no longer listed are deleted, with what hangs off them.
    """
    listed = {item.name for item in COMPETITORS}
    for old in session.scalars(select(Competitor).where(Competitor.name.not_in(listed))):
        session.delete(old)
    for item in COMPETITORS:
        competitor = session.scalar(select(Competitor).where(Competitor.name == item.name))
        if competitor is None:
            competitor = Competitor(name=item.name)
            session.add(competitor)
        competitor.website = item.website
        competitor.tier = item.tier

        existing = {source.url: source for source in competitor.sources}
        for source_type, url, frequency in item.sources:
            source = existing.get(url)
            if source is None:
                source = Source(url=url)
                competitor.sources.append(source)
            source.type = source_type
            source.frequency = frequency
        urls = {url for _, url, _ in item.sources}
        for source in list(competitor.sources):
            if source.url not in urls:
                competitor.sources.remove(source)
    session.flush()
