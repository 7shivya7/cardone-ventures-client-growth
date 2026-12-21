# Cardone Ventures client growth

I wanted to know how much of the growth in Cardone Ventures' client stories turned into profit, so I built this dashboard from the numbers they publish.

All 12 clients with published figures grew their revenue. Only half of them also raised their profit margin. The dashboard shows who did, who didn't, and four things I'd do about it.

To see it, open `index.html` in a browser. There's a PDF version in `docs/`.

## The data

Everything comes from public pages, read on December 21, 2026.

- `data/client_results.csv`: revenue and profit for each client by year. Each row is marked reported or projected and links to its source page. The `sector` column is my own label.
- `data/case_study_pages.csv`: all 90 case study pages, and whether each one shows client numbers.
- `data/open_roles.csv`: the 16 jobs on their job board, with posting dates and pay ranges.
- `data/job_tools.csv`: which of those jobs mention which data tools.

## The code

`src/template.html` has the page and the charts, in plain JavaScript. `scripts/build.py` adds the data and writes `index.html`:

```
python3 scripts/build.py
```

You only need Python 3. If you change the data, the charts, table and headline numbers update, but the written text doesn't, so check it too.

## How I calculated things

- Margin is profit divided by revenue.
- Yearly growth is the compound rate from the first reported year to the latest one. I left the 2023 projections out of it.

## What to keep in mind

The company picked these clients to feature, so they aren't a typical sample. I used the numbers as published and couldn't audit them. They also can't tell me how much of the growth came from working with Cardone Ventures.

Sources: [case studies](https://cardoneventures.com/case-studies/savy-sons-llc/) and the job board linked from their [careers page](https://cardoneventures.com/careers/). This is my own analysis, not a Cardone Ventures publication.
