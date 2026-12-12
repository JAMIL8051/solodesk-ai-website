# SoloDesk AI Website: Architecture (High-Level)

> Source: the client requirements brief (kept outside this repository).
> "SoloDesk AI" is a temporary working name. Every product capability is **proposed** or **in development**.

## 1. What we are building

A **lightweight, responsive, static marketing website** for a proposed AI receptionist and business assistant for Canadian microbusinesses (0–5 employees).
Audiences: business owners, pilot customers, government and innovation bodies, investors, partners.

## 2. Hard constraints

| Area | Rule |
|---|---|
| Stack | HTML5, CSS3, vanilla JavaScript. No framework, no build step |
| Backend | None. No paid APIs, no live AI, no checkout or payments |
| Demos | Run in the browser on fictional data, each labelled **"Simulated"** |
| Content | No invented people, testimonials, endorsements, certifications or results |
| Editing | A beginner can edit it, and the brand name can be swapped in one place |
| Quality | WCAG 2.2 AA practices, fast loading, works on desktop, tablet and mobile |
| Hosting | GitHub Pages today; Cloudflare Pages planned for launch (see PUBLISHING.md) |
| CI/CD | GitHub Actions runs the unit tests on every push and pull request; GitHub Pages republishes `dev` |

## 3. System overview

```
        Visitor (desktop / tablet / mobile)
                     │
                     ▼
        ┌───────────────────────────┐
        │   Cloudflare Pages (CDN)  │  ← deploys from the GitHub repo
        └─────────────┬─────────────┘
                      ▼
   ┌───────────────────────────────────────────┐
   │             Static website                │
   │                                           │
   │  HTML (content)  CSS (design)  JS (logic) │
   │        │              │            │      │
   │        │              │    ┌───────┴────┐ │
   │        │              │    │ Demo engine│ │
   │        │              │    │ + fictional│ │
   │        │              │    │   data     │ │
   │        │              │    └────────────┘ │
   └───────────────────────────────────────────┘
                      │
                      ▼ (future, optional)
        External form service (e.g. Google Forms)
```

The site runs entirely in the browser. The only planned outside link is the pilot form, which starts unconnected and says so on the page.

## 4. Layers

| Layer | Responsibility |
|---|---|
| **Content (HTML)** | Semantic page structure and all copy, with a logical heading order |
| **Design (CSS)** | Design tokens (colours, fonts, spacing), layout, components, responsive rules |
| **Behaviour (JS)** | Mobile menu, interactive demos, calculator, form handling, brand-name injection |
| **Data (JS)** | Fictional demo scripts, industry intake questions, plan data, site config |
| **Assets** | Inline or local SVG icons and image placeholders only. No external image URLs |

## 5. Folder layout

```
/
├── index.html            # page shell: head, header, hero, problems, footer
├── sections/             # one HTML fragment per later section, loaded by js/sections.js
├── privacy.html          # privacy notice
├── terms.html            # terms of use
├── css/
│   ├── tokens.css        # colours, fonts, spacing
│   ├── base.css          # reset, typography, accessibility (focus and contrast)
│   └── components/       # one file per component: nav, hero, cards, demos, pricing, forms
├── js/
│   ├── main.js           # boot: loads sections and data, renders them, starts demos
│   ├── sections.js       # fills section shells from sections/
│   ├── site.js           # shared by every page: data loading and brand name
│   ├── choices.js        # shared single-choice behaviour for demos
│   ├── nav.js            # mobile menu
│   └── render*.js        # pure functions: data → escaped HTML, one file per area
├── data/                 # JSON content: site config (brand name, labels), problems, demo scripts
├── assets/icons/         # favicon and SVG icon sprite
└── tests/                # Python unittest suite (stdlib only)
```

Every source file is kept to 155 lines or fewer so it is easy to review. A test enforces this.

## 6. Page map (`index.html` sections)

`Home (hero)` → `Problems` → `Our Solution` → `Features` → `Industries` → `How It Works + Demos` → `Pricing` → `Canadian Impact` → `Technology & Trust` → `Pilot Program` → `About Us` → `Contact` → `Footer (Privacy, Terms, status disclosure)`

Primary call to action: **Join Our Pilot Program**. Secondary: **Explore Our Technology**.

## 7. Demo engine (client-side only)

Each demo follows the same pattern: **data file → small JS module → card on the page with a "Simulated" badge**.

| Demo | Input | Output |
|---|---|---|
| AI Receptionist | Pick an inquiry | Scripted conversation |
| Owner SMS | Accept / Reschedule / More info / Decline | Workflow response |
| Availability Modes | Pick a mode | Greeting and behaviour |
| Industry Selector | Pick an industry | Sample intake questions |
| Savings Calculator | Hours, hourly value, plan cost | Hypothetical monthly and annual value |
| Productivity Report | (static) | Illustrative metrics |

## 8. Cross-cutting concerns

- **Status honesty:** a shared label set (`Proposed`, `In development`, `Simulated`, `Preliminary pricing`) defined in `data/site.json` and used everywhere.
- **Accessibility:** keyboard-operable controls, visible focus, contrast-checked palette, alt text, labelled forms. No certification claim.
- **Performance:** no frameworks, system font fallbacks, SVG only, minimal and restrained animation.
- **Replaceability:** brand name, contact details and prices live in config and data files, not scattered through the copy.

## 9. Delivery stages

1. Wireframe and visual design → **approval checkpoint**
2. Navigation, hero, problems
3. Solution and features
4. Interactive demos
5. Pricing, Canadian impact, technology
6. Pilot form, About, Contact
7. Responsive design, accessibility and QA pass
8. Publish (GitHub → Cloudflare Pages)
