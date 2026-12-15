# Security

Lab data only, Elasticsearch on localhost, no outside service contacted. Do not open a public issue for a security problem. Once the repo is public, use GitHub's "Report a vulnerability" button.

## Checks
`scripts/check.sh` runs tests, a secret scan, a dependency scan and Semgrep.

## Known issues
None as of the last run (see PROGRESS.md).

## Adding a dependency
Ask Andrew first. Pin it, regenerate `requirements-lock.txt`, run `scripts/check.sh`.
