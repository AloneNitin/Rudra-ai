import io
import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from rudra_ai.github_discovery import (
    GitHubDiscoveryError, discover_github_datasets,
)


class FakeResponse:
    def __init__(self, payload):
        self.payload = json.dumps(payload).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, size=-1):
        return self.payload[:size]


def repository(**overrides):
    item = {
        "full_name": "example/punjabi-dataset",
        "html_url": "https://github.com/example/punjabi-dataset",
        "description": "Punjabi language dataset",
        "default_branch": "main",
        "stargazers_count": 10,
        "pushed_at": "2026-01-01T00:00:00Z",
        "size": 120,
        "owner": {"login": "example"},
        "topics": ["punjabi", "dataset"],
        "license": {"spdx_id": "CC0-1.0", "name": "Creative Commons Zero"},
        "archived": False,
        "fork": False,
    }
    item.update(overrides)
    return item


class GitHubDiscoveryTests(unittest.TestCase):
    def test_returns_metadata_only_and_marks_item_review_required(self):
        response = FakeResponse({"items": [repository()]})
        result = discover_github_datasets("Punjabi dataset", opener=lambda *a, **k: response)
        self.assertEqual(result["count"], 1)
        item = result["results"][0]
        self.assertEqual(item["repository_license_spdx"], "CC0-1.0")
        self.assertEqual(item["review_status"], "needs_item_level_review")
        self.assertFalse(result["downloaded"])
        self.assertFalse(result["indexed"])
        self.assertFalse(result["trained"])

    def test_filters_archived_and_fork_results(self):
        response = FakeResponse({"items": [
            repository(), repository(full_name="example/old", archived=True),
            repository(full_name="example/fork", fork=True),
        ]})
        result = discover_github_datasets("Punjabi", opener=lambda *a, **k: response)
        self.assertEqual([x["repository"] for x in result["results"]],
                         ["example/punjabi-dataset"])

    def test_rejects_blank_or_oversized_query_and_invalid_limit(self):
        for query in ("", "  ", "x" * 121):
            with self.assertRaises(GitHubDiscoveryError):
                discover_github_datasets(query, opener=lambda *a, **k: None)
        with self.assertRaises(GitHubDiscoveryError):
            discover_github_datasets("Punjabi", limit=21, opener=lambda *a, **k: None)

    def test_rejects_non_github_urls(self):
        response = FakeResponse({"items": [repository(html_url="https://evil.example/file")]})
        result = discover_github_datasets("Punjabi", opener=lambda *a, **k: response)
        self.assertEqual(result["count"], 0)

    def test_rate_limit_is_clear(self):
        def fail(*args, **kwargs):
            raise HTTPError("https://api.github.com", 403, "rate limited", {}, io.BytesIO())
        with self.assertRaisesRegex(GitHubDiscoveryError, "rate limit"):
            discover_github_datasets("Punjabi", opener=fail)


if __name__ == "__main__":
    unittest.main()
