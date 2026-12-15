# Contribution-square profile design

The embedded SVGs render without JavaScript. They adapt to the browser color scheme and respect reduced motion. A text-only project summary is included in the README. The portrait is a 40×40 public GitHub-avatar mosaic; its source is the public `kazakov7` avatar, not a copy of your CV or a portfolio photo. Brand paths are from [Simple Icons](https://simpleicons.org/) and are included locally so the images do not load external assets.

```sh
python3 scripts/build_readme.py         # rebuild from the included snapshot
python3 scripts/update_readme_data.py # refresh from GitHub (GH_TOKEN optional)
python3 scripts/build_readme.py
```

The calendar is read from the public GitHub contribution page. The weekly cells and longest streak apply only to the visible date window. Stats use public GitHub search counts and owned, non-fork public repos; language sizes are aggregated from their language endpoints. Search counts and the calendar are separate views and won't necessarily match. Nothing reads private contributions, repository code, account email, or CV files.

The refresh workflow can be run manually on the default branch. A failed fetch leaves the existing snapshot in Git. GitHub displays this README on the profile when the public repository name matches the account name.
