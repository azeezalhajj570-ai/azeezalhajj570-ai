# GitHub profile dashboard

Repository target: `azeezalhajj570-ai/azeezalhajj570-ai`

## Automatic refresh

The workflow refreshes the SVG charts every Monday at 05:17 UTC and can also be started manually from the repository's Actions tab. The generator calls GitHub's unauthenticated public profile and public-repository endpoints, so it only receives public account data. The workflow uses its built-in `GITHUB_TOKEN` only to commit the generated SVGs; no personal access token or third-party secret is required.

In repository settings, ensure Actions are allowed and workflow permissions allow read/write access to repository contents. The workflow requests `contents: write`.

## Data and privacy

The generator calls only the public GitHub user and public-repository endpoints. It excludes the profile README repository itself and forked repositories from featured project statistics. It never requests private repositories or reads private project data.
