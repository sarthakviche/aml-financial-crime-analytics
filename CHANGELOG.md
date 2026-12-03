# Changelog

This project follows [Semantic Versioning](https://semver.org/).

## [2.0.0] - 2026-12-04

### Added
- Multi-page interface: Overview, Alerts, Accounts, Explorer and About.
- Alert review with a money-flow network graph.
- Per-account activity, counterparties and alert membership.
- Account search and CSV export in the explorer.
- Light theme with a dark sidebar and Inter typography.
- Versioned Docker image tags for release tags.

### Changed
- The dashboard is split into a `dashboard_app` package.
- Weekly trends replace daily lines; flagged transfers are compared by share.
- The transaction-type chart and filter are gone: the sample has only transfers.
  An amount filter takes the filter's place.

### Security
- Names, addresses, birth dates and ID numbers in the synthetic account file are
  no longer loaded.

## [1.0.0] - 2026-12-03

- Original dashboard, analysis notebooks, Docker image, CI/CD pipeline and SAS
  Viya Workbench start script.

[2.0.0]: https://github.com/sarthakviche/aml-financial-crime-analytics/compare/v1.0.0...v2.0.0
[1.0.0]: https://github.com/sarthakviche/aml-financial-crime-analytics/releases/tag/v1.0.0
