"""Shared GitHub API client helpers used by all SDLC agents."""

import os
from github import Github, GithubException
from github.Repository import Repository
from github.Issue import Issue
from github.PullRequest import PullRequest


def get_github_client() -> Github:
    """Return a PyGithub client.

    Reads AGENTS_GH_TOKEN first, then falls back to GITHUB_TOKEN.
    """
    token = os.getenv("AGENTS_GH_TOKEN") or os.getenv("GITHUB_TOKEN")
    if not token:
        raise EnvironmentError(
            "No GitHub token found. Set AGENTS_GH_TOKEN or GITHUB_TOKEN."
        )
    return Github(token)


def get_repo(repo_full_name: str) -> Repository:
    """Return a PyGithub Repository object for *repo_full_name* (e.g. 'owner/repo')."""
    g = get_github_client()
    return g.get_repo(repo_full_name)


def get_issue_with_comments(repo_full_name: str, issue_number: int) -> dict:
    """Fetch an issue and all its comments.

    Returns a dict with keys:
        title       – issue title
        body        – issue body
        labels      – list of label name strings
        comments    – list of {"author": str, "body": str} dicts
    """
    repo = get_repo(repo_full_name)
    issue: Issue = repo.get_issue(issue_number)
    comments = [
        {"author": c.user.login, "body": c.body}
        for c in issue.get_comments()
    ]
    return {
        "title": issue.title,
        "body": issue.body or "",
        "labels": [lbl.name for lbl in issue.labels],
        "comments": comments,
    }


def post_issue_comment(repo_full_name: str, issue_number: int, body: str) -> None:
    """Post a comment on an issue."""
    repo = get_repo(repo_full_name)
    issue: Issue = repo.get_issue(issue_number)
    issue.create_comment(body)


def add_label_to_issue(
    repo_full_name: str, issue_number: int, label_name: str
) -> None:
    """Add a label to an issue, creating the label if it does not exist."""
    repo = get_repo(repo_full_name)
    # Ensure the label exists in the repo
    try:
        repo.get_label(label_name)
    except GithubException:
        repo.create_label(label_name, color="0075ca")
    issue: Issue = repo.get_issue(issue_number)
    issue.add_to_labels(label_name)


def get_pr(repo_full_name: str, pr_number: int) -> dict:
    """Fetch a pull-request and its file diff summary.

    Returns a dict with keys:
        title       – PR title
        body        – PR description
        head        – head branch name
        base        – base branch name
        files       – list of {"filename": str, "patch": str} dicts
    """
    repo = get_repo(repo_full_name)
    pr: PullRequest = repo.get_pull(pr_number)
    files = [
        {"filename": f.filename, "patch": f.patch or ""}
        for f in pr.get_files()
    ]
    return {
        "title": pr.title,
        "body": pr.body or "",
        "head": pr.head.ref,
        "base": pr.base.ref,
        "files": files,
    }


def post_pr_review(
    repo_full_name: str,
    pr_number: int,
    body: str,
    event: str = "COMMENT",
) -> None:
    """Post a review on a pull request.

    Args:
        repo_full_name: 'owner/repo'
        pr_number:      PR number
        body:           Review body text
        event:          'APPROVE', 'REQUEST_CHANGES', or 'COMMENT'
    """
    repo = get_repo(repo_full_name)
    pr: PullRequest = repo.get_pull(pr_number)
    pr.create_review(body=body, event=event)


def post_pr_comment(repo_full_name: str, pr_number: int, body: str) -> None:
    """Post a general comment on a pull request (not a review)."""
    repo = get_repo(repo_full_name)
    issue = repo.get_issue(pr_number)  # PRs are issues in GitHub's data model
    issue.create_comment(body)
