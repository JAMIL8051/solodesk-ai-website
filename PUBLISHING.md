# Publishing the SoloDesk AI website

A step-by-step guide to how the website is published and how to update it.
The everyday steps need no coding experience.

## 1. Where the website lives today

- **Code:** the GitHub repository `JAMIL8051/solodesk-ai`
- **Website link:** https://jamil8051.github.io/solodesk-ai/ (the GitHub Pages address until launch)
- **Published by:** GitHub Pages, from the `dev` branch
- **Updates:** every change pushed to `dev` appears on the website about one to two minutes later
- **Search engines:** the pages are open to search engines (there is no `noindex` line)
- **Automatic checks:** every push runs the tests first (section 7)

## 2. Change text, prices or contact details

Most text lives in small files in the `data/` folder:

| To change | Edit this file |
|---|---|
| Brand name and status labels | `data/site.json` |
| Problem cards and customer types | `data/problems.json` |
| Simulated call in the hero | `data/hero-demo.json` |
| Capabilities and features | `data/solution.json` |
| Workflow steps and simulated demos | `data/demos.json` |
| Industry cards and sample questions | `data/industries.json` |
| Plans, prices and voice minutes | `data/pricing.json` |
| Impact goals, development areas and their status | `data/impact.json` |
| The five themes in About Us | `data/about.json` |
| Contact categories and email addresses | `data/contact.json` |

Headings and introductions of each section are in `sections/` (one file per section).

Steps on the GitHub website:

1. Open the repository, switch the branch selector to `dev`, and open the file.
2. Click the pencil icon to edit.
3. Change only the text between quotation marks. Keep every comma, colon and bracket.
4. Click **Commit changes** and commit to `dev`.
5. Wait one to two minutes, then refresh the website.

To add a verified contact email, put it between the empty quotation marks, for example
`"email": "pilot@example.ca"`. Blank addresses show "Coming soon".

## 3. Check a change before publishing

From the project folder (Linux, macOS or WSL):

```bash
python3 -m unittest discover -s tests    # every check should say OK
python3 -m http.server 8000              # then open http://localhost:8000
```

If a data file has a typing mistake, the tests report it before anyone sees it.
On the page, the affected part would say it "could not be loaded".

## 4. Launch checklist

Do these before sharing the site publicly:

- [ ] Review pull request #1 and merge `dev` into `main`.
- [ ] Add the verified contact emails to `data/contact.json`.
- [ ] Connect the pilot form to an approved form service (section 6).
- [ ] Have `privacy.html` and `terms.html` reviewed, and expand them before collecting any personal information.
- [ ] Confirm the final brand name. Change it in `data/site.json`, and in the `<title>`, description and `og:title` lines at the top of `index.html`, `privacy.html` and `terms.html`. A test fails until they all match.
- [ ] Move to Cloudflare Pages (section 5).

## 5. Move to Cloudflare Pages (planned for launch)

1. Create a free Cloudflare account.
2. In the Cloudflare dashboard, open **Workers & Pages**, create a **Pages** project and choose **Connect to Git**.
3. Allow access to the GitHub repository `JAMIL8051/solodesk-ai` and select it.
4. Use these settings: production branch `main`, framework preset **None**, build command left empty, build output directory `/`.
5. Save and deploy. Cloudflare gives the site a `pages.dev` address, and every push to `main` republishes it.
6. Optional: add your own domain under **Custom domains**.
7. In `privacy.html`, change "hosted on GitHub Pages" to "hosted on Cloudflare Pages".
8. When Cloudflare is live, turn off the GitHub Pages copy so search engines list only one address:
   repository **Settings → Pages**, then set the source to **None**.

Every link in the site is relative, so it works both inside the `/solodesk-ai/` folder on GitHub Pages
and at the root of a Cloudflare or custom domain. A test checks this.

## 6. Connect the pilot form later

Until pilot sign-up opens, the form checks the answers in the browser and says plainly that nothing was sent.
To connect it, pick one option:

- **Google Forms (free):** create a Google Form with the same ten questions. In `sections/pilot.html`,
  replace the form with a short note and a button that links to the Google Form.
- **Another approved form service:** give the `<form>` in `sections/pilot.html` the service's
  `action` address and `method="post"`, and remove the line in `js/pilot-form.js` that stops sending.

Whichever option you choose, also:

- update the "not open yet" notes in `sections/pilot.html` and `js/pilot-form.js`
- update `privacy.html` to say who receives the answers and why
- update `tests/test_pilot_form.py`, which checks on purpose that nothing is sent today

## 7. Automatic checks (CI/CD)

- **CI:** `.github/workflows/ci.yml` runs every unit test on each push to `dev` or `main` and on each
  pull request into `main`. The result shows as a tick or a cross next to the commit, and in the
  **Actions** tab under "CI".
- **CD:** GitHub Pages republishes `dev` by itself after each push ("pages build and deployment").
- **Next steps for a developer:** make publishing wait for the tests, either by switching
  **Settings → Pages** to "GitHub Actions" with a deploy job after the test job, or by letting
  Cloudflare Pages deploy `main` (section 5). Then add a rule for `main` that requires "Unit tests" to pass.

## 8. If something goes wrong

- **A check failed:** open the **Actions** tab, click the failed "CI" run and read which test failed.
- **The website shows an old version:** wait two minutes and refresh with Ctrl+F5. The repository's
  **Actions** tab shows each "pages build and deployment" run and whether it succeeded.
- **A change broke the page:** every module is its own commit, so a change can be undone with
  `git revert <commit id>` followed by `git push`. The website updates on its own.
