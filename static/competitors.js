// Positioning per competitor for the battlecards (README §3). Facts come from the rivals'
// own public pages, read on 2026-12-02; fields left null were not verified, and the
// battlecard says so instead of guessing. "weakness" and "angles" are hypotheses for
// Marketing to test, not findings.

export const DIMENSIONS = [
  ["origin", "Origin"],
  ["model", "Model"],
  ["markets", "Strong markets"],
  ["loyalty", "Loyalty program"],
  ["message", "Core message"],
  ["weakness", "Where Sephora can push"],
];

export const SEPHORA = {
  origin: "Paris, France (1970); part of LVMH since 1997",
  model: "Prestige multi-brand stores and e-commerce, plus its own Sephora Collection",
  markets: "Around 35 markets across the Americas, Europe, the Middle East and Asia",
  loyalty: "Free, tiered by yearly spend; names and perks vary by market",
  message: "Prestige beauty, discovery and community",
  weakness: "Prestige price points; no salon services in most stores",
};

export const PROFILES = {
  "Ulta Beauty": {
    logo: "ulta-beauty.svg", // official logo, from the brand's own website
    origin: "USA",
    model: "Mass to prestige under one roof, 600+ brands, with in-store salon services",
    markets: "USA (1,500+ locations); UK and Ireland through Space NK, a Mexico joint venture, a Middle East franchise",
    loyalty: "Ulta Beauty Rewards: Member, Platinum (from $500 a year), Diamond (from $1,200); 1 to 1.5 points per $1",
    message: "The largest specialty beauty retailer in the U.S.; “the rewardiest program in beauty”",
    weakness: "A mass-heavy assortment next to prestige brands",
    why: "Sephora's direct rival in the U.S. and the one that takes the most switching shoppers in the panel. It now owns Space NK, so its moves reach the UK too.",
    angles: [
      "Answer the points-based loyalty pitch with what points cannot buy: early access, events and prestige exclusives.",
      "Lead with prestige exclusives and expert advice where Ulta's mix leans mass.",
    ],
  },
  Douglas: {
    logo: "douglas.svg", // official logo, from the brand's own website
    origin: "Germany (1821)",
    model: "Omnichannel premium beauty: about 1,970 stores and online shops under DOUGLAS, Parfumdreams, NOCIBÉ and Niche Beauty",
    markets: "27 European countries; Germany, France, the Netherlands, Italy and Poland first",
    loyalty: "Beauty Card, with more than 64 million members",
    message: "The leading omnichannel premium beauty destination in Europe",
    weakness: "Several banners and country sites to keep consistent",
    why: "Sephora's main rival in Europe, with a loyalty base few retailers can match.",
    angles: [
      "Win Beauty Card members over with exclusives and services rather than discounts.",
      "In France, where NOCIBÉ competes head-on, lead with Sephora's home-market heritage.",
    ],
  },
  MECCA: {
    logo: "mecca.svg", // official logo, from the brand's own website
    origin: "Melbourne, Australia (1997)",
    model: "Prestige beauty stores and online",
    markets: "Australia and New Zealand",
    loyalty: "Beauty Loop, tiered by yearly spend, with gifts, “Insider Access” to launches and event invitations",
    message: "Australasia's largest prestige beauty retailer; “embolden through beauty”",
    weakness: "Two markets only, so global brand launches can reach Sephora first",
    why: "Sephora's main rival in Australia and New Zealand, with a loyalty program built on access and events.",
    angles: [
      "Bring global launches and exclusives to Australia first, where MECCA's Insider Access is the hook.",
      "Match its event-led loyalty with Sephora's own in-store experiences.",
    ],
  },
  "Space NK": {
    logo: "space-nk.svg", // official logo, from the brand's own website
    origin: "UK; now part of Ulta Beauty",
    model: "Luxury beauty boutiques and online",
    markets: "UK and Ireland, with US and Netherlands sites",
    loyalty: "N.DULGE: 1 point per £1 and a reward every 100 points; Deluxe tier from £1,000 a year",
    message: null,
    weakness: null,
    why: "A luxury niche in the UK and Ireland. Now owned by Ulta, so its moves may preview Ulta's in Europe.",
    angles: ["Watch whether Ulta brings its loyalty model or brands to Space NK."],
  },
  LOOKFANTASTIC: {
    logo: "lookfantastic.svg", // official logo, from the brand's own website
    origin: null,
    model: "Online-only beauty retailer",
    markets: "UK first (prices in £)",
    loyalty: "Paid membership: LF Beauty Plus+",
    message: "Offers and free standard delivery over £25",
    weakness: "No stores for testing, advice or services",
    why: "A large online rival that competes on offers and delivery.",
    angles: ["Answer on value with testing, advice and same-day options it cannot give online."],
  },
};
