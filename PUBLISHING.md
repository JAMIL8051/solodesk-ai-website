# Publishing the SoloDesk AI website

A step-by-step guide to how the website is published and how to update it.
The everyday steps need no coding experience.

## 1. Where the website lives today

- **Code:** the GitHub repository `JAMIL8051/solodesk-ai`
- **Preview link for the client:** https://jamil8051.github.io/solodesk-ai/
- **Published by:** GitHub Pages, from the `dev` branch
- **Updates:** every change pushed to `dev` appears on the preview link about one to two minutes later
- **Search engines:** the preview is hidden from them by a `noindex` line in each page (see the launch checklist)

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
5. Wait one to two minutes, then refresh the preview link.

To add a verified contact email, put it between the empty quotation marks, for example
`"email": "pilot@example.ca"`. Blank addresses show "To be confirmed".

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
- [ ] Replace the placeholder text in `privacy.html` and `terms.html` with reviewed text.
- [ ] Confirm the final brand name. Change it in `data/site.json`, and in the `<title>` and description lines at the top of `index.html`, `privacy.html` and `terms.html`.
- [ ] Remove the `noindex` line from `index.html`, `privacy.html` and `terms.html`, and update `tests/test_pages.py` (the test called `test_preview_is_hidden_from_search_engines`).
- [ ] Move to Cloudflare Pages (section 5).

## 5. Move to Cloudflare Pages (planned for launch)

1. Create a free Cloudflare account.
2. In the Cloudflare dashboard, open **Workers & Pages**, create a **Pages** project and choose **Connect to Git**.
3. Allow access to the GitHub repository `JAMIL8051/solodesk-ai` and select it.
4. Use these settings: production branch `main`, framework preset **None**, build command left empty, build output directory `/`.
5. Save and deploy. Cloudflare gives the site a `pages.dev` address, and every push to `main` republishes it.
6. Optional: add your own domain under **Custom domains**.
7. In `privacy.html`, change "hosted on GitHub Pages" to "hosted on Cloudflare Pages".
8. When Cloudflare is live, turn off the preview if it is no longer needed: repository **Settings → Pages**, then set the source to **None**.

Every link in the site is relative, so it works both inside the `/solodesk-ai/` folder on GitHub Pages
and at the root of a Cloudflare or custom domain. A test checks this.

## 6. Connect the pilot form later

The form is a preview: it checks the answers in the browser and says plainly that nothing was sent.
To connect it, pick one option:

- **Google Forms (free):** create a Google Form with the same ten questions. In `sections/pilot.html`,
  replace the form with a short note and a button that links to the Google Form.
- **Another approved form service:** give the `<form>` in `sections/pilot.html` the service's
  `action` address and `method="post"`, and remove the line in `js/pilot-form.js` that stops sending.

Whichever option you choose, also:

- update the "not connected" notes in `sections/pilot.html` and `js/pilot-form.js`
- update `privacy.html` to say who receives the answers and why
- update `tests/test_pilot_form.py`, which checks on purpose that nothing is sent today

## 7. If something goes wrong

- **The preview shows an old version:** wait two minutes and refresh with Ctrl+F5. The repository's
  **Actions** tab shows each "pages build and deployment" run and whether it succeeded.
- **A change broke the page:** every module is its own commit, so a change can be undone with
  `git revert <commit id>` followed by `git push`. The preview updates on its own.
