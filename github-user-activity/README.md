# GitHub User Activity CLI

A command-line tool that fetches a GitHub user's recent public activity via the GitHub API and prints a human-readable summary. Built with Python's standard library only (`urllib`, `json`) — no external dependencies.

Project idea from [roadmap.sh](https://roadmap.sh/projects/github-user-activity).

## Usage

From inside this folder:

```bash
github-activity <username>
# Windows PowerShell/cmd:
.\github-activity.bat <username>
```

Example:

```
.\github-activity.bat kamranahmedse
```

```
Recent activity for kamranahmedse:
- Pushed to kamranahmedse/developer-roadmap
- Opened a pull request in kamranahmedse/developer-roadmap
- Starred kamranahmedse/developer-roadmap
...
```

You can always fall back to `python github_activity.py <username>` directly.

## How it works

The CLI calls `https://api.github.com/users/<username>/events` (no authentication required, subject to GitHub's unauthenticated rate limit of 60 requests/hour per IP) and maps each event's `type` field to a readable description:

- `PushEvent`, `IssuesEvent`, `IssueCommentEvent`, `WatchEvent` (star), `ForkEvent`, `CreateEvent`, `DeleteEvent`, `PullRequestEvent`, `PullRequestReviewEvent`, `PublicEvent`, `ReleaseEvent`, `MemberEvent`, `GollumEvent` are handled explicitly.
- Any other event type falls back to a generic `"<Type> in <repo>"` line.

**Note:** GitHub's public Events API no longer includes commit counts (`commits`/`size`/`distinct_size`) in `PushEvent` payloads, so pushes are shown as `"Pushed to <repo>"` rather than with a commit count — the count simply isn't available from this endpoint anymore.

## Error handling

- No username argument → usage message, exit code 1
- Nonexistent username (404) → clear error message, exit code 1
- Rate limit exceeded (403) → clear error message, exit code 1
- Network failure → clear error message, exit code 1
- No recent activity → `"No recent activity found for user '<username>'."`
