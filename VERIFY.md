# How a listing gets the Verified mark

1. A company opens its page on summitpurple.com and uses **Confirm your listing**.
2. It tells us which figures are right and corrects any that are not: city, website, people employed.
3. We check the request came from the company, by its work email domain or its website.
4. When the federal record and the company's answer match, we add the company to `data/site/verified.json`, with the date and the figures it confirmed.
5. The company page then shows **Verified** and the date.

Verification never changes the federal figures. A correction from a company is shown beside the federal figure, never in place of it.

No one pays to be listed, verified or left out. We never publish the name, email or phone number of the person who wrote in.

## File format

`data/site/verified.json` maps a company's page name to its check:

```json
{
  "advanced-space-llc-co": {
    "date": "2026-12-20",
    "confirmed": ["award money", "awards", "people employed", "city"]
  }
}
```

Questions: dispatch@themillikelvin.com
