# GitHub profile dashboard

Repository target: `azeezalhajj570-ai/azeezalhajj570-ai`

## Automatic refresh

The workflow refreshes the SVG charts every Monday at 05:17 UTC and can also be started manually from the repository's Actions tab. It uses the built-in `GITHUB_TOKEN` / `GH_TOKEN` generated for this repository to:
- Commit refreshed SVG files (`contents: write`).
- Query GitHub GraphQL for publicly queryable contribution counters used in the community-style rank grade.

No personal access token or third-party secret is required. The repository-scoped Actions token is not a credential for the user's other private repositories.

## Dashboard data

- Contribution heatmap: parsed from GitHub's public contribution-calendar HTML at `https://github.com/users/{username}/contributions`.
- Public repository count, language distribution, stars, forks, and featured projects: GitHub's public REST API.
- Community rank grade: an adaptation of the published GitHub Readme Stats weighted scoring formula, using publicly queryable commits, PRs, issues, reviews, stars, and followers.

The rank grade (S through C) is not an official GitHub global rank or leaderboard position. It is a community-style estimate, and its result can differ from other ranking systems.

## Privacy

The generator does not enumerate, read, or display private repository names, source code, issues, or metadata. Repository and project charts are built from public repositories only. Contribution and rank counters are aggregate profile metrics; the dashboard does not identify private repositories.
