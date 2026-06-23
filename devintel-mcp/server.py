import asyncio
import os
import re
import httpx
import asyncpg
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from slack_sdk.web.async_client import AsyncWebClient
from slack_sdk.errors import SlackApiError

load_dotenv()

mcp = FastMCP("DevIntel")


# ---------------------------------------------------------------------------
# Utility
# ---------------------------------------------------------------------------

def _github_headers() -> dict:
    token = os.getenv("GITHUB_TOKEN")
    return {"Authorization": f"Bearer {token}"} if token else {}


# ---------------------------------------------------------------------------
# Existing tools
# ---------------------------------------------------------------------------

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
    base = "https://api.github.com"

    async with httpx.AsyncClient(headers=_github_headers(), timeout=10.0) as client:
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


# ---------------------------------------------------------------------------
# GitHub Actions (CI/CD)
# ---------------------------------------------------------------------------

@mcp.tool()
async def get_cicd_status(owner: str, repo: str, max_workflows: int = 5) -> dict:
    """Fetch recent GitHub Actions workflow runs for a repository.

    Returns workflow name, status, conclusion, triggering actor, branch, and run URL
    for the most recent run of each workflow (up to max_workflows).
    Requires GITHUB_TOKEN for private repos or to avoid rate limits.
    """
    base = "https://api.github.com"

    async with httpx.AsyncClient(headers=_github_headers(), timeout=10.0) as client:
        try:
            workflows_resp = await client.get(
                f"{base}/repos/{owner}/{repo}/actions/workflows",
                params={"per_page": max_workflows},
            )
            workflows_resp.raise_for_status()
            workflows = workflows_resp.json().get("workflows", [])

            async def fetch_latest_run(workflow_id: int):
                try:
                    r = await client.get(
                        f"{base}/repos/{owner}/{repo}/actions/workflows/{workflow_id}/runs",
                        params={"per_page": 1},
                    )
                    runs = r.json().get("workflow_runs", []) if r.status_code == 200 else []
                    return runs[0] if runs else None
                except Exception:
                    return None

            # fetch the latest run for every workflow concurrently
            latest_runs = await asyncio.gather(*[fetch_latest_run(w["id"]) for w in workflows])

            results = []
            for workflow, run in zip(workflows, latest_runs):
                if run is None:
                    results.append({"workflow": workflow["name"], "error": "no runs found"})
                else:
                    results.append({
                        "workflow": workflow["name"],
                        "status": run["status"],
                        "conclusion": run["conclusion"],
                        "triggered_by": run["triggering_actor"]["login"] if run.get("triggering_actor") else None,
                        "branch": run["head_branch"],
                        "run_url": run["html_url"],
                        "created_at": run["created_at"],
                    })

            return {"workflows": results}

        except httpx.HTTPStatusError as e:
            return {"error": f"HTTP {e.response.status_code}: {e.response.text}"}
        except httpx.RequestError as e:
            return {"error": f"Request failed: {str(e)}"}


# ---------------------------------------------------------------------------
# Slack
# ---------------------------------------------------------------------------

def _slack_client() -> AsyncWebClient | None:
    token = os.getenv("SLACK_BOT_TOKEN")
    return AsyncWebClient(token=token) if token else None


@mcp.tool()
async def post_slack_notification(message: str, channel_id: str | None = None) -> dict:
    """Post a message to a Slack channel.

    Uses SLACK_BOT_TOKEN for auth and SLACK_CHANNEL_ID as the default channel.
    Pass channel_id to override the default for a single call.
    """
    client = _slack_client()
    if client is None:
        return {"error": "SLACK_BOT_TOKEN not set in environment"}

    target = channel_id or os.getenv("SLACK_CHANNEL_ID")
    if not target:
        return {"error": "No channel specified — set SLACK_CHANNEL_ID or pass channel_id"}

    try:
        response = await client.chat_postMessage(channel=target, text=message)
        return {
            "ok": response["ok"],
            "channel": response["channel"],
            "ts": response["ts"],
        }
    except SlackApiError as e:
        return {"error": f"Slack API error: {e.response['error']}"}
    except Exception as e:
        return {"error": f"Request failed: {str(e)}"}


@mcp.tool()
async def get_slack_messages(limit: int = 10, channel_id: str | None = None) -> dict:
    """Fetch the last N messages from a Slack channel for context.

    Uses SLACK_BOT_TOKEN for auth and SLACK_CHANNEL_ID as the default channel.
    Pass channel_id to override the default for a single call.
    """
    client = _slack_client()
    if client is None:
        return {"error": "SLACK_BOT_TOKEN not set in environment"}

    target = channel_id or os.getenv("SLACK_CHANNEL_ID")
    if not target:
        return {"error": "No channel specified — set SLACK_CHANNEL_ID or pass channel_id"}

    try:
        response = await client.conversations_history(channel=target, limit=limit)
        messages = [
            {
                "user": msg.get("user") or msg.get("bot_id"),
                "text": msg.get("text", ""),
                "ts": msg.get("ts"),
            }
            for msg in response.get("messages", [])
        ]
        return {"channel": target, "messages": messages}
    except SlackApiError as e:
        return {"error": f"Slack API error: {e.response['error']}"}
    except Exception as e:
        return {"error": f"Request failed: {str(e)}"}


# ---------------------------------------------------------------------------
# Database (Postgres)
# ---------------------------------------------------------------------------

_SELECT_ONLY = re.compile(r"^\s*SELECT\b", re.IGNORECASE)


def _assert_select(sql: str) -> str | None:
    """Return an error string if sql is not a SELECT statement, else None."""
    if not _SELECT_ONLY.match(sql.strip()):
        return "Only SELECT statements are permitted. Mutations are blocked for safety."
    return None


@mcp.tool()
async def query_database(sql: str) -> dict:
    """Run a read-only SELECT query against the configured Postgres database.

    Non-SELECT statements (INSERT, UPDATE, DELETE, DROP, etc.) are rejected.
    Requires DATABASE_URL in the environment (postgres://user:pass@host/db).
    """
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        return {"error": "DATABASE_URL not set in environment"}

    err = _assert_select(sql)
    if err:
        return {"error": err}

    try:
        conn = await asyncpg.connect(db_url)
        try:
            rows = await conn.fetch(sql)
            return {"rows": [dict(r) for r in rows], "count": len(rows)}
        finally:
            await conn.close()
    except asyncpg.PostgresError as e:
        return {"error": f"Postgres error: {str(e)}"}
    except Exception as e:
        return {"error": f"Connection failed: {str(e)}"}


@mcp.tool()
async def get_db_schema() -> dict:
    """List all tables and their columns (name + data type) for developer context.

    Queries information_schema — no application data is returned.
    Requires DATABASE_URL in the environment.
    """
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        return {"error": "DATABASE_URL not set in environment"}

    sql = """
        SELECT table_name, column_name, data_type
        FROM information_schema.columns
        WHERE table_schema = 'public'
        ORDER BY table_name, ordinal_position
    """

    try:
        conn = await asyncpg.connect(db_url)
        try:
            rows = await conn.fetch(sql)
        finally:
            await conn.close()
    except asyncpg.PostgresError as e:
        return {"error": f"Postgres error: {str(e)}"}
    except Exception as e:
        return {"error": f"Connection failed: {str(e)}"}

    schema: dict[str, list[dict]] = {}
    for row in rows:
        table = row["table_name"]
        schema.setdefault(table, []).append({
            "column": row["column_name"],
            "type": row["data_type"],
        })

    return {"tables": schema}


if __name__ == "__main__":
    mcp.run()
