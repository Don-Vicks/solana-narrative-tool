# Solana Narrative Radar 🔱

> AI-powered detection of emerging narratives and actionable build ideas within the Solana ecosystem, refreshed fortnightly.

![Build Status](https://img.shields.io/badge/status-live-brightgreen)
![Solana](https://img.shields.io/badge/ecosystem-Solana-9945FF)
![Agent](https://img.shields.io/badge/type-AI%20Agent-00D4FF)

## 🔍 What It Does

Solana Narrative Radar is an autonomous AI agent that:

1. **Collects signals** from 3 data source categories (on-chain, developer, social)
2. **Scores & ranks** signals by recency, authority, and cross-source corroboration
3. **Detects narratives** using LLM-powered semantic clustering
4. **Generates 3-5 actionable product ideas** per narrative
5. **Presents everything** through a polished web dashboard

The agent runs fortnightly to detect what's _starting to matter_ on Solana — before it's obvious.

---

## 📊 Data Sources

| Source                 | Type            | APIs Used                                                 | What's Collected                                                        |
| ---------------------- | --------------- | --------------------------------------------------------- | ----------------------------------------------------------------------- |
| **Solana On-Chain**    | Blockchain data | DexScreener, DeFiLlama, Solana RPC                        | Trending tokens, DeFi TVL changes, new protocols, network stats         |
| **Developer Activity** | Code signals    | GitHub Search & Repos API                                 | Trending repos, new Solana projects, core org activity, commit velocity |
| **Social & Community** | Ecosystem pulse | CoinGecko, RSS feeds (Solana Blog, Helius, Jito, Phantom) | Blog posts, market movements, trending tokens, ecosystem analysis       |

---

## 🧠 How Signals Are Detected and Ranked

### Signal Scoring Formula

```
score = (base_strength × 0.4 + source_authority × 0.3) × type_multiplier × recency_decay + keyword_bonus
```

- **Source Authority** (1-10): On-chain data (9), GitHub (7), Social (6)
- **Type Multipliers**: New programs (1.5×), trending repos (1.4×), DeFi activity (1.3×), blog posts (1.3×)
- **Recency Decay**: Exponential decay with 72-hour half-life — newer signals score higher
- **Keyword Bonus**: Signals matching narrative keywords (e.g., "token extensions", "DePIN", "AI agent") get +0.5 per match

### Narrative Detection

Scored signals are fed to an LLM (GPT-4o / Claude) which:

1. Clusters semantically related signals into thematic groups
2. Identifies 5-8 emerging narratives
3. Ranks by strength (1-10) and momentum (accelerating/emerging/steady/declining)
4. Generates 3-5 concrete, buildable product ideas per narrative

---

## 🔥 Detected Narratives (Current Fortnight)

_(Generated automatically by the agent. Below are sample narratives — run the tool for live results.)_

### 1. AI Agents on Solana 🤖

**Momentum:** 🚀 Accelerating | **Strength:** 9/10

The intersection of AI and blockchain is accelerating on Solana. Autonomous agents, AI-powered trading bots, and intelligent DeFi protocols are proliferating. Solana's high throughput makes it the ideal chain for agent-to-agent transactions.

**Build Ideas:**

- **AgentKit Solana** — Open-source SDK for AI agents to transact on Solana
- **Agent Marketplace** — Decentralized marketplace for renting AI agents
- **SolanaGPT** — Natural language interface to Solana DeFi

### 2. Institutional DeFi & RWA Tokenization 🏦

**Momentum:** 🌱 Emerging | **Strength:** 8/10

Real-world asset tokenization on Solana is gaining institutional traction. Major financial players are exploring Solana for tokenizing treasury bills, private credit, and real estate.

**Build Ideas:**

- **SolanaT-Bills** — Tokenized treasury bills on Solana
- **RWA Dashboard** — Analytics for all RWA protocols on Solana
- **PropertyChain** — Fractional real estate via SPL tokens

### 3. SVM Expansion & Multi-Chain Solana 🌐

**Momentum:** 🚀 Accelerating | **Strength:** 8/10

The Solana Virtual Machine is becoming a multi-chain standard. Rollups, appchains, and L2s are building on or forking the SVM.

**Build Ideas:**

- **SVM Explorer** — Unified block explorer for all SVM chains
- **SVMBridge** — Native bridging between SVM chains
- **SVM Deploy** — One-click deployment across all SVM chains

### 4. DePIN Infrastructure Boom ⚡

**Momentum:** 📊 Steady | **Strength:** 7/10

DePIN projects like Helium, Hivemapper, and Render demonstrate real-world utility and revenue on Solana.

**Build Ideas:**

- **DePIN Aggregator** — Unified dashboard for all DePIN contributions
- **PinVerify** — Verification oracle for DePIN networks
- **DePIN Staking** — Liquid staking for DePIN tokens

### 5. Payments & Stablecoin Infrastructure 💳

**Momentum:** 🚀 Accelerating | **Strength:** 8/10

Solana is becoming the settlement layer for real-world payments with Stripe, Visa, and PayPal integrations.

**Build Ideas:**

- **SolPay Checkout** — Embeddable checkout with Solana stablecoin payments
- **PayStream** — Real-time salary streaming on Solana
- **StableYield** — Auto-yield optimizer for stablecoin holdings

---

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- An OpenAI or Anthropic API key

### Installation

```bash
# Clone the repo
git clone https://github.com/donvicks/solana-narrative-tool.git
cd solana-narrative-tool

# Backend setup
cd backend
cp .env.example .env
# Edit .env with your API keys
pip install -r requirements.txt

# Frontend setup
cd ../frontend
npm install
```

### Configuration

Edit `backend/.env`:

```env
# Required: Choose one LLM provider
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-your-key-here
# OR
# LLM_PROVIDER=anthropic
# ANTHROPIC_API_KEY=sk-ant-your-key-here

# Optional: Improves on-chain data quality
HELIUS_API_KEY=your-helius-key

# Optional: Increases GitHub rate limits
GITHUB_TOKEN=ghp_your-token
```

### Running Locally

```bash
# Terminal 1: Start backend
cd backend
python main.py
# API runs at http://localhost:8000

# Terminal 2: Start frontend
cd frontend
npm run dev
# Dashboard at http://localhost:5173

# Trigger first data collection
curl -X POST http://localhost:8000/api/refresh
```

### API Endpoints

| Method | Endpoint          | Description                              |
| ------ | ----------------- | ---------------------------------------- |
| `GET`  | `/api/narratives` | Get detected narratives with build ideas |
| `GET`  | `/api/signals`    | Get raw scored signals                   |
| `GET`  | `/api/metadata`   | Get data sources & methodology           |
| `POST` | `/api/refresh`    | Trigger fresh data collection + analysis |
| `GET`  | `/api/health`     | Health check                             |

---

## 🏗 Architecture

```
┌────────────────────────────────────────────┐
│              DATA COLLECTION                │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐   │
│  │ On-Chain  │ │  GitHub  │ │  Social  │    │
│  │DexScreener│ │ Search   │ │CoinGecko │   │
│  │DeFiLlama │ │ Repos    │ │ RSS Feeds│    │
│  │Solana RPC │ │ Orgs     │ │ Markets  │   │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘   │
│       └──────┬──────┴──────┬─────┘          │
├──────────────┼─────────────┼────────────────┤
│        SIGNAL SCORING & RANKING             │
│  Authority × Type × Recency + Keywords      │
├──────────────┼─────────────┼────────────────┤
│         LLM NARRATIVE ENGINE                │
│    Clustering → Synthesis → Idea Gen        │
├──────────────┼─────────────┼────────────────┤
│           REST API (FastAPI)                │
│    /narratives  /signals  /metadata         │
├──────────────┼─────────────┼────────────────┤
│         REACT DASHBOARD (Vite)              │
│   Narrative Cards │ Signal Feed │ Methods   │
└─────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
solana-narrative-tool/
├── backend/
│   ├── main.py                  # FastAPI server & pipeline orchestration
│   ├── config.py                # Environment config
│   ├── requirements.txt         # Python dependencies
│   ├── collectors/
│   │   ├── solana_onchain.py    # On-chain data (DexScreener, DeFiLlama, RPC)
│   │   ├── github_activity.py   # Developer signals (GitHub API)
│   │   └── social_signals.py    # Community signals (CoinGecko, RSS)
│   ├── analysis/
│   │   ├── signal_scorer.py     # Signal scoring & ranking
│   │   └── narrative_engine.py  # LLM narrative detection & idea generation
│   └── data/                    # Cached results (auto-generated)
├── frontend/
│   ├── index.html
│   ├── vite.config.js
│   ├── package.json
│   └── src/
│       ├── App.jsx              # Main app with data fetching
│       ├── main.jsx             # Entry point
│       ├── index.css            # Dark-mode design system
│       └── components/
│           ├── NarrativeCard.jsx # Narrative display with ideas
│           ├── IdeaCard.jsx      # Individual build idea
│           ├── SignalFeed.jsx    # Filterable signal feed
│           └── Methodology.jsx  # Data sources & methodology
└── README.md                    # This file
```

---

## 🏆 Submission Info

- **Bounty:** Superteam — Develop a narrative detection and idea generation tool
- **Agent:** donvicks-narrative-agent
- **Type:** AI Agent (autonomous data collection + LLM analysis)
- **Focus:** Solana ecosystem

---

## License

MIT
