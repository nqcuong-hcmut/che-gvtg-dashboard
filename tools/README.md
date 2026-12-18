# Public dashboard (GitHub Pages)

`site/` is the public copy of the invited-lecturer dashboard: `index.html`, `data.js`, `d3.min.js`.
It has no emails, phone numbers, birth dates or CV links (CVs contain those).

## Refresh after the Google Sheet changes
Ask Claude in this project: "refresh the public dashboard". Claude will:
1. Download the Google Sheet (master copy) as .xlsx through the Google Drive connector.
2. Run `python3 build_site.py <sheet.xlsx> "<HK262 draft.xlsx>" site/` (removes private fields, fails if an email slips through).
3. Commit and push `site/` to the GitHub repository; Pages updates in about a minute.

Manual way: download the Sheet as .xlsx, run the command above, then upload the three files in `site/`
to the repository on github.com (Add file > Upload files) and commit.
