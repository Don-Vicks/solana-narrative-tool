import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # LLM
    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

    # Data Sources
    HELIUS_API_KEY = os.getenv("HELIUS_API_KEY", "")
    GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")

    # Superteam
    SUPERTEAM_AGENT_API_KEY = os.getenv("SUPERTEAM_AGENT_API_KEY", "")
    SUPERTEAM_AGENT_ID = os.getenv("SUPERTEAM_AGENT_ID", "")

    # Server
    PORT = int(os.getenv("PORT", "8000"))
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")

    # Solana RPC
    SOLANA_RPC_URL = os.getenv(
        "SOLANA_RPC_URL",
        f"https://mainnet.helius-rpc.com/?api-key={HELIUS_API_KEY}"
        if HELIUS_API_KEY
        else "https://api.mainnet-beta.solana.com",
    )

    # Analysis settings
    FORTNIGHT_DAYS = 14
    MAX_NARRATIVES = 8
    IDEAS_PER_NARRATIVE = 5
