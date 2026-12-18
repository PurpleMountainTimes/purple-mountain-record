# Purple Mountain Record

An open, public record of the small companies that federal research money backs in four fields: AI, space, quantum and robotics. It shows who builds what, where they are, and how many people they employ.

The record powers [summitpurple.com](https://summitpurple.com), an online publication on what public money builds. The code and the data are free to use.

## What is in this repository

| Path | What it holds |
|---|---|
| `pipeline/build_record.py` | Reads the public SBIR.gov award file and builds the record |
| `pipeline/fields.py` | The rules that place an award in a field |
| `data/sample/colorado/` | The record for Colorado, ready to open |
| `data/national_summary.csv` | National totals for each field |
| `data/national/` | The full national record: every company and every matched award, fiscal 2016 to 2025 |
| `data/site/` | The same record as small JSON files that summitpurple.com loads for search, company pages and state pages |
| `pipeline/build_site_data.py` | Turns the record into those JSON files |
| `pipeline/build_desk.py`, `data/site/desk/` | Funding Desk: a sourced story lead for every company, and plain-language summaries where drafted |
| `data/desk/summaries/` | Plain-language summaries drafted by an AI model from award titles, labeled until an editor checks them. Colorado first |
| `data/site/verified.json` | Companies that confirmed their own figures, with the date |
| `data/REFRESH_LOG.md` | Every weekly refresh that changed the record |
| `.github/workflows/weekly-refresh.yml` | Checks the SBIR.gov file every Monday and opens a pull request when the record changes |
| `VERIFY.md` | How a listing gets the Verified mark |
| `tests/test_fields.py` | Checks for the field rules |
| `METHOD.md` | How we count, and what the counts leave out |

## Try it in two minutes

Open `data/sample/colorado/companies.csv` in any spreadsheet. Each row is one company, with its city, people employed, matched awards, dollars and fields. `awards.csv` lists every award behind those totals.

## Rebuild it yourself

You need Python 3.9 or later. No other packages.

1. Download the award file without abstracts from [SBIR.gov](https://www.sbir.gov/awards) (about 65 MB, updated monthly). The file with abstracts stops at fiscal 2023.
2. Run:

```
python pipeline/build_record.py award_data.csv --out data/output
```

The script keeps fiscal years 2016 to 2025 by default. Add `--state CO` for one state, or `--last-year 2026` to include the year in progress. The script writes three files: `companies.csv`, `awards.csv` and `summary.csv`.

3. Check the field rules:

```
python tests/test_fields.py
```

## National totals, fiscal 2016 to 2025

| Field | Companies | Award dollars | People employed |
|---|---|---|---|
| AI | 1,501 | $1.54B | 48,352 |
| Space | 1,087 | $1.62B | 46,378 |
| Quantum | 174 | $251M | 5,362 |
| Robotics | 1,274 | $1.81B | 49,486 |
| All four fields | 3,257 | $4.96B | 101,936 |

Source: SBIR.gov award file, downloaded December 2026. These are the same totals summitpurple.com shows. Some companies work in more than one field, so the field counts add up to more than the total. People employed are company-reported, counted at no more than 500 per company.

## Principles

- Every number traces to a public federal record.
- Companies can confirm their own figures. When both match, a listing is marked Verified.
- No one pays to be listed, verified or left out.
- The record never publishes personal contact details. The pipeline does not read contact fields from the source file.

## Roadmap

- State dollars alongside federal dollars
- Look-up by place, and an open API
- An annual report

## License

Code: MIT, see `LICENSE`. Data built by this project: CC BY 4.0, see `DATA_LICENSE.md`. The SBIR.gov source data is a public federal record.

## Contact

Tips, corrections and listings: dispatch@themillikelvin.com
