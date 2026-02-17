"""
GitHub Developer Activity Collector
Tracks Solana ecosystem developer activity: trending repos, commit velocity,
new projects, and contributor growth.
"""

import httpx
import asyncio
from datetime import datetime, timedelta, timezone
from typing import Any
from config import Config


class GitHubActivityCollector:
    """Collects developer activity signals from GitHub."""

    def __init__(self):
        self.token = Config.GITHUB_TOKEN
        self.source_name = "github"
        self.headers = {"Accept": "application/vnd.github.v3+json"}
        if self.token:
            self.headers["Authorization"] = f"token {self.token}"

    async def collect(self) -> list[dict[str, Any]]:
        """Collect all GitHub signals."""
        signals = []

        async with httpx.AsyncClient(timeout=30.0) as client:
            results = await asyncio.gather(
                self._get_trending_repos(client),
                self._get_new_solana_repos(client),
                self._get_active_repos(client),
                self._get_solana_org_activity(client),
                return_exceptions=True,
            )

            for result in results:
                if isinstance(result, Exception):
                    print(f"[GitHub] Error: {result}")
                    continue
                signals.extend(result)

        return signals

    async def _get_trending_repos(self, client: httpx.AsyncClient) -> list[dict]:
        """Find trending Solana repos by recent star growth."""
        signals = []

        since = (
            datetime.now(timezone.utc) - timedelta(days=Config.FORTNIGHT_DAYS)
        ).strftime("%Y-%m-%d")

        search_queries = [
            "solana language:rust",
            "solana anchor language:rust",
            "solana language:typescript",
            "solana blockchain",
            "solana defi",
            "solana nft",
            "solana agent",
            "solana ai",
            "solana blink",
            "solana token-extensions",
        ]

        for query in search_queries:
            try:
                resp = await client.get(
                    "https://api.github.com/search/repositories",
                    params={
                        "q": f"{query} created:>{since}",
                        "sort": "stars",
                        "order": "desc",
                        "per_page": 5,
                    },
                    headers=self.headers,
                )
                if resp.status_code == 200:
                    data = resp.json()
                    for repo in data.get("items", []):
                        stars = repo.get("stargazers_count", 0)
                        if stars >= 3:
                            signals.append(
                                {
                                    "source": self.source_name,
                                    "type": "trending_repo",
                                    "title": f"Trending: {repo['full_name']} ⭐{stars}",
                                    "description": f"{repo.get('description', 'No description')}. Language: {repo.get('language', 'Unknown')}. Stars: {stars}, Forks: {repo.get('forks_count', 0)}",
                                    "data": {
                                        "repo": repo["full_name"],
                                        "url": repo["html_url"],
                                        "stars": stars,
                                        "forks": repo.get("forks_count", 0),
                                        "language": repo.get("language", ""),
                                        "description": repo.get("description", ""),
                                        "topics": repo.get("topics", []),
                                        "created_at": repo.get("created_at", ""),
                                    },
                                    "strength": min(stars / 20, 10),
                                    "timestamp": datetime.now(
                                        timezone.utc
                                    ).isoformat(),
                                }
                            )
                elif resp.status_code == 403:
                    print("[GitHub] Rate limited, skipping remaining queries")
                    break

                await asyncio.sleep(1)  # Rate limit courtesy
            except Exception as e:
                print(f"[GitHub] Trending query error ({query}): {e}")

        return signals

    async def _get_new_solana_repos(self, client: httpx.AsyncClient) -> list[dict]:
        """Find newly created Solana-related repos."""
        signals = []

        since = (
            datetime.now(timezone.utc) - timedelta(days=Config.FORTNIGHT_DAYS)
        ).strftime("%Y-%m-%d")

        try:
            resp = await client.get(
                "https://api.github.com/search/repositories",
                params={
                    "q": f"solana created:>{since}",
                    "sort": "updated",
                    "order": "desc",
                    "per_page": 15,
                },
                headers=self.headers,
            )
            if resp.status_code == 200:
                data = resp.json()
                total = data.get("total_count", 0)

                signals.append(
                    {
                        "source": self.source_name,
                        "type": "ecosystem_growth",
                        "title": f"{total} new Solana repos in last {Config.FORTNIGHT_DAYS} days",
                        "description": f"GitHub shows {total} new repositories mentioning 'solana' created in the last fortnight, indicating ecosystem developer interest",
                        "data": {
                            "total_new_repos": total,
                            "period_days": Config.FORTNIGHT_DAYS,
                        },
                        "strength": min(total / 100, 10),
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                    }
                )

                for repo in data.get("items", [])[:10]:
                    signals.append(
                        {
                            "source": self.source_name,
                            "type": "new_repo",
                            "title": f"New: {repo['full_name']}",
                            "description": repo.get("description", "No description"),
                            "data": {
                                "repo": repo["full_name"],
                                "url": repo["html_url"],
                                "stars": repo.get("stargazers_count", 0),
                                "language": repo.get("language", ""),
                                "topics": repo.get("topics", []),
                                "created_at": repo.get("created_at", ""),
                            },
                            "strength": min(
                                repo.get("stargazers_count", 0) / 10 + 2, 10
                            ),
                            "timestamp": datetime.now(timezone.utc).isoformat(),
                        }
                    )
        except Exception as e:
            print(f"[GitHub] New repos error: {e}")

        return signals

    async def _get_active_repos(self, client: httpx.AsyncClient) -> list[dict]:
        """Find most actively committed Solana repos."""
        signals = []

        since = (
            datetime.now(timezone.utc) - timedelta(days=Config.FORTNIGHT_DAYS)
        ).strftime("%Y-%m-%d")

        try:
            resp = await client.get(
                "https://api.github.com/search/repositories",
                params={
                    "q": f"solana pushed:>{since} stars:>50",
                    "sort": "updated",
                    "order": "desc",
                    "per_page": 10,
                },
                headers=self.headers,
            )
            if resp.status_code == 200:
                data = resp.json()
                for repo in data.get("items", []):
                    signals.append(
                        {
                            "source": self.source_name,
                            "type": "active_development",
                            "title": f"Active: {repo['full_name']} ⭐{repo.get('stargazers_count', 0)}",
                            "description": f"Actively maintained Solana repo with {repo.get('stargazers_count', 0)} stars. {repo.get('description', '')}",
                            "data": {
                                "repo": repo["full_name"],
                                "url": repo["html_url"],
                                "stars": repo.get("stargazers_count", 0),
                                "forks": repo.get("forks_count", 0),
                                "language": repo.get("language", ""),
                                "updated_at": repo.get("updated_at", ""),
                                "topics": repo.get("topics", []),
                            },
                            "strength": min(
                                repo.get("stargazers_count", 0) / 100, 10
                            ),
                            "timestamp": datetime.now(timezone.utc).isoformat(),
                        }
                    )
        except Exception as e:
            print(f"[GitHub] Active repos error: {e}")

        return signals

    async def _get_solana_org_activity(
        self, client: httpx.AsyncClient
    ) -> list[dict]:
        """Track activity in major Solana ecosystem orgs."""
        signals = []

        orgs = [
            "solana-labs",
            "solana-foundation",
            "coral-xyz",
            "metaplex-foundation",
            "jito-foundation",
            "marinade-finance",
            "drift-labs",
            "anza-xyz",
        ]

        for org in orgs:
            try:
                resp = await client.get(
                    f"https://api.github.com/orgs/{org}/repos",
                    params={"sort": "updated", "per_page": 3},
                    headers=self.headers,
                )
                if resp.status_code == 200:
                    repos = resp.json()
                    for repo in repos:
                        updated = repo.get("updated_at", "")
                        if updated:
                            updated_dt = datetime.fromisoformat(
                                updated.replace("Z", "+00:00")
                            )
                            if updated_dt > datetime.now(
                                timezone.utc
                            ) - timedelta(days=Config.FORTNIGHT_DAYS):
                                signals.append(
                                    {
                                        "source": self.source_name,
                                        "type": "org_activity",
                                        "title": f"{org}: {repo.get('name', '')} updated",
                                        "description": f"Core Solana org {org} updated {repo.get('name', '')}. {repo.get('description', '')}",
                                        "data": {
                                            "org": org,
                                            "repo": repo.get("full_name", ""),
                                            "url": repo.get("html_url", ""),
                                            "description": repo.get(
                                                "description", ""
                                            ),
                                            "updated_at": updated,
                                        },
                                        "strength": 6,
                                        "timestamp": datetime.now(
                                            timezone.utc
                                        ).isoformat(),
                                    }
                                )

                await asyncio.sleep(0.5)
            except Exception as e:
                print(f"[GitHub] Org activity error ({org}): {e}")

        return signals
