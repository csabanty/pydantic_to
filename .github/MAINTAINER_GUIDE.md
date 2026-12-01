# Maintainer Guide

The repository files provide the automation, but GitHub and PyPI settings must also be configured once.

## Repository Setup

Before launch:

1. Set the repository's default branch to `main`.
1. In Actions settings, keep the default workflow token permission read-only and allow workflows to create pull requests so
   Dependabot can maintain the lockfile.
1. Enable private vulnerability reporting, dependency graph, Dependabot alerts, Dependabot security updates, secret scanning, and
   push protection. These security features are free for public repositories.
1. Configure GitHub Pages to use **GitHub Actions** as its source.
1. Add a `pypi` environment. Do not add a PyPI API token.
1. In PyPI, create a trusted publisher for this repository with workflow `release.yml` and environment `pypi`.
1. Create a branch ruleset for `main` that blocks force pushes and deletion, requires pull requests, requires conversations to be
   resolved, and requires the CI, CodeQL, dependency review, documentation, Gitleaks, and zizmor checks. A required approving
   review is optional for a single-maintainer repository because it can prevent the maintainer from merging.
1. Enable automatic deletion of head branches and update the repository description, topics, social preview, and website URL.

## Releases

1. Update the package version and changelog in a pull request.
1. Run `uv lock` and `uv run nox`.
1. Merge the pull request and create a signed or annotated `vX.Y.Z` tag on the release commit.
1. Push the tag. The release workflow verifies the tag against package metadata, validates and attests the distributions,
   publishes through PyPI trusted publishing, and creates the GitHub release.
1. Confirm the PyPI files, provenance, GitHub release notes, and documentation site.

Never publish from a local machine or store a long-lived PyPI token in GitHub.
