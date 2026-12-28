# Cardone Ventures client growth

I wanted to know how much of the growth in Cardone Ventures' client stories turned into profit, so I built this dashboard from the numbers they publish.

All 12 clients with published figures grew their revenue. Only half of them also raised their profit margin. The dashboard shows who did, who didn't, and four things I'd do about it.

To see it, open `index.html` in a browser. There's a PDF version in `docs/`.

## The data

Everything comes from public pages, read on December 21, 2026 and checked again on December 22. All of it is saved in this repository, so you don't need an account, a request form or anyone's approval to run the project. Nothing depends on my laptop.

- `data/client_results.csv`: revenue and profit for each client by year. Each row is marked reported or projected and links to its source page. The `sector` column is my own label.
- `data/case_study_pages.csv`: all 90 case study pages, and whether each one shows client numbers.
- `data/open_roles.csv`: the 16 jobs on their job board, with posting dates, pay ranges and a link to each posting.
- `data/job_tools.csv`: which of those jobs mention which data tools. The `team` column is my own grouping, and I only looked for the tools listed in the file.
- `data/growth_windows.csv`: the years each case study uses for its growth percentage.

## What I used

- **Type of project:** descriptive data analysis and a business intelligence dashboard
- **Languages:** Python 3, JavaScript, HTML and CSS
- **Libraries:** none. The Python scripts use the standard library, and the charts are plain JavaScript and SVG
- **Data format:** CSV
- **Platform:** a static web page that runs in any modern browser, with the code on GitHub
- **Tools:** Google Chrome to read the source pages and make the PDF, Git for version control, GitHub Actions for automatic checks, and Google Fonts for the Literata typeface

## Run it yourself

You need Python 3.8 or newer. There is nothing else to install.

```
git clone https://github.com/7shivya7/cardone-ventures-client-growth.git
cd cardone-ventures-client-growth
python3 scripts/check_data.py
python3 scripts/check_results.py
python3 scripts/build.py
```

Then open `index.html` in a browser. On Windows, type `py` instead of `python3`. You can also download the ZIP from GitHub instead of using Git.

`scripts/build.py` combines the data with the page in `src/` and writes `index.html`. In `src/`, `template.html` has the text, `style.css` the look and `charts.js` the calculations and charts. With the same data, you get exactly the same page as mine. If you change the data, the charts, table and headline numbers update, but the written text doesn't, so check it too.

The page works offline. It only uses the internet to load its font, and without that it shows a standard one.

## Check my results

`scripts/check_results.py` recalculates the headline numbers and the figures in the written text from the CSV files, and stops if one doesn't match. `scripts/check_data.py` looks for mistakes in the CSV files themselves, such as a missing source page or years out of order. To check the data itself, follow the source link on any row. The company can change its pages at any time, so they may not match my copy later.

GitHub Actions runs both checks after every push, then rebuilds the page and confirms it matches the saved one.

## How I calculated things

- Margin is profit divided by revenue.
- Yearly growth is the compound rate from the first reported year to the latest one. I left the 2023 projections out of it.

## What to keep in mind

The company picked these clients to feature, so they aren't a typical sample. I used the numbers as published and couldn't audit them. They also can't tell me how much of the growth came from working with Cardone Ventures.

The case studies round their figures, so margins are approximate. Three clients (Acker Bradbury, Aquatica and Lavender) moved by less than half a point, which is too small to call. Leaving them out, five went up and four went down, so the main finding holds. The recommendations are my opinion. The idea that marketing and finance data sit apart is a guess from the job descriptions, not something I could confirm. Job postings also come and go, so those links may stop working.

Sources: [case studies](https://cardoneventures.com/case-studies/savy-sons-llc/) and the job board linked from their [careers page](https://cardoneventures.com/careers/). This is my own analysis, not a Cardone Ventures publication.

## Credit and reuse

If you use this code or refer to this project, please credit me and link back here:

> Shivya Kalra (7shivya7). *Cardone Ventures client growth*. 2026. https://github.com/7shivya7/cardone-ventures-client-growth

You can also copy a citation from **Cite this repository** on the GitHub page.

This covers my own work: the code, the dashboard and the writing. The client figures belong to Cardone Ventures and its clients, and I can't give permission to republish them. You can use them here to check my results, but please go to the source pages for anything else.

The results describe 12 hand-picked clients on the dates above. Please don't apply them to other companies or use them for business or investment decisions.
