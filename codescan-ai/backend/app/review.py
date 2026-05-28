import os
import requests
import anthropic
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
_client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

GITHUB_HEADERS = {
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
}


def fetch_pr_diff(repo_full_name: str, pull_number: int, token: str) -> str:
    url = f"https://api.github.com/repos/{repo_full_name}/pulls/{pull_number}"
    headers = {
        **GITHUB_HEADERS,
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github.v3.diff",
    }
    resp = requests.get(url, headers=headers)
    resp.raise_for_status()
    return resp.text


def review_diff(diff: str) -> str:
    message = _client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        system=(
            "You are an expert code reviewer. Analyze the provided git diff and give "
            "a concise, actionable review. Focus on: bugs, security issues, performance "
            "problems, and code quality. Use markdown formatting with clear sections."
        ),
        messages=[
            {
                "role": "user",
                "content": f"Please review this pull request diff:\n\n```diff\n{diff}\n```",
            }
        ],
    )
    return message.content[0].text


def post_pr_comment(repo_full_name: str, pull_number: int, token: str, body: str) -> None:
    url = f"https://api.github.com/repos/{repo_full_name}/issues/{pull_number}/comments"
    headers = {
        **GITHUB_HEADERS,
        "Authorization": f"Bearer {token}",
    }
    resp = requests.post(url, headers=headers, json={"body": body})
    resp.raise_for_status()


FREE_TIER_REVIEW_LIMIT = 5


def run_review_pipeline(
    repo_full_name: str,
    pull_number: int,
    installation_id: int,
    pr_title: str = "",
) -> None:
    import logging
    from .github_auth import get_installation_access_token
    from .database import SessionLocal
    from .models import Review

    db = SessionLocal()
    try:
        review_count = db.query(Review).filter(Review.repo_full_name == repo_full_name).count()
        if review_count >= FREE_TIER_REVIEW_LIMIT:
            logging.info("free tier limit reached for repo %s", repo_full_name)
            return
    finally:
        db.close()

    token = get_installation_access_token(installation_id)
    diff = fetch_pr_diff(repo_full_name, pull_number, token)

    if not diff.strip():
        return

    review = review_diff(diff)
    comment = f"## CodeScan AI Review\n\n{review}\n\n---\n*Powered by Claude*"
    post_pr_comment(repo_full_name, pull_number, token, comment)

    db = SessionLocal()
    try:
        db.add(Review(
            repo_full_name=repo_full_name,
            pr_number=pull_number,
            pr_title=pr_title,
            review_text=review,
        ))
        db.commit()
    finally:
        db.close()
