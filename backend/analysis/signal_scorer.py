"""
Signal Scorer & Ranker
Scores and ranks raw signals by recency, source authority,
cross-source corroboration, and novelty.
"""

from datetime import datetime, timezone
from typing import Any
from config import Config


class SignalScorer:
    """Scores and ranks collected signals for narrative detection."""

    # Source authority weights (1-10)
    SOURCE_WEIGHTS = {
        "solana_onchain": 9,
        "github": 7,
        "social": 6,
    }

    # Signal type importance multipliers
    TYPE_MULTIPLIERS = {
        "trending_token": 1.2,
        "defi_activity": 1.3,
        "new_program": 1.5,
        "network_stats": 0.8,
        "trending_repo": 1.4,
        "new_repo": 1.1,
        "active_development": 1.0,
        "org_activity": 1.2,
        "ecosystem_growth": 1.0,
        "blog_post": 1.3,
        "trending_mention": 1.1,
        "market_movement": 1.2,
        "supply_data": 0.5,
    }

    def score_and_rank(self, signals: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Score all signals and return ranked list."""
        scored = []

        for signal in signals:
            score = self._compute_score(signal)
            signal["computed_score"] = round(score, 2)
            scored.append(signal)

        # Sort by score descending
        scored.sort(key=lambda x: x["computed_score"], reverse=True)

        return scored

    def _compute_score(self, signal: dict) -> float:
        """Compute composite score for a signal."""
        base_strength = signal.get("strength", 5)
        source = signal.get("source", "")
        signal_type = signal.get("type", "")

        # 1. Source authority weight
        authority = self.SOURCE_WEIGHTS.get(source, 5)

        # 2. Type multiplier
        type_mult = self.TYPE_MULTIPLIERS.get(signal_type, 1.0)

        # 3. Recency decay
        recency = self._recency_factor(signal.get("timestamp"))

        # 4. Keyword richness (signals with more narrative keywords score higher)
        keyword_bonus = 0
        data = signal.get("data", {})
        matched = data.get("matched_keywords", [])
        if matched:
            keyword_bonus = min(len(matched) * 0.5, 3)

        # Composite score
        score = (base_strength * 0.4 + authority * 0.3) * type_mult * recency + keyword_bonus

        return max(0, min(score, 15))

    def _recency_factor(self, timestamp: str | None) -> float:
        """Exponential decay based on age of signal."""
        if not timestamp:
            return 0.8

        try:
            signal_time = datetime.fromisoformat(timestamp)
            if signal_time.tzinfo is None:
                signal_time = signal_time.replace(tzinfo=timezone.utc)

            age_hours = (
                datetime.now(timezone.utc) - signal_time
            ).total_seconds() / 3600

            # Half-life of 72 hours (3 days)
            decay = 0.5 ** (age_hours / 72)
            return max(0.3, decay)  # Floor at 0.3
        except (ValueError, TypeError):
            return 0.8

    def deduplicate(self, signals: list[dict]) -> list[dict]:
        """Remove near-duplicate signals based on title similarity."""
        seen_titles = set()
        unique = []

        for signal in signals:
            title_key = signal.get("title", "").lower().strip()
            # Simple dedup by exact title match
            if title_key not in seen_titles:
                seen_titles.add(title_key)
                unique.append(signal)

        return unique

    def group_by_source(
        self, signals: list[dict]
    ) -> dict[str, list[dict]]:
        """Group signals by their source for analysis."""
        groups: dict[str, list[dict]] = {}
        for signal in signals:
            source = signal.get("source", "unknown")
            if source not in groups:
                groups[source] = []
            groups[source].append(signal)
        return groups
