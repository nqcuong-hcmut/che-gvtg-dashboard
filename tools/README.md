# Public dashboard (GitHub Pages)

Live site: https://nqcuong-hcmut.github.io/che-gvtg-dashboard/
Repository: https://github.com/nqcuong-hcmut/che-gvtg-dashboard

Master copy of the data: `Database/Invited_Lecturers_Database.xlsx` in the Claude project
(plus the HK262 draft in `OISP HK262/`). There is no Google Sheet.

The site has no emails, phone numbers, birth dates or CV links (CVs contain those).

## Refresh
Ask Claude in the project: "refresh the public dashboard". Claude will:
1. Run `python3 build_site.py` (no arguments: reads the project xlsx files, writes `site/`,
   removes private fields, and stops if an email slips through).
2. Copy `site/` into the repository, commit and push to `main`. Pages updates in about a minute.
