# SoloDesk AI Website

A lightweight, responsive marketing website for **SoloDesk AI**, a proposed AI receptionist
and personal business assistant for Canadian independent business owners.

**Live site:** https://jamil8051.github.io/solodesk-ai/ (published from the `dev` branch by GitHub Pages)

[![CI](https://github.com/JAMIL8051/solodesk-ai/actions/workflows/ci.yml/badge.svg?branch=dev)](https://github.com/JAMIL8051/solodesk-ai/actions/workflows/ci.yml)

> **Product status:** SoloDesk AI is a working name, and the product is **in development**.
> Every feature, workflow and price on this site is proposed and subject to pilot validation.
> All demonstrations are simulated and use fictional data.

## Tech stack

- HTML5, CSS3 and vanilla JavaScript (ES modules)
- No framework, no build step, no paid APIs, no live AI
- Tests: Python 3 standard library (`unittest`), no installs needed
- CI/CD: GitHub Actions runs the tests on every push and pull request; GitHub Pages republishes `dev`
- Hosting: GitHub Pages today; Cloudflare Pages planned for launch

## Project structure

```
/
├── .github/workflows/ci.yml  # CI: runs the unit tests on every push and pull request
├── index.html              # page shell: head, header, hero, problems, footer
├── sections/               # one HTML file per later section, loaded into index.html
├── privacy.html            # privacy notice: what the site does with information
├── terms.html              # terms of use: how to read the site
├── css/
│   ├── tokens.css          # design tokens: colours, type, spacing, motion
│   ├── base.css            # reset, typography, layout and accessibility helpers
│   └── components/         # buttons, header, hero, cards, features, demos, pricing, trust, forms, footer
├── js/
│   ├── main.js             # entry point: loads sections and data, renders them
│   ├── sections.js         # fills the section shells from sections/
│   ├── site.js             # shared by every page: loads data and applies the brand name
│   ├── choices.js          # shared single-choice behaviour for every demo
│   ├── calculator.js       # productivity savings calculator
│   ├── pilot-form.js       # pilot interest form checks (not connected to any service yet)
│   ├── nav.js              # mobile menu
│   ├── render-features.js  # solution and feature sections
│   ├── render-demos.js     # how-it-works workflow and simulated demos
│   ├── render-sections.js  # industries, pricing, impact, technology and contact
│   └── render.js           # pure functions: data → escaped HTML
├── data/                   # JSON content: site config, problems, demos, features
├── assets/icons/           # favicon and SVG icon sprite
├── tests/                  # unittest suite
├── architecture.md         # high-level architecture overview
├── PUBLISHING.md           # step-by-step publishing and launch guide
└── README.md
```

See [architecture.md](architecture.md) for the full picture, and [PUBLISHING.md](PUBLISHING.md)
for how to publish, update and launch the site.

## Branches

- `main`: reviewed, approved code only
- `dev`: day-to-day development; merged into `main` after review

## Edit content

Most text that changes often lives in `data/`, not in the HTML:

- `data/site.json`: brand name (it updates every `<span data-brand>`) and status labels
- `data/problems.json`: problem cards and customer types
- `data/hero-demo.json`: the simulated call in the hero
- `data/solution.json`: the six capabilities, signature features and standard features
- `data/demos.json`: the workflow steps and the simulated demos (calls, owner texts, modes, report)
- `data/industries.json`: industry cards and the sample intake questions
- `data/pricing.json`: plans, prices and voice minutes (also used by the calculator)
- `data/impact.json`: Canadian impact goals, development areas and their status, trust principles
- `data/about.json`: the five themes in the About section
- `data/contact.json`: contact categories; add each verified email address here (blank shows "Coming soon")
- `sections/*.html`: headings and introductions of each section after the problem section

## Preview locally

The page loads ES modules and JSON, so open it through a web server rather than
double-clicking the file:

```bash
python3 -m http.server 8000
```

Then open <http://localhost:8000>.

## Run the tests

From the project root (Linux, macOS or WSL):

```bash
python3 -m unittest discover -s tests -v
```

The suite checks:

- design tokens (the brand palette and WCAG AA colour contrast)
- base and component CSS (tokens only, visible focus, reduced motion, touch targets)
- page structure and navigation (landmarks, headings, menu order, calls to action, a plain link list if scripts fail)
- content data (matches the client brief, icons, "simulated" labels, no unverifiable claims)
- section files (every shell has a file, headings line up, loaded before data)
- JavaScript modules (imports, data paths, escaping of every inserted value)
- pricing and calculator (brief prices, labelled fields, no checkout, honest result text)
- pilot form (brief fields in order, labels, no sensitive questions, nothing sent, honest message)
- about and contact (brief vision, themes and categories, no invented people, unverified emails labelled)
- privacy and terms pages, footer, no trackers or cookies, open to search engines
- publishing (one website address everywhere, relative links only, the guide names real files, CI runs these tests)
- the file-size rule below

## Build plan

The site is built and reviewed one module at a time.

| # | Module | Status |
|---|--------|--------|
| 1 | Foundation: page shell, design tokens, base styles | Done, in review |
| 2 | Header and navigation: brand config, mobile menu | Done, in review |
| 3 | Hero (with simulated call) and problem section | Done, in review |
| 4 | Our solution and features | Done, in review |
| 5 | Interactive demos (simulated) | Done, in review |
| 6 | Industries, pricing, Canadian impact, technology and trust | Done, in review |
| 7 | Pilot form, About and Contact | Done, in review |
| 8 | Footer, Privacy and Terms, responsive, accessibility and quality pass | Done, in review |
| 9 | Publish: client link and publishing guide | Done, in review |
| 10 | Production polish: finished wording, open to search engines, CI pipeline | Done, in review |
| 11 | Code review fixes: older browsers, script failures, form and calculator edge cases | Done, in review |

The client reviews the visual design after module 3, before the remaining modules are built.

## Conventions

- **Small files:** every source file stays at **155 lines or fewer**. A test enforces this.
- **Tokens only:** colours, sizes and motion are defined once in `css/tokens.css`.
  Other stylesheets use `var(--token)` and never contain raw colour values.
- **Replaceable brand:** the brand name in the page body is wrapped in `<span data-brand>`,
  so it can be changed in one place (`data/site.json`). The `<title>` and meta tags are edited
  by hand, because search engines read them before scripts run; a test checks they match.
- **Escaped content:** text from `data/` is always escaped before it reaches the page.
- **Honest content:** never invent people, testimonials, endorsements, certifications or results.
  Mark proposed features and simulations clearly.
- **Accessibility:** follow WCAG 2.2 AA practices: keyboard access, visible focus,
  sufficient contrast, meaningful labels and a logical heading order.
