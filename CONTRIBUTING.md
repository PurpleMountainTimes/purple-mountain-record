# Contributing

Thank you for helping keep the record accurate.

## Report an error

Open an issue with the company name, the award, what looks wrong and a link to the public record that shows it. You can also write to dispatch@themillikelvin.com.

## Improve the field rules

The rules live in `pipeline/fields.py`. If you change them:

1. Add a test case to `tests/test_fields.py` that shows the award the change catches or stops catching.
2. Run `python tests/test_fields.py`.
3. Say in your pull request how the change moves the national totals.

## Ground rules

- Every figure must trace to a public record.
- Never add personal contact details.
- Keep the pipeline free of paid services and private data.
