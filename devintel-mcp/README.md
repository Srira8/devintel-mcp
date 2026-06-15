# DevIntel MCP Server

An MCP (Model Context Protocol) server for developer intelligence — web search and GitHub repository analysis, designed to plug into Claude Desktop or any MCP-compatible client.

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

## Setup

```bash
git clone <repo-url>
cd devintel-mcp
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env and fill in your TAVILY_API_KEY and optionally GITHUB_TOKEN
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
- In `analyze_github_repo` (prs mode), all 5 PR review-state requests fire concurrently via `asyncio.gather`, cutting latency from ~1s to ~200ms.
- In `analyze_github_repo` (tech_stack mode), the languages fetch and root contents fetch run concurrently via `asyncio.gather`.
- Every tool returns `{"error": "..."}` on failure — the server never crashes on a bad API response.

---

## Tech Stack

Python · FastMCP · httpx · asyncio · GitHub REST API · Tavily API
