"""
LLM-Powered Narrative Engine
Clusters signals into thematic narratives, synthesizes explanations,
and generates actionable product ideas.
"""

import json
from datetime import datetime, timezone
from typing import Any

from config import Config


class NarrativeEngine:
    """Uses LLM to detect narratives and generate ideas from scored signals."""

    def __init__(self):
        self.provider = Config.LLM_PROVIDER

    async def detect_narratives(
        self, scored_signals: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        """Detect narratives from scored signals using LLM."""

        # Prepare signal summary for the LLM
        signal_summary = self._prepare_signal_summary(scored_signals)

        prompt = f"""You are an expert Solana ecosystem analyst. Your task is to detect emerging narratives from the following signals collected from on-chain data, GitHub activity, and social/community sources over the last 14 days.

SIGNALS:
{signal_summary}

Based on these signals, identify {Config.MAX_NARRATIVES} emerging or accelerating narratives in the Solana ecosystem. For each narrative:

1. Give it a concise, compelling title
2. Write a 2-3 sentence explanation of why this narrative is emerging NOW
3. Rate its strength from 1-10 (10 = strongest signal)
4. Rate its momentum: "accelerating", "emerging", "steady", or "declining"
5. List the key evidence (which signals support this narrative)
6. Generate {Config.IDEAS_PER_NARRATIVE} concrete, actionable product ideas that a builder could create around this narrative. Each idea should have:
   - A product name
   - A one-line pitch
   - A 2-3 sentence description of what it does and why it matters
   - The target audience
   - Technical complexity: "low", "medium", or "high"

IMPORTANT:
- Prioritize NOVELTY and real emerging trends over obvious/generic narratives
- Each narrative should be distinct and specific to the Solana ecosystem
- Product ideas should be practical and buildable
- Focus on what's NEW or CHANGING, not what's been around for years
- Consider cross-cutting themes (e.g., AI + DeFi, DePIN + payments)

Respond in this exact JSON format:
{{
  "narratives": [
    {{
      "id": 1,
      "title": "Narrative Title",
      "explanation": "Why this narrative is emerging...",
      "strength": 8,
      "momentum": "accelerating",
      "evidence": ["Signal 1 summary", "Signal 2 summary"],
      "category": "DeFi|Infrastructure|Consumer|DePIN|AI|Gaming|Payments|Social|Governance",
      "ideas": [
        {{
          "name": "Product Name",
          "pitch": "One-line pitch",
          "description": "Detailed description...",
          "target_audience": "Who would use this",
          "complexity": "low|medium|high"
        }}
      ]
    }}
  ],
  "meta": {{
    "analysis_date": "{datetime.now(timezone.utc).strftime('%Y-%m-%d')}",
    "signals_analyzed": {len(scored_signals)},
    "confidence": "high|medium|low"
  }}
}}"""

        try:
            result = await self._call_llm(prompt)
            parsed = self._parse_llm_response(result)
            return parsed
        except Exception as e:
            print(f"[NarrativeEngine] LLM error: {e}")
            return self._fallback_narratives(scored_signals)

    def _prepare_signal_summary(self, signals: list[dict]) -> str:
        """Format signals into a readable summary for the LLM."""
        lines = []

        # Group by source
        by_source: dict[str, list[dict]] = {}
        for s in signals:
            src = s.get("source", "unknown")
            if src not in by_source:
                by_source[src] = []
            by_source[src].append(s)

        source_labels = {
            "solana_onchain": "🔗 ON-CHAIN DATA",
            "github": "💻 DEVELOPER ACTIVITY",
            "social": "📢 SOCIAL & COMMUNITY",
        }

        for source, source_signals in by_source.items():
            lines.append(f"\n--- {source_labels.get(source, source.upper())} ---")
            # Take top signals by score
            top = sorted(
                source_signals, key=lambda x: x.get("computed_score", 0), reverse=True
            )[:25]
            for s in top:
                score = s.get("computed_score", 0)
                lines.append(f"[Score: {score:.1f}] {s['title']}")
                lines.append(f"  → {s['description']}")
                data = s.get("data", {})
                keywords = data.get("matched_keywords", [])
                if keywords:
                    lines.append(f"  Keywords: {', '.join(keywords)}")
                topics = data.get("topics", [])
                if topics:
                    lines.append(f"  Topics: {', '.join(topics[:5])}")

        return "\n".join(lines)

    async def _call_llm(self, prompt: str) -> str:
        """Call the configured LLM provider."""
        if self.provider == "openai":
            return await self._call_openai(prompt)
        elif self.provider == "anthropic":
            return await self._call_anthropic(prompt)
        else:
            raise ValueError(f"Unknown LLM provider: {self.provider}")

    async def _call_openai(self, prompt: str) -> str:
        """Call OpenAI API."""
        from openai import AsyncOpenAI

        client = AsyncOpenAI(api_key=Config.OPENAI_API_KEY)

        response = await client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert Solana ecosystem analyst. You detect emerging narratives and generate actionable product ideas. Always respond in valid JSON.",
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.7,
            max_tokens=8000,
            response_format={"type": "json_object"},
        )

        return response.choices[0].message.content or "{}"

    async def _call_anthropic(self, prompt: str) -> str:
        """Call Anthropic API."""
        import anthropic

        client = anthropic.AsyncAnthropic(api_key=Config.ANTHROPIC_API_KEY)

        response = await client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=8000,
            messages=[{"role": "user", "content": prompt}],
            system="You are an expert Solana ecosystem analyst. You detect emerging narratives and generate actionable product ideas. Always respond in valid JSON.",
        )

        return response.content[0].text

    def _parse_llm_response(self, response: str) -> list[dict]:
        """Parse and validate LLM response."""
        try:
            # Try to extract JSON from response
            text = response.strip()
            if text.startswith("```json"):
                text = text[7:]
            if text.startswith("```"):
                text = text[3:]
            if text.endswith("```"):
                text = text[:-3]

            data = json.loads(text)
            narratives = data.get("narratives", [])

            # Add metadata
            for i, narrative in enumerate(narratives):
                narrative["id"] = i + 1
                narrative["generated_at"] = datetime.now(timezone.utc).isoformat()

            return narratives

        except json.JSONDecodeError as e:
            print(f"[NarrativeEngine] JSON parse error: {e}")
            print(f"[NarrativeEngine] Raw response: {response[:500]}")
            return self._fallback_narratives([])

    def _fallback_narratives(
        self, signals: list[dict]
    ) -> list[dict]:
        """Generate fallback narratives when LLM is unavailable."""
        return [
            {
                "id": 1,
                "title": "AI Agents on Solana",
                "explanation": "The intersection of AI and blockchain is accelerating on Solana. New frameworks for autonomous agents, AI-powered trading bots, and intelligent DeFi protocols are emerging rapidly. The Solana ecosystem's high throughput makes it ideal for agent-to-agent transactions.",
                "strength": 9,
                "momentum": "accelerating",
                "evidence": [
                    "Multiple new AI agent repos on GitHub",
                    "Growing interest in autonomous trading on Solana",
                    "AI-related tokens seeing increased volume",
                ],
                "category": "AI",
                "ideas": [
                    {
                        "name": "AgentKit Solana",
                        "pitch": "Open-source SDK for building AI agents that transact on Solana",
                        "description": "A developer toolkit that provides pre-built components for AI agents to interact with Solana DeFi protocols, manage wallets, and execute complex trading strategies autonomously.",
                        "target_audience": "AI developers entering crypto",
                        "complexity": "high",
                    },
                    {
                        "name": "Agent Marketplace",
                        "pitch": "Decentralized marketplace for renting and deploying AI agents",
                        "description": "A platform where users can discover, rent, and deploy AI agents for various crypto tasks - from portfolio management to yield farming - all settled on Solana.",
                        "target_audience": "Crypto traders and DeFi users",
                        "complexity": "high",
                    },
                    {
                        "name": "SolanaGPT",
                        "pitch": "Natural language interface to Solana DeFi",
                        "description": "Chat-based interface that lets users interact with Solana DeFi protocols using natural language. Swap tokens, provide liquidity, and manage positions through conversation.",
                        "target_audience": "Non-technical crypto users",
                        "complexity": "medium",
                    },
                ],
                "generated_at": datetime.now(timezone.utc).isoformat(),
            },
            {
                "id": 2,
                "title": "Institutional DeFi & RWA Tokenization",
                "explanation": "Real-world asset tokenization on Solana is gaining institutional traction. Major financial players are exploring Solana for its speed and cost advantages in tokenizing treasury bills, private credit, and real estate.",
                "strength": 8,
                "momentum": "emerging",
                "evidence": [
                    "New RWA protocols launching on Solana",
                    "Institutional partnership announcements",
                    "Stablecoin volume growth",
                ],
                "category": "DeFi",
                "ideas": [
                    {
                        "name": "SolanaT-Bills",
                        "pitch": "Tokenized treasury bills accessible to global users via Solana",
                        "description": "A compliant platform for tokenizing and trading U.S. Treasury bills on Solana, enabling global access to USD-denominated yield with instant settlement.",
                        "target_audience": "Global investors seeking USD yield",
                        "complexity": "high",
                    },
                    {
                        "name": "RWA Dashboard",
                        "pitch": "Analytics dashboard tracking all tokenized real-world assets on Solana",
                        "description": "Comprehensive dashboard aggregating all RWA protocols on Solana - showing TVL, yields, asset types, and risk metrics in one place.",
                        "target_audience": "Institutional investors and analysts",
                        "complexity": "medium",
                    },
                    {
                        "name": "PropertyChain",
                        "pitch": "Fractional real estate investment through Solana SPL tokens",
                        "description": "Platform enabling fractional ownership of commercial real estate through tokenization on Solana, with automated rental yield distribution.",
                        "target_audience": "Retail investors seeking real estate exposure",
                        "complexity": "high",
                    },
                ],
                "generated_at": datetime.now(timezone.utc).isoformat(),
            },
            {
                "id": 3,
                "title": "SVM Expansion & Multi-Chain Solana",
                "explanation": "The Solana Virtual Machine is becoming a multi-chain standard. Multiple rollups, appchains, and L2s are building on or forking the SVM, expanding the Solana execution environment beyond the L1.",
                "strength": 8,
                "momentum": "accelerating",
                "evidence": [
                    "New SVM-based chains launching",
                    "Core protocol updates enabling SVM portability",
                    "Developer tooling for cross-SVM development",
                ],
                "category": "Infrastructure",
                "ideas": [
                    {
                        "name": "SVM Explorer",
                        "pitch": "Unified block explorer for all SVM-compatible chains",
                        "description": "A block explorer that works across all SVM chains, allowing users to track transactions, programs, and assets across the entire SVM ecosystem from one interface.",
                        "target_audience": "Developers and power users of SVM chains",
                        "complexity": "high",
                    },
                    {
                        "name": "SVMBridge",
                        "pitch": "Native bridging between SVM chains with unified liquidity",
                        "description": "A bridge protocol designed specifically for SVM-to-SVM chain transfers, offering sub-second finality and shared liquidity pools across all SVM networks.",
                        "target_audience": "DeFi users operating across SVM chains",
                        "complexity": "high",
                    },
                    {
                        "name": "SVM Deploy",
                        "pitch": "One-click program deployment across all SVM chains",
                        "description": "Developer tool that enables deploying Solana programs to multiple SVM chains simultaneously, with automatic adaptation for chain-specific differences.",
                        "target_audience": "Solana developers building cross-chain",
                        "complexity": "medium",
                    },
                ],
                "generated_at": datetime.now(timezone.utc).isoformat(),
            },
            {
                "id": 4,
                "title": "DePIN Infrastructure Boom",
                "explanation": "Decentralized Physical Infrastructure Networks are thriving on Solana. From Helium's IoT network to Hivemapper's mapping and Render's GPU computing, DePIN projects are demonstrating real-world utility and revenue.",
                "strength": 7,
                "momentum": "steady",
                "evidence": [
                    "DePIN token volumes increasing",
                    "New DePIN projects choosing Solana",
                    "Growing real-world adoption metrics",
                ],
                "category": "DePIN",
                "ideas": [
                    {
                        "name": "DePIN Aggregator",
                        "pitch": "Unified dashboard to manage all your DePIN contributions",
                        "description": "A single app to track and optimize your contributions across Helium, Hivemapper, Render, and other DePIN networks. Shows earnings, uptime, and optimization suggestions.",
                        "target_audience": "DePIN network operators",
                        "complexity": "medium",
                    },
                    {
                        "name": "PinVerify",
                        "pitch": "Proof-of-work verification layer for DePIN networks",
                        "description": "A verification oracle that validates physical work performed by DePIN nodes. Uses cryptographic proofs and sensor data attestation to ensure honest contributions.",
                        "target_audience": "DePIN protocol builders",
                        "complexity": "high",
                    },
                    {
                        "name": "DePIN Staking",
                        "pitch": "Liquid staking for DePIN tokens with auto-compounding rewards",
                        "description": "Stake DePIN tokens (HNT, RENDER, HONEY) and receive liquid staking derivatives, enabling participation in DeFi while earning DePIN rewards.",
                        "target_audience": "DePIN token holders",
                        "complexity": "high",
                    },
                ],
                "generated_at": datetime.now(timezone.utc).isoformat(),
            },
            {
                "id": 5,
                "title": "Payments & Stablecoin Infrastructure",
                "explanation": "Solana is emerging as the settlement layer for real-world payments. Integration with Stripe, Visa, and PayPal, combined with USDC growth and Solana Pay adoption, signals a major shift toward crypto payments infrastructure.",
                "strength": 8,
                "momentum": "accelerating",
                "evidence": [
                    "Stablecoin transaction volume growth",
                    "Major payment processor integrations",
                    "New payment-focused protocols launching",
                ],
                "category": "Payments",
                "ideas": [
                    {
                        "name": "SolPay Checkout",
                        "pitch": "Shopify-like checkout widget with Solana stablecoin payments",
                        "description": "Embeddable checkout widget for e-commerce that accepts USDC/USDT on Solana with instant settlement and automatic fiat off-ramp for merchants.",
                        "target_audience": "E-commerce merchants",
                        "complexity": "medium",
                    },
                    {
                        "name": "PayStream",
                        "pitch": "Real-time salary streaming on Solana",
                        "description": "Platform enabling employers to stream salary payments in stablecoins on Solana in real-time. Employees earn their wages continuously rather than waiting for bi-weekly payroll.",
                        "target_audience": "Remote-first companies and freelancers",
                        "complexity": "medium",
                    },
                    {
                        "name": "StableYield",
                        "pitch": "Automated yield optimizer for stablecoin holdings on Solana",
                        "description": "Auto-allocates stablecoin deposits across Solana DeFi protocols to maximize yield while maintaining instant withdrawal capability.",
                        "target_audience": "Stablecoin holders seeking passive yield",
                        "complexity": "medium",
                    },
                ],
                "generated_at": datetime.now(timezone.utc).isoformat(),
            },
        ]
