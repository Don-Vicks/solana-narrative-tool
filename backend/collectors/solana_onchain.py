"""
Solana On-Chain Data Collector
Gathers signals from Solana mainnet: program deployments, DeFi activity,
token trends, and transaction volume via Helius and public APIs.
"""

import httpx
import asyncio
from datetime import datetime, timedelta, timezone
from typing import Any
from config import Config


class SolanaOnChainCollector:
    """Collects on-chain signals from the Solana blockchain."""

    def __init__(self):
        self.helius_api_key = Config.HELIUS_API_KEY
        self.rpc_url = Config.SOLANA_RPC_URL
        self.source_name = "solana_onchain"

    async def collect(self) -> list[dict[str, Any]]:
        """Collect all on-chain signals."""
        signals = []

        async with httpx.AsyncClient(timeout=30.0) as client:
            results = await asyncio.gather(
                self._get_trending_tokens(client),
                self._get_defi_activity(client),
                self._get_network_stats(client),
                self._get_new_programs(client),
                return_exceptions=True,
            )

            for result in results:
                if isinstance(result, Exception):
                    print(f"[SolanaOnChain] Error: {result}")
                    continue
                signals.extend(result)

        return signals

    async def _get_trending_tokens(self, client: httpx.AsyncClient) -> list[dict]:
        """Get trending tokens from Birdeye/Jupiter aggregated data."""
        signals = []

        try:
            # Use DexScreener public API for trending Solana tokens
            resp = await client.get(
                "https://api.dexscreener.com/latest/dex/search?q=solana",
                headers={"Accept": "application/json"},
            )
            if resp.status_code == 200:
                data = resp.json()
                pairs = data.get("pairs", [])[:20]

                for pair in pairs:
                    if pair.get("chainId") != "solana":
                        continue
                    volume_24h = float(pair.get("volume", {}).get("h24", 0) or 0)
                    price_change = float(
                        pair.get("priceChange", {}).get("h24", 0) or 0
                    )

                    if volume_24h > 100_000:
                        signals.append(
                            {
                                "source": self.source_name,
                                "type": "trending_token",
                                "title": f"High-volume token: {pair.get('baseToken', {}).get('symbol', 'Unknown')}",
                                "description": f"Token {pair.get('baseToken', {}).get('name', '')} showing ${volume_24h:,.0f} 24h volume with {price_change:+.1f}% price change on {pair.get('dexId', 'unknown')} DEX",
                                "data": {
                                    "symbol": pair.get("baseToken", {}).get(
                                        "symbol", ""
                                    ),
                                    "name": pair.get("baseToken", {}).get("name", ""),
                                    "volume_24h": volume_24h,
                                    "price_change_24h": price_change,
                                    "dex": pair.get("dexId", ""),
                                    "pair_address": pair.get("pairAddress", ""),
                                    "url": pair.get("url", ""),
                                },
                                "strength": min(volume_24h / 1_000_000, 10),
                                "timestamp": datetime.now(timezone.utc).isoformat(),
                            }
                        )
        except Exception as e:
            print(f"[SolanaOnChain] Trending tokens error: {e}")

        return signals

    async def _get_defi_activity(self, client: httpx.AsyncClient) -> list[dict]:
        """Get DeFi protocol activity on Solana."""
        signals = []

        try:
            # DeFiLlama TVL data for Solana protocols
            resp = await client.get(
                "https://api.llama.fi/protocols",
                headers={"Accept": "application/json"},
            )
            if resp.status_code == 200:
                protocols = resp.json()
                solana_protocols = [
                    p
                    for p in protocols
                    if "Solana" in (p.get("chains") or [])
                    and (p.get("tvl") or 0) > 1_000_000
                ]

                # Sort by TVL change to find growing protocols
                for proto in sorted(
                    solana_protocols,
                    key=lambda x: x.get("change_7d") or 0,
                    reverse=True,
                )[:15]:
                    tvl = proto.get("tvl", 0)
                    change_7d = proto.get("change_7d") or 0
                    change_1d = proto.get("change_1d") or 0
                    category = proto.get("category", "Unknown")

                    if abs(change_7d) > 5:  # >5% change in 7 days
                        direction = "surging" if change_7d > 0 else "declining"
                        signals.append(
                            {
                                "source": self.source_name,
                                "type": "defi_activity",
                                "title": f"DeFi {direction}: {proto.get('name', 'Unknown')} ({category})",
                                "description": f"{proto.get('name', '')} TVL ${tvl / 1e6:.1f}M, {change_7d:+.1f}% weekly, {change_1d:+.1f}% daily. Category: {category}",
                                "data": {
                                    "protocol": proto.get("name", ""),
                                    "category": category,
                                    "tvl": tvl,
                                    "change_7d": change_7d,
                                    "change_1d": change_1d,
                                    "slug": proto.get("slug", ""),
                                    "url": proto.get("url", ""),
                                },
                                "strength": min(abs(change_7d) / 10, 10),
                                "timestamp": datetime.now(timezone.utc).isoformat(),
                            }
                        )
        except Exception as e:
            print(f"[SolanaOnChain] DeFi activity error: {e}")

        return signals

    async def _get_network_stats(self, client: httpx.AsyncClient) -> list[dict]:
        """Get Solana network-level statistics."""
        signals = []

        try:
            # Get TPS and performance data via Solana public RPC
            resp = await client.post(
                self.rpc_url,
                json={
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "getRecentPerformanceSamples",
                    "params": [10],
                },
            )
            if resp.status_code == 200:
                data = resp.json()
                samples = data.get("result", [])
                if samples:
                    avg_tps = sum(
                        s.get("numTransactions", 0) / max(s.get("samplePeriodSecs", 1), 1)
                        for s in samples
                    ) / len(samples)

                    signals.append(
                        {
                            "source": self.source_name,
                            "type": "network_stats",
                            "title": f"Solana Network TPS: {avg_tps:,.0f}",
                            "description": f"Current average TPS across recent samples: {avg_tps:,.0f} transactions/second",
                            "data": {"avg_tps": avg_tps, "samples": len(samples)},
                            "strength": min(avg_tps / 5000, 10),
                            "timestamp": datetime.now(timezone.utc).isoformat(),
                        }
                    )
        except Exception as e:
            print(f"[SolanaOnChain] Network stats error: {e}")

        try:
            # Get epoch info
            resp = await client.post(
                self.rpc_url,
                json={"jsonrpc": "2.0", "id": 1, "method": "getEpochInfo"},
            )
            if resp.status_code == 200:
                data = resp.json()
                epoch = data.get("result", {})
                if epoch:
                    slot_index = epoch.get("slotIndex", 0)
                    slots_in_epoch = epoch.get("slotsInEpoch", 1)
                    progress = (slot_index / slots_in_epoch) * 100

                    signals.append(
                        {
                            "source": self.source_name,
                            "type": "network_stats",
                            "title": f"Epoch {epoch.get('epoch', '?')}: {progress:.1f}% complete",
                            "description": f"Current epoch {epoch.get('epoch', '?')} is {progress:.1f}% complete. Absolute slot: {epoch.get('absoluteSlot', 0):,}",
                            "data": {
                                "epoch": epoch.get("epoch"),
                                "progress": progress,
                                "absolute_slot": epoch.get("absoluteSlot"),
                            },
                            "strength": 3,
                            "timestamp": datetime.now(timezone.utc).isoformat(),
                        }
                    )
        except Exception as e:
            print(f"[SolanaOnChain] Epoch info error: {e}")

        return signals

    async def _get_new_programs(self, client: httpx.AsyncClient) -> list[dict]:
        """Get recently deployed / trending programs on Solana."""
        signals = []

        try:
            # Use DeFiLlama to find recently launched Solana projects
            resp = await client.get(
                "https://api.llama.fi/protocols",
                headers={"Accept": "application/json"},
            )
            if resp.status_code == 200:
                protocols = resp.json()
                cutoff = datetime.now(timezone.utc) - timedelta(days=Config.FORTNIGHT_DAYS)

                for proto in protocols:
                    if "Solana" not in (proto.get("chains") or []):
                        continue
                    # Check if recently listed (proxy for new programs)
                    listed_at = proto.get("listedAt")
                    if listed_at:
                        listed_date = datetime.fromtimestamp(
                            listed_at, tz=timezone.utc
                        )
                        if listed_date > cutoff:
                            signals.append(
                                {
                                    "source": self.source_name,
                                    "type": "new_program",
                                    "title": f"New protocol: {proto.get('name', 'Unknown')}",
                                    "description": f"Recently launched Solana protocol: {proto.get('name', '')} ({proto.get('category', 'Unknown')}). TVL: ${(proto.get('tvl') or 0) / 1e6:.2f}M",
                                    "data": {
                                        "name": proto.get("name", ""),
                                        "category": proto.get("category", ""),
                                        "tvl": proto.get("tvl", 0),
                                        "listed_at": listed_date.isoformat(),
                                        "url": proto.get("url", ""),
                                    },
                                    "strength": min(
                                        (proto.get("tvl") or 0) / 500_000, 10
                                    ),
                                    "timestamp": datetime.now(
                                        timezone.utc
                                    ).isoformat(),
                                }
                            )
        except Exception as e:
            print(f"[SolanaOnChain] New programs error: {e}")

        return signals
