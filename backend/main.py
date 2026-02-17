"""
Solana Narrative Detection API
FastAPI server that orchestrates data collection, analysis, and serves
detected narratives through REST endpoints.
"""

import asyncio
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config import Config
from collectors.solana_onchain import SolanaOnChainCollector
from collectors.github_activity import GitHubActivityCollector
from collectors.social_signals import SocialSignalCollector
from analysis.signal_scorer import SignalScorer
from analysis.narrative_engine import NarrativeEngine


# --- Data Store (file-based for simplicity) ---

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)

SIGNALS_FILE = DATA_DIR / "signals.json"
NARRATIVES_FILE = DATA_DIR / "narratives.json"
METADATA_FILE = DATA_DIR / "metadata.json"


def load_json(path: Path) -> dict | list:
    if path.exists():
        with open(path) as f:
            return json.load(f)
    return {} if "metadata" in str(path) else []


def save_json(path: Path, data: dict | list):
    with open(path, "w") as f:
        json.dump(data, f, indent=2, default=str)


# --- Lifespan ---

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Run initial data collection if no cached data exists."""
    if not NARRATIVES_FILE.exists():
        print("[Startup] No cached data found. Running initial collection...")
        try:
            await run_pipeline()
        except Exception as e:
            print(f"[Startup] Initial collection failed: {e}")
    yield
    print("[Shutdown] Server shutting down.")


# --- App ---

app = FastAPI(
    title="Solana Narrative Radar",
    description="AI-powered detection of emerging narratives in the Solana ecosystem",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Pipeline ---

async def run_pipeline():
    """Full data collection + analysis pipeline."""
    print("[Pipeline] Starting data collection...")

    # 1. Collect signals from all sources
    onchain = SolanaOnChainCollector()
    github = GitHubActivityCollector()
    social = SocialSignalCollector()

    results = await asyncio.gather(
        onchain.collect(),
        github.collect(),
        social.collect(),
        return_exceptions=True,
    )

    all_signals = []
    source_stats = {}

    for i, (name, result) in enumerate(
        zip(["onchain", "github", "social"], results)
    ):
        if isinstance(result, Exception):
            print(f"[Pipeline] {name} collector failed: {result}")
            source_stats[name] = {"status": "error", "count": 0, "error": str(result)}
        else:
            all_signals.extend(result)
            source_stats[name] = {"status": "ok", "count": len(result)}
            print(f"[Pipeline] {name}: collected {len(result)} signals")

    # 2. Score and rank signals
    scorer = SignalScorer()
    deduplicated = scorer.deduplicate(all_signals)
    scored = scorer.score_and_rank(deduplicated)

    print(f"[Pipeline] Scored {len(scored)} signals (deduplicated from {len(all_signals)})")

    # Save signals
    save_json(SIGNALS_FILE, scored)

    # 3. Detect narratives with LLM
    engine = NarrativeEngine()
    narratives = await engine.detect_narratives(scored)

    print(f"[Pipeline] Detected {len(narratives)} narratives")

    # Save narratives
    save_json(NARRATIVES_FILE, narratives)

    # 4. Save metadata
    metadata = {
        "last_refresh": datetime.now(timezone.utc).isoformat(),
        "signals_collected": len(all_signals),
        "signals_scored": len(scored),
        "narratives_detected": len(narratives),
        "source_stats": source_stats,
        "data_sources": {
            "onchain": {
                "name": "Solana On-Chain Data",
                "description": "Transaction volume, DeFi TVL changes, trending tokens, new program deployments",
                "apis": ["DexScreener", "DeFiLlama", "Solana RPC"],
            },
            "github": {
                "name": "Developer Activity",
                "description": "Trending repos, new Solana projects, commit velocity, core org updates",
                "apis": ["GitHub Search API", "GitHub Repos API"],
            },
            "social": {
                "name": "Social & Community",
                "description": "Ecosystem blog posts, market movements, trending tokens, community discussions",
                "apis": [
                    "CoinGecko",
                    "Solana Blog RSS",
                    "Helius Blog RSS",
                    "Jito Blog RSS",
                ],
            },
        },
        "methodology": {
            "signal_scoring": "Signals are scored using a composite formula: (base_strength × 0.4 + source_authority × 0.3) × type_multiplier × recency_decay + keyword_bonus. Recency uses exponential decay with a 72-hour half-life.",
            "narrative_detection": "Scored signals are fed to an LLM (GPT-4o or Claude) which clusters related signals into thematic narratives, ranks them by strength and momentum, and generates actionable build ideas.",
            "refresh_frequency": "Data is refreshed on demand or fortnightly. Each refresh collects fresh data from all sources and re-runs the analysis pipeline.",
        },
    }
    save_json(METADATA_FILE, metadata)

    return metadata


# --- API Endpoints ---


@app.get("/")
async def root():
    return {
        "name": "Solana Narrative Radar",
        "version": "1.0.0",
        "description": "AI-powered detection of emerging narratives in the Solana ecosystem",
        "endpoints": {
            "narratives": "/api/narratives",
            "signals": "/api/signals",
            "metadata": "/api/metadata",
            "refresh": "POST /api/refresh",
            "health": "/api/health",
        },
    }


@app.get("/api/health")
async def health():
    return {"status": "ok", "timestamp": datetime.now(timezone.utc).isoformat()}


@app.get("/api/narratives")
async def get_narratives():
    """Get detected narratives with build ideas."""
    narratives = load_json(NARRATIVES_FILE)
    if not narratives:
        raise HTTPException(
            status_code=404,
            detail="No narratives found. Trigger a refresh first: POST /api/refresh",
        )
    return {"narratives": narratives, "count": len(narratives)}


@app.get("/api/signals")
async def get_signals(source: str | None = None, limit: int = 50):
    """Get raw scored signals."""
    signals = load_json(SIGNALS_FILE)
    if source:
        signals = [s for s in signals if s.get("source") == source]
    return {
        "signals": signals[:limit],
        "total": len(signals),
        "sources": list({s.get("source") for s in signals}),
    }


@app.get("/api/metadata")
async def get_metadata():
    """Get data sources, methodology, and refresh info."""
    metadata = load_json(METADATA_FILE)
    if not metadata:
        return {
            "last_refresh": None,
            "message": "No data yet. Trigger a refresh: POST /api/refresh",
        }
    return metadata


@app.post("/api/refresh")
async def refresh():
    """Trigger a fresh data collection + analysis run."""
    try:
        metadata = await run_pipeline()
        return {
            "status": "ok",
            "message": "Pipeline completed successfully",
            "metadata": metadata,
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Pipeline failed: {str(e)}",
        )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=Config.PORT,
        reload=True,
    )
