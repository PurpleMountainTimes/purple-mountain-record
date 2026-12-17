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
| `tests/test_fields.py` | Checks for the field rules |
| `METHOD.md` | How we count, and what the counts leave out |

## Try it in two minutes

Open `data/sample/colorado/companies.csv` in any spreadsheet. Each row is one company, with its city, people employed, matched awards, dollars and fields. `awards.csv` lists every award behind those totals.

## Rebuild it yourself

You need Python 3.9 or later. No other packages.

1. Download the award data CSV from [SBIR.gov](https://www.sbir.gov/data-resources).
2. Run:

```
python pipeline/build_record.py award_data.csv --out data/output
```

Add `--state CO` for one state. The script writes three files: `companies.csv`, `awards.csv` and `summary.csv`.

3. Check the field rules:

```
python tests/test_fields.py
```

## National totals, awards since 2016

| Field | Companies | Award dollars | People employed |
|---|---|---|---|
| AI | 1,588 | $1.63B | 50,323 |
| Space | 1,110 | $1.65B | 48,955 |
| Quantum | 223 | $322M | 6,106 |
| Robotics | 1,312 | $1.87B | 56,306 |
| All four fields | 3,406 | $5.20B | 110,542 |

Source: SBIR.gov award file, downloaded December 2026. Some companies work in more than one field, so the field counts add up to more than the total. People employed are company-reported.

## Principles

- Every number traces to a public federal record.
- Companies can confirm their own figures. When both match, a listing is marked Verified.
- No one pays to be listed, verified or left out.
- The record never publishes personal contact details. The pipeline does not read contact fields from the source file.

## Roadmap

- National coverage of first and follow-on awards, refreshed weekly
- Company verification
- State dollars alongside federal dollars
- Look-up by place, and an open API
- An annual report

## License

Code: MIT, see `LICENSE`. Data built by this project: CC BY 4.0, see `DATA_LICENSE.md`. The SBIR.gov source data is a public federal record.

## Contact

Tips, corrections and listings: dispatch@themillikelvin.com
