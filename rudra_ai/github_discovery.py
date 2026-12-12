"""Safe, metadata-only discovery of public GitHub dataset repositories.

Repository discovery is not a licence grant. No repository files, code, model
weights, or dataset rows are downloaded by this module.
"""
import json
import re
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

GITHUB_SEARCH_API = "https://api.github.com/search/repositories"
MAX_QUERY_LENGTH = 120
MAX_RESULTS = 20


class GitHubDiscoveryError(RuntimeError):
    """Raised when GitHub discovery cannot complete safely."""


def _clean_query(query):
    if not isinstance(query, str):
        raise GitHubDiscoveryError("Search query must be text")
    query = re.sub(r"[\x00-\x1f\x7f]", " ", query).strip()
    if not query:
        raise GitHubDiscoveryError("Enter a GitHub dataset search query")
    if len(query) > MAX_QUERY_LENGTH:
        raise GitHubDiscoveryError("Search query must be 120 characters or fewer")
    # Search qualifiers are controlled by Rudra, not supplied by untrusted input.
    return query


def _normalise_repository(item):
    license_info = item.get("license") or {}
    owner = item.get("owner") or {}
    topics = item.get("topics") or []
    return {
        "repository": item.get("full_name", ""),
        "description": item.get("description") or "",
        "url": item.get("html_url", ""),
        "default_branch": item.get("default_branch", ""),
        "stars": int(item.get("stargazers_count") or 0),
        "updated_at": item.get("pushed_at"),
        "size_kb": int(item.get("size") or 0),
        "owner": owner.get("login", ""),
        "topics": [str(topic) for topic in topics[:20]],
        "repository_license_spdx": license_info.get("spdx_id"),
        "repository_license_name": license_info.get("name"),
        "archived": bool(item.get("archived")),
        "fork": bool(item.get("fork")),
        "review_status": "needs_item_level_review",
        "imported": False,
        "warning": (
            "Repository licence metadata does not prove that every dataset, "
            "model, or file inside the repository may be reused. Review the "
            "exact dataset card, upstream terms, attribution and privacy."
        ),
    }


def discover_github_datasets(query, limit=10, opener=None):
    """Search public GitHub repository metadata; never download repository data."""
    clean = _clean_query(query)
    if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= MAX_RESULTS:
        raise GitHubDiscoveryError("limit must be between 1 and 20")
    search_query = f"{clean} is:public archived:false fork:false"
    url = f"{GITHUB_SEARCH_API}?q={quote(search_query)}&sort=stars&order=desc&per_page={limit}"
    request = Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "Rudra-AI-open-data-discovery",
        "X-GitHub-Api-Version": "2022-11-28",
    })
    open_url = opener or urlopen
    try:
        with open_url(request, timeout=15) as response:
            payload = json.loads(response.read(2 * 1024 * 1024 + 1).decode("utf-8"))
    except HTTPError as exc:
        if exc.code == 403 or exc.code == 429:
            raise GitHubDiscoveryError("GitHub search rate limit reached; try again later") from exc
        raise GitHubDiscoveryError(f"GitHub returned HTTP {exc.code}") from exc
    except (URLError, TimeoutError, OSError) as exc:
        raise GitHubDiscoveryError("Could not reach GitHub; check the internet connection") from exc
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise GitHubDiscoveryError("GitHub returned an invalid response") from exc
    if not isinstance(payload, dict) or not isinstance(payload.get("items"), list):
        raise GitHubDiscoveryError("GitHub response did not contain repository results")
    items = []
    for item in payload["items"][:limit]:
        if not isinstance(item, dict) or item.get("archived") or item.get("fork"):
            continue
        if not str(item.get("full_name", "")).strip() or not str(item.get("html_url", "")).startswith("https://github.com/"):
            continue
        items.append(_normalise_repository(item))
    return {
        "query": clean,
        "source": "GitHub public repository search API",
        "count": len(items),
        "results": items,
        "downloaded": False,
        "indexed": False,
        "trained": False,
        "next_step": "Review the exact dataset card and file-level licence before a separate approved import.",
    }
