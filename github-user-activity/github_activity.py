#!/usr/bin/env python3
import json
import sys
import urllib.error
import urllib.request

API_URL = "https://api.github.com/users/{username}/events"


def fetch_events(username):
    url = API_URL.format(username=username)
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "github-activity-cli",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            body = response.read().decode("utf-8")
            return json.loads(body)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            print(f"Error: user '{username}' not found.", file=sys.stderr)
        elif e.code == 403:
            print("Error: GitHub API rate limit exceeded. Try again later.", file=sys.stderr)
        else:
            print(f"Error: GitHub API request failed ({e.code} {e.reason}).", file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as e:
        print(f"Error: could not reach GitHub API ({e.reason}).", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError:
        print("Error: received malformed response from GitHub API.", file=sys.stderr)
        sys.exit(1)


def describe_event(event):
    event_type = event.get("type")
    repo_name = event.get("repo", {}).get("name", "unknown/repo")
    payload = event.get("payload", {})

    if event_type == "PushEvent":
        commits = payload.get("commits")
        if commits:
            count = len(commits)
        elif payload.get("size") is not None:
            count = payload["size"]
        elif payload.get("distinct_size") is not None:
            count = payload["distinct_size"]
        else:
            count = None

        if count is None:
            return f"Pushed to {repo_name}"
        commit_word = "commit" if count == 1 else "commits"
        return f"Pushed {count} {commit_word} to {repo_name}"

    if event_type == "IssuesEvent":
        action = payload.get("action", "updated")
        return f"{action.capitalize()} an issue in {repo_name}"

    if event_type == "IssueCommentEvent":
        return f"Commented on an issue in {repo_name}"

    if event_type == "WatchEvent":
        return f"Starred {repo_name}"

    if event_type == "ForkEvent":
        return f"Forked {repo_name}"

    if event_type == "CreateEvent":
        ref_type = payload.get("ref_type", "repository")
        ref = payload.get("ref")
        if ref_type == "repository" or not ref:
            return f"Created a new repository {repo_name}"
        return f"Created {ref_type} '{ref}' in {repo_name}"

    if event_type == "DeleteEvent":
        ref_type = payload.get("ref_type", "branch")
        ref = payload.get("ref", "")
        return f"Deleted {ref_type} '{ref}' in {repo_name}"

    if event_type == "PullRequestEvent":
        action = payload.get("action", "updated")
        pr = payload.get("pull_request", {})
        if action == "closed" and pr.get("merged"):
            return f"Merged a pull request in {repo_name}"
        return f"{action.capitalize()} a pull request in {repo_name}"

    if event_type == "PullRequestReviewEvent":
        return f"Reviewed a pull request in {repo_name}"

    if event_type == "PublicEvent":
        return f"Made {repo_name} public"

    if event_type == "ReleaseEvent":
        return f"Published a release in {repo_name}"

    if event_type == "MemberEvent":
        return f"Added a collaborator to {repo_name}"

    if event_type == "GollumEvent":
        return f"Updated the wiki in {repo_name}"

    return f"{event_type} in {repo_name}"


def main():
    argv = sys.argv[1:]
    if len(argv) != 1:
        print("Usage: github-activity <username>", file=sys.stderr)
        sys.exit(1)

    username = argv[0]
    events = fetch_events(username)

    if not events:
        print(f"No recent activity found for user '{username}'.")
        return

    print(f"Recent activity for {username}:")
    for event in events:
        print(f"- {describe_event(event)}")


if __name__ == "__main__":
    main()
