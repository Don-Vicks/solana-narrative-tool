"""
Social & Community Signal Collector
Gathers signals from ecosystem blogs, research reports, RSS feeds,
and curated KOL sources.
"""

import httpx
import asyncio
import feedparser
from datetime import datetime, timedelta, timezone
from typing import Any
from config import Config


class SocialSignalCollector:
    """Collects social and community signals from the Solana ecosystem."""

    def __init__(self):
        self.source_name = "social"

    # Curated ecosystem RSS/blog feeds
    ECOSYSTEM_FEEDS = [
        {
            "name": "Solana Blog",
            "url": "https://solana.com/news/rss.xml",
            "weight": 9,
        },
        {
            "name": "Helius Blog",
            "url": "https://www.helius.dev/blog/rss.xml",
            "weight": 8,
        },
        {
            "name": "Jito Blog",
            "url": "https://www.jito.network/blog/rss.xml",
            "weight": 7,
        },
        {
            "name": "Phantom Blog",
            "url": "https://phantom.app/blog/rss.xml",
            "weight": 7,
        },
    ]

    # Curated KOL and research sources (scraped via public APIs)
    RESEARCH_SOURCES = [
        {
            "name": "Messari - Solana",
            "url": "https://messari.io/api/v1/news?tags=solana",
            "type": "api",
        },
    ]

    # Ecosystem trends to search for in news
    NARRATIVE_KEYWORDS = [
        "token extensions",
        "compressed NFT",
        "cNFT",
        "Firedancer",
        "Frankendancer",
        "blink",
        "actions",
        "ZK compression",
        "light protocol",
        "restaking",
        "liquid staking",
        "DePIN",
        "RWA",
        "real world assets",
        "AI agent",
        "AI x crypto",
        "Solana mobile",
        "Saga",
        "Chapter 2",
        "MEV",
        "Jito",
        "Jupiter",
        "Marinade",
        "Tensor",
        "Raydium",
        "Orca",
        "Drift",
        "Helium",
        "Render",
        "Hivemapper",
        "Pyth",
        "Switchboard",
        "Wormhole",
        "modular",
        "SVM",
        "Solana Virtual Machine",
        "rollup",
        "intent",
        "cross-chain",
        "interoperability",
        "stablecoin",
        "USDC",
        "payments",
        "PayPal",
        "Stripe",
        "Visa",
        "institutional",
        "ETF",
        "governance",
        "DAO",
        "meme coin",
        "pump.fun",
        "bonding curve",
        "creator economy",
        "social fi",
        "prediction market",
        "perp",
        "perpetual",
        "options",
        "yield",
        "lending",
        "borrowing",
        "oracle",
        "gaming",
        "metaverse",
        "account abstraction",
        "gasless",
        "passkey",
        "wallet",
        "embedded wallet",
    ]

    async def collect(self) -> list[dict[str, Any]]:
        """Collect all social/community signals."""
        signals = []

        async with httpx.AsyncClient(timeout=20.0) as client:
            results = await asyncio.gather(
                self._collect_rss_feeds(client),
                self._collect_ecosystem_news(client),
                self._collect_solana_beach_data(client),
                return_exceptions=True,
            )

            for result in results:
                if isinstance(result, Exception):
                    print(f"[Social] Error: {result}")
                    continue
                signals.extend(result)

        return signals

    async def _collect_rss_feeds(self, client: httpx.AsyncClient) -> list[dict]:
        """Parse RSS feeds from ecosystem blogs."""
        signals = []
        cutoff = datetime.now(timezone.utc) - timedelta(days=Config.FORTNIGHT_DAYS)

        for feed_info in self.ECOSYSTEM_FEEDS:
            try:
                resp = await client.get(feed_info["url"])
                if resp.status_code != 200:
                    continue

                feed = feedparser.parse(resp.text)

                for entry in feed.entries[:10]:
                    # Parse published date
                    published = None
                    if hasattr(entry, "published_parsed") and entry.published_parsed:
                        published = datetime(
                            *entry.published_parsed[:6], tzinfo=timezone.utc
                        )
                    elif hasattr(entry, "updated_parsed") and entry.updated_parsed:
                        published = datetime(
                            *entry.updated_parsed[:6], tzinfo=timezone.utc
                        )

                    if published and published < cutoff:
                        continue

                    title = entry.get("title", "Untitled")
                    summary = entry.get("summary", entry.get("description", ""))
                    # Strip HTML tags roughly
                    summary = (
                        summary.replace("<p>", "")
                        .replace("</p>", " ")
                        .replace("<br>", " ")
                        .replace("<br/>", " ")
                    )
                    if len(summary) > 300:
                        summary = summary[:300] + "..."

                    # Check for narrative keyword matches
                    text_lower = (title + " " + summary).lower()
                    matched_keywords = [
                        kw
                        for kw in self.NARRATIVE_KEYWORDS
                        if kw.lower() in text_lower
                    ]

                    strength = feed_info["weight"]
                    if matched_keywords:
                        strength = min(strength + len(matched_keywords), 10)

                    signals.append(
                        {
                            "source": self.source_name,
                            "type": "blog_post",
                            "title": f"[{feed_info['name']}] {title}",
                            "description": summary,
                            "data": {
                                "source_name": feed_info["name"],
                                "url": entry.get("link", ""),
                                "published": (
                                    published.isoformat() if published else None
                                ),
                                "matched_keywords": matched_keywords,
                            },
                            "strength": strength,
                            "timestamp": (
                                published.isoformat()
                                if published
                                else datetime.now(timezone.utc).isoformat()
                            ),
                        }
                    )
            except Exception as e:
                print(f"[Social] RSS feed error ({feed_info['name']}): {e}")

        return signals

    async def _collect_ecosystem_news(self, client: httpx.AsyncClient) -> list[dict]:
        """Collect Solana ecosystem news from aggregators."""
        signals = []

        try:
            # CoinGecko Solana ecosystem data (free API)
            resp = await client.get(
                "https://api.coingecko.com/api/v3/search/trending",
                headers={"Accept": "application/json"},
            )
            if resp.status_code == 200:
                data = resp.json()
                coins = data.get("coins", [])

                for coin_wrapper in coins:
                    coin = coin_wrapper.get("item", {})
                    # Check if it's a Solana ecosystem coin
                    platforms = coin.get("platforms", {})
                    if isinstance(platforms, dict) and "solana" in str(
                        platforms
                    ).lower():
                        signals.append(
                            {
                                "source": self.source_name,
                                "type": "trending_mention",
                                "title": f"Trending on CoinGecko: {coin.get('name', '')} ({coin.get('symbol', '')})",
                                "description": f"Solana token {coin.get('name', '')} trending on CoinGecko. Market cap rank: #{coin.get('market_cap_rank', 'N/A')}",
                                "data": {
                                    "name": coin.get("name", ""),
                                    "symbol": coin.get("symbol", ""),
                                    "market_cap_rank": coin.get(
                                        "market_cap_rank"
                                    ),
                                    "slug": coin.get("slug", ""),
                                },
                                "strength": min(
                                    10
                                    - (coin.get("market_cap_rank") or 1000)
                                    / 100,
                                    10,
                                ),
                                "timestamp": datetime.now(
                                    timezone.utc
                                ).isoformat(),
                            }
                        )
        except Exception as e:
            print(f"[Social] CoinGecko error: {e}")

        try:
            # Solana ecosystem overview from CoinGecko
            resp = await client.get(
                "https://api.coingecko.com/api/v3/coins/markets",
                params={
                    "vs_currency": "usd",
                    "category": "solana-ecosystem",
                    "order": "volume_desc",
                    "per_page": 20,
                    "sparkline": "false",
                    "price_change_percentage": "7d",
                },
            )
            if resp.status_code == 200:
                coins = resp.json()
                for coin in coins[:15]:
                    change_7d = coin.get("price_change_percentage_7d_in_currency")
                    if change_7d and abs(change_7d) > 15:
                        direction = "rallying" if change_7d > 0 else "dropping"
                        signals.append(
                            {
                                "source": self.source_name,
                                "type": "market_movement",
                                "title": f"{coin.get('name', '')} {direction}: {change_7d:+.1f}% weekly",
                                "description": f"Solana ecosystem token {coin.get('name', '')} ({coin.get('symbol', '').upper()}) is {direction} with {change_7d:+.1f}% 7d change. Current price: ${coin.get('current_price', 0):,.4f}",
                                "data": {
                                    "name": coin.get("name", ""),
                                    "symbol": coin.get("symbol", ""),
                                    "price": coin.get("current_price"),
                                    "change_7d": change_7d,
                                    "volume_24h": coin.get("total_volume"),
                                    "market_cap": coin.get("market_cap"),
                                },
                                "strength": min(abs(change_7d) / 10, 10),
                                "timestamp": datetime.now(
                                    timezone.utc
                                ).isoformat(),
                            }
                        )
        except Exception as e:
            print(f"[Social] CoinGecko markets error: {e}")

        return signals

    async def _collect_solana_beach_data(
        self, client: httpx.AsyncClient
    ) -> list[dict]:
        """Collect Solana ecosystem statistics from public endpoints."""
        signals = []

        try:
            # Solana supply info
            resp = await client.post(
                Config.SOLANA_RPC_URL,
                json={"jsonrpc": "2.0", "id": 1, "method": "getSupply"},
            )
            if resp.status_code == 200:
                data = resp.json()
                supply = data.get("result", {}).get("value", {})
                total = supply.get("total", 0) / 1e9
                circulating = supply.get("circulating", 0) / 1e9

                signals.append(
                    {
                        "source": self.source_name,
                        "type": "supply_data",
                        "title": f"SOL Supply: {circulating:,.0f}M circulating of {total:,.0f}M total",
                        "description": f"Current SOL supply stats - Circulating: {circulating:,.0f}M, Total: {total:,.0f}M",
                        "data": {
                            "total_supply": total,
                            "circulating_supply": circulating,
                        },
                        "strength": 3,
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                    }
                )
        except Exception as e:
            print(f"[Social] Supply data error: {e}")

        return signals
