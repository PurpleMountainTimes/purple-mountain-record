# How we count

## Source

The record starts with the award file published by SBIR.gov. It lists every Small Business Innovation Research (SBIR) and Small Business Technology Transfer (STTR) award, with the company, award title, agency, phase, year, amount, city, state and company-reported head count.

## Steps

1. Keep awards from fiscal years 2016 through 2025, the last full year.
2. Place each award in a field when its title names the field. The rules are in `pipeline/fields.py`. One award can fall in more than one field.
   Before matching, we remove phrases that look like a field but are not: free-space optics, design space and state space; quantum dots, quantum cascade lasers, quantum wells and quantum efficiency. Entanglement in fishing gear and marine titles does not count as quantum. Generative must start a word, so regenerative does not count as AI. Manipulator counts as robotics; manipulatives, the classroom tools, do not.
3. Group awards by company, using the federal Unique Entity ID (UEI) when the file has one, and the company name plus state when it does not.
4. For each company, add up matched awards and dollars, note the first and last award year, and keep the most recent head count the company reported.
5. Write one row per company, one row per award, and a summary for each field.

## What the counts leave out

- **Awards whose titles do not name a field.** A satellite project titled only by its sensor is missed. Every total is a floor.
- **Other federal money.** Grants and contracts outside SBIR and STTR are not in this release. USAspending.gov is next.
- **State money.** Planned.
- **Inflation.** Dollars are as awarded.

## Refresh

SBIR.gov updates its award file monthly. We check it every Monday. When the record changes, the check opens a pull request with old and new totals side by side. A person reviews it before it reaches the site. `data/REFRESH_LOG.md` keeps every change.

Typographic dashes in federal text are swapped for plain punctuation. Nothing else in a title is changed.

## Head counts

People employed come from the source file, as each company reported them at award time. One company counts for at most 500 people, so a few large firms do not swamp the total. They are not independently checked until a company verifies its listing.

## Verification

Companies can confirm their own figures with the Confirm your listing form on their page at summitpurple.com, or by writing to dispatch@themillikelvin.com. VERIFY.md has the steps. When the federal record and the company's answer match, the listing is marked Verified. Verification never changes the federal figures. It adds a second, company-confirmed layer.

## Where AI is used

AI helps read the public files and match awards to companies. A person checks the figures before anything is published. The field rules in this repository are plain patterns, so anyone can read and test them.
