# ariforme.org

The organization site of the Alliance for Responsible Infrastructure (ARI). Static HTML, served by GitHub Pages from `docs/`.

- **Edit:** change the page content in `build.py`, run `python3 build.py`, check the pages (for example `python3 -m http.server -d docs 8765`, then open http://localhost:8765), commit and push.
- **Styles and scripts:** `docs/assets/site.css` and `docs/assets/site.js`. Colors and fonts match stopthecmpline.com.
- **Copy rules:** follow the ARI communications guide and run its copy check (section 9) on any change. This repository is public: nothing internal, confidential or under a protective order goes in it.
- **Preview mode:** `PREVIEW = True` in `build.py` shows a preview banner and keeps search engines out. At launch set it to `False`, add `docs/CNAME` containing `ariforme.org`, and point the domain's DNS at GitHub Pages without touching the Google Workspace email records.
- **Links:** check every outside link once a quarter.
