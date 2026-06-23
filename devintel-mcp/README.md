# DevIntel MCP Server

An MCP (Model Context Protocol) server for developer intelligence — web search, GitHub repository analysis, CI/CD status, Slack messaging, and Postgres introspection, designed to plug into Claude Desktop or any MCP-compatible client.

---

## Tools

### `hello(name)`
Verifies the server is running. Returns a greeting message.

### `web_search(query, max_results=5)`
Searches the web using the Tavily API and returns relevant results. Requires `TAVILY_API_KEY`.

### `analyze_github_repo(owner, repo, mode="overview")`
Analyzes a GitHub repository via the GitHub REST API. Supports three modes:

- **`overview`** — repo stats (stars, forks, language, license, open issues, default branch, last updated) + last 5 commits (SHA, message, author, date)
- **`prs`** — first 5 open pull requests with number, title, author, created date, draft status, and latest review state
- **`tech_stack`** — language breakdown by bytes, detected config files (e.g. `package.json`, `Dockerfile`, `requirements.txt`), and full root directory listing

---

### `get_cicd_status(owner, repo, max_workflows=5)`
Fetches the most recent GitHub Actions workflow run for each workflow in a repository.

Returns per-workflow: name, status, conclusion, triggering actor, branch, run URL, and created timestamp. Uses `GITHUB_TOKEN` (optional but recommended). Concurrent fetches via `asyncio.gather`.

---

### `post_slack_notification(message, channel_id=None)`
Posts a message to a Slack channel. Uses `SLACK_BOT_TOKEN` for auth and `SLACK_CHANNEL_ID` as the default channel. Pass `channel_id` to override per-call.

Returns: `ok`, `channel`, message timestamp (`ts`).

### `get_slack_messages(limit=10, channel_id=None)`
Fetches the last N messages from a Slack channel. Useful for pulling recent team context into an AI workflow. Same auth and channel-defaulting behavior as `post_slack_notification`.

Returns: list of `{user, text, ts}` records.

**Required env vars:** `SLACK_BOT_TOKEN`, `SLACK_CHANNEL_ID` (default channel).

**Required bot scopes:** `chat:write`, `channels:history` (or `groups:history` for private channels).

---

### `query_database(sql)`
Runs a read-only SELECT query against the configured Postgres database. Non-SELECT statements (INSERT, UPDATE, DELETE, DROP, etc.) are rejected with a clear error — mutations are blocked at the server level.

Requires `DATABASE_URL`.

### `get_db_schema()`
Lists all tables and columns (name + data type) in the `public` schema. Queries `information_schema` only — no application data is returned. Useful for giving an LLM context before it writes a query.

Requires `DATABASE_URL`.

---

## Environment Variables

| Variable | Required | Description |
|---|---|---|
| `TAVILY_API_KEY` | For `web_search` | Tavily search API key |
| `GITHUB_TOKEN` | Optional | Raises GitHub rate limit from 60 to 5000 req/hr; required for private repos |
| `SLACK_BOT_TOKEN` | For Slack tools | Bot token (`xoxb-...`) |
| `SLACK_CHANNEL_ID` | For Slack tools | Default channel ID (e.g. `C0123456789`) |
| `DATABASE_URL` | For DB tools | Postgres connection string (`postgres://user:pass@host/db`) |

---

## Setup

```bash
git clone <repo-url>
cd devintel-mcp
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env and fill in your keys
```

---

## Running

```bash
python server.py
```

### Connect to Claude Desktop

Add this to your Claude Desktop MCP config (`~/Library/Application Support/Claude/claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "devintel": {
      "command": "python",
      "args": ["/absolute/path/to/devintel-mcp/server.py"]
    }
  }
}
```

---

## Architecture

- All HTTP calls use `async/await` with `httpx.AsyncClient` — non-blocking and efficient.
- Slack calls use `slack_sdk.web.async_client.AsyncWebClient`.
- Postgres queries use `asyncpg` for fully async, non-blocking DB access.
- `asyncio.gather` is used wherever multiple independent API calls can run concurrently:
  - `analyze_github_repo` (prs mode): all PR review-state requests fire concurrently.
  - `analyze_github_repo` (tech_stack mode): languages + root contents fetched concurrently.
  - `get_cicd_status`: latest run for each workflow fetched concurrently.
- Every tool returns `{"error": "..."}` on failure — the server never crashes on a bad API response.
- `query_database` enforces read-only access via a regex guard before any query reaches Postgres.

---

## Tech Stack

Python · FastMCP · httpx · asyncio · asyncpg · slack-sdk · GitHub REST API · Tavily API · Slack API · Postgres
