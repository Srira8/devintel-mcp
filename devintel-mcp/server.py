import asyncio
import os
import httpx
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

load_dotenv()

mcp = FastMCP("DevIntel")


@mcp.tool()
def hello(name: str) -> str:
    """Say hello to verify the server works."""
    return f"Hello, {name}! DevIntel is running."


@mcp.tool()
async def web_search(query: str, max_results: int = 5) -> dict:
    """Search the web using Tavily and return relevant results."""
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return {"error": "TAVILY_API_KEY not set in environment"}

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                "https://api.tavily.com/search",
                json={"api_key": api_key, "query": query, "max_results": max_results},
                timeout=10.0,
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            return {"error": f"HTTP {e.response.status_code}: {e.response.text}"}
        except httpx.RequestError as e:
            return {"error": f"Request failed: {str(e)}"}


@mcp.tool()
async def analyze_github_repo(owner: str, repo: str, mode: str = "overview") -> dict:
    """Analyze a GitHub repository. Modes: 'overview' (stats + recent commits),
    'prs' (open pull requests + reviews), 'tech_stack' (languages + root file structure)."""

    # GITHUB_TOKEN raises rate limit from 60/hr to 5000/hr
    token = os.getenv("GITHUB_TOKEN")
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    base = "https://api.github.com"

    async with httpx.AsyncClient(headers=headers, timeout=10.0) as client:
        if mode == "overview":
            return await _overview(client, base, owner, repo)
        elif mode == "prs":
            return await _prs(client, base, owner, repo)
        elif mode == "tech_stack":
            return await _tech_stack(client, base, owner, repo)
        else:
            return {"error": f"Unknown mode '{mode}'. Choose: overview, prs, tech_stack"}


async def _overview(client: httpx.AsyncClient, base: str, owner: str, repo: str) -> dict:
    try:
        repo_resp = await client.get(f"{base}/repos/{owner}/{repo}")
        repo_resp.raise_for_status()
        r = repo_resp.json()

        commits_resp = await client.get(
            f"{base}/repos/{owner}/{repo}/commits", params={"per_page": 5}
        )
        commits_resp.raise_for_status()
        commits = [
            {
                "sha": c["sha"][:7],
                "message": c["commit"]["message"].splitlines()[0],
                "author": c["commit"]["author"]["name"],
                "date": c["commit"]["author"]["date"],
            }
            for c in commits_resp.json()
        ]

        return {
            "name": r["full_name"],
            "description": r["description"],
            "stars": r["stargazers_count"],
            "forks": r["forks_count"],
            "language": r["language"],
            "open_issues": r["open_issues_count"],
            "default_branch": r["default_branch"],
            "last_updated": r["updated_at"],
            "license": r["license"]["name"] if r.get("license") else None,
            "recent_commits": commits,
        }
    except httpx.HTTPStatusError as e:
        return {"error": f"HTTP {e.response.status_code}: {e.response.text}"}
    except httpx.RequestError as e:
        return {"error": f"Request failed: {str(e)}"}


async def _prs(client: httpx.AsyncClient, base: str, owner: str, repo: str) -> dict:
    async def fetch_reviews(pr_number: int):
        try:
            r = await client.get(f"{base}/repos/{owner}/{repo}/pulls/{pr_number}/reviews")
            reviews = r.json() if r.status_code == 200 else []
            return reviews[-1]["state"] if reviews else None
        except Exception:
            return None

    try:
        prs_resp = await client.get(
            f"{base}/repos/{owner}/{repo}/pulls", params={"state": "open", "per_page": 5}
        )
        prs_resp.raise_for_status()
        pr_list = prs_resp.json()

        # independent API calls — run concurrently to reduce latency
        review_states = await asyncio.gather(*[fetch_reviews(pr["number"]) for pr in pr_list])

        return {
            "open_prs": [
                {
                    "number": pr["number"],
                    "title": pr["title"],
                    "author": pr["user"]["login"],
                    "created_at": pr["created_at"],
                    "draft": pr["draft"],
                    "review_state": state,
                }
                for pr, state in zip(pr_list, review_states)
            ]
        }
    except httpx.HTTPStatusError as e:
        return {"error": f"HTTP {e.response.status_code}: {e.response.text}"}
    except httpx.RequestError as e:
        return {"error": f"Request failed: {str(e)}"}


async def _tech_stack(client: httpx.AsyncClient, base: str, owner: str, repo: str) -> dict:
    key_files = {
        "package.json", "requirements.txt", "Pipfile", "pyproject.toml",
        "Dockerfile", "docker-compose.yml", "Makefile", "go.mod",
        "Cargo.toml", "pom.xml", "build.gradle", ".nvmrc", "tsconfig.json",
    }
    async def fetch_languages():
        try:
            r = await client.get(f"{base}/repos/{owner}/{repo}/languages")
            r.raise_for_status()
            return r.json()
        except Exception:
            return {}

    async def fetch_contents():
        try:
            r = await client.get(f"{base}/repos/{owner}/{repo}/contents")
            return r.json() if r.status_code == 200 else []
        except Exception:
            return []

    # independent API calls — run concurrently to reduce latency
    languages, contents = await asyncio.gather(fetch_languages(), fetch_contents())
    root_files = [f["name"] for f in contents if isinstance(f, dict)]

    return {
        "languages": languages,
        "detected_configs": [f for f in root_files if f in key_files],
        "root_structure": root_files,
    }


if __name__ == "__main__":
    mcp.run()