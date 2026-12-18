# Changelog

We post changes here with every release. Data changes from the weekly refresh are in `data/REFRESH_LOG.md`.

## Unreleased

- Funding Desk: a story lead for every company, written from the record by fixed rules, and AI-drafted plain-language summaries for Colorado's 178 companies, labeled as not yet checked.
- Each company's ZIP code, for look-up by place.
- The record is built straight from the live SBIR.gov file without abstracts.

## 0.2.0, December 2026

- Weekly refresh: every Monday a check downloads the SBIR.gov file, rebuilds the record and opens a pull request when anything changed.
- Company verification: `VERIFY.md` and `data/site/verified.json`. The site's company pages carry a Confirm your listing form.
- Typographic dashes in federal text are replaced with plain punctuation. Totals unchanged.
- Full national record in `data/national/`: 3,257 companies and 8,473 matched awards.
- `pipeline/build_site_data.py` and `data/site/`: search index and one awards file per state, used by the site.

## 0.1.1, December 2026

The repository and the site now show the same count.

- Window set to fiscal 2016 to 2025, the last full year. Pass `--last-year 2026` to include the year in progress.
- Field rules now remove look-alike phrases before matching, as the site always has: free-space optics, design space, quantum dots, quantum cascade lasers, quantum efficiency, fishing-gear entanglement, regenerative and manipulatives. Tests added for each.
- People employed are counted at no more than 500 per company, as on the site.
- National totals: 3,257 companies, $4.96B in matched awards and 101,936 people.
- Colorado sample: 178 companies and 588 matched awards.

## 0.1.0, December 2026

First public release.

- Pipeline that builds the record from the SBIR.gov award file, with no packages to install
- Field rules for AI, space, quantum and robotics, with tests
- Colorado sample: 180 companies and 598 matched awards since 2016
- National totals for each field
- Method notes, including what the counts leave out

Known difference: the totals here are rebuilt from the December 2026 award file and count 3,406 companies. The site shows 3,277 from an earlier build. The next release brings the two into line.

## Next

- USAspending.gov awards and state dollars
