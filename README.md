# SoloDesk AI Website

A lightweight, responsive marketing website for **SoloDesk AI**, a proposed AI receptionist
and personal business assistant for Canadian independent business owners.

> **Product status:** SoloDesk AI is a working name, and the product is **in development**.
> Every feature, workflow and price on this site is proposed and subject to pilot validation.
> All demonstrations are simulated and use fictional data.

## Tech stack

- HTML5, CSS3 and vanilla JavaScript
- No framework, no build step, no paid APIs, no live AI
- Tests: Python 3 standard library (`unittest`), no installs needed
- Hosting (planned): GitHub, deployed with Cloudflare Pages

## Project structure

```
/
├── index.html          # single page with anchored sections
├── css/
│   ├── tokens.css      # design tokens: colours, type, spacing, motion
│   └── base.css        # reset, typography, layout and accessibility helpers
├── js/                 # added from module 2
├── assets/icons/       # local SVG icons only
├── tests/              # unittest suite
├── architecture.md     # high-level architecture overview
└── README.md
```

See [architecture.md](architecture.md) for the full picture.

## Branches

- `main`: reviewed, approved code only
- `dev`: day-to-day development; merged into `main` after review

## Preview locally

Any static file server works. With Python:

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
- base CSS rules (tokens only, visible focus, reduced motion)
- page structure (landmarks, headings, unique ids, in-page links)
- the file-size rule below

## Build plan

The site is built and reviewed one module at a time.

| # | Module | Status |
|---|--------|--------|
| 1 | Foundation: page shell, design tokens, base styles | In review |
| 2 | Header and navigation: brand config, mobile menu | Planned |
| 3 | Hero and problem section | Planned |
| 4 | Our solution and features | Planned |
| 5 | Interactive demos (simulated) | Planned |
| 6 | Industries, pricing, Canadian impact, technology and trust | Planned |
| 7 | Pilot form, About, Contact, footer, Privacy and Terms | Planned |
| 8 | Responsive, accessibility and quality pass, then publish | Planned |

After module 3, the visual design is shown for approval before the remaining modules are built.

## Conventions

- **Small files:** every source file stays at **155 lines or fewer**. A test enforces this.
- **Tokens only:** colours, sizes and motion are defined once in `css/tokens.css`.
  Other stylesheets use `var(--token)` and never contain raw colour values.
- **Replaceable brand:** the brand name in the page body is wrapped in `<span data-brand>`,
  so it can be changed in one place.
- **Honest content:** never invent people, testimonials, endorsements, certifications or results.
  Mark proposed features and simulations clearly.
- **Accessibility:** follow WCAG 2.2 AA practices: keyboard access, visible focus,
  sufficient contrast, meaningful labels and a logical heading order.
