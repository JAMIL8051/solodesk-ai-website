/**
 * Entry point.
 * Starts the navigation, fills the page sections from sections/, then loads
 * each content file in data/ and renders its part of the page. Parts load
 * independently, so one missing file never blanks the rest of the page.
 */
import { renderPlanOptions, wireCalculator } from "./calculator.js";
import { wireChoices } from "./choices.js";
import { initNav } from "./nav.js";
import { wirePilotForm } from "./pilot-form.js";
import {
  renderChoiceDemo, renderConversation, renderMode, renderOwnerOutcome, renderReport, renderSms, renderWorkflow,
} from "./render-demos.js";
import { renderCheckList, renderFeatureCards } from "./render-features.js";
import { renderAreas, renderContacts, renderIndustryCards, renderPlans, renderQuestions } from "./render-sections.js";
import { choiceResponse, renderCards, renderChips, renderHeroDemo } from "./render.js";
import { loadSections, scrollToHash } from "./sections.js";

document.documentElement.classList.add("js");
initNav();

async function loadJson(path) {
  const response = await fetch(path);
  if (!response.ok) throw new Error(`Could not load ${path} (${response.status})`);
  return response.json();
}

/** Replace the brand name everywhere it is marked with data-brand, and in the tab title. */
function applyBrand(name) {
  const elements = document.querySelectorAll("[data-brand]");
  const previous = elements.length ? elements[0].textContent : "";
  elements.forEach((element) => {
    element.textContent = name;
  });
  if (previous) document.title = document.title.replace(previous, name);
}

function fill(selector, html) {
  const target = document.querySelector(selector);
  if (target) target.innerHTML = html;
  return target;
}

/** Render the simulated call card and make the owner choices respond. */
function mountHeroDemo(demo) {
  const container = fill("[data-hero-demo]", renderHeroDemo(demo));
  if (!container) return;
  const status = container.querySelector("[data-demo-status]");
  wireChoices(container, (id) => {
    status.textContent = choiceResponse(demo, id);
  });
}

/** Render one choice demo, wire its buttons and show its first choice. */
function mountChoiceDemo(name, demo, badge, renderOutput, extra = "") {
  const root = fill(`[data-demo="${name}"]`, renderChoiceDemo(demo, badge, extra));
  if (!root) return;
  const output = root.querySelector("[data-demo-output]");
  const choose = wireChoices(root, (id) => {
    const choice = demo.choices.find((item) => item.id === id);
    output.innerHTML = choice ? renderOutput(choice) : "";
  });
  choose(demo.choices[0].id);
}

function mountDemos(data) {
  fill("[data-workflow]", renderWorkflow(data.workflow));
  mountChoiceDemo("receptionist", data.receptionist, data.badge, renderConversation);
  mountChoiceDemo("owner", data.owner, data.badge, renderOwnerOutcome, renderSms(data.owner.message));
  mountChoiceDemo("modes", data.modes, data.badge, renderMode);
  fill('[data-demo="report"]', renderReport(data.report));
}

function mountIndustries(data) {
  fill("[data-industries]", renderIndustryCards(data.industries));
  const choices = data.industries.map((industry) => ({ ...industry, label: industry.title }));
  mountChoiceDemo("industry", { ...data.selector, choices }, data.badge, renderQuestions);
}

function mountPricing(data) {
  fill("[data-plans]", renderPlans(data.plans));
  fill("[data-plan-options]", renderPlanOptions(data.plans, data.calculatorPlan));
  const form = document.querySelector("[data-calculator]");
  if (form) wireCalculator(form);
}

function mountImpact(data) {
  fill("[data-goals]", renderCheckList(data.goals));
  fill("[data-areas]", renderAreas(data.areas));
  fill("[data-principles]", renderCheckList(data.principles));
}

function mountProblems(data) {
  fill("[data-problems]", renderCards(data.problems));
  fill("[data-customer-types]", renderChips(data.customerTypes));
}

function mountSolution(data) {
  fill("[data-capabilities]", renderCards(data.capabilities));
  fill("[data-signature-features]", renderFeatureCards(data.signature));
  fill("[data-standard-features]", renderCheckList(data.standard));
}

/** Each data file and the function that renders it. `fallback` shows a note if it fails. */
const PARTS = [
  { path: "data/site.json", mount: (site) => applyBrand(site.brandName) },
  { path: "data/problems.json", mount: mountProblems },
  { path: "data/hero-demo.json", mount: mountHeroDemo, fallback: "[data-hero-demo]" },
  { path: "data/solution.json", mount: mountSolution },
  { path: "data/demos.json", mount: mountDemos, fallback: "[data-demo-grid]" },
  { path: "data/industries.json", mount: mountIndustries, fallback: '[data-demo="industry"]' },
  { path: "data/pricing.json", mount: mountPricing, fallback: "[data-calc-result]" },
  { path: "data/impact.json", mount: mountImpact },
  { path: "data/about.json", mount: (data) => fill("[data-themes]", renderCards(data.themes)) },
  { path: "data/contact.json", mount: (data) => fill("[data-contacts]", renderContacts(data.categories)) },
];

const LOAD_ERROR = '<p class="placeholder-note">This simulated example could not be loaded.</p>';

function loadPart({ path, mount, fallback }) {
  return loadJson(path)
    .then(mount)
    .catch((error) => {
      console.error(error);
      if (fallback) fill(fallback, LOAD_ERROR);
    });
}

/** Sections first (they hold the containers), then every data part in parallel. */
async function start() {
  await loadSections();
  const pilotForm = document.querySelector("[data-pilot-form]");
  if (pilotForm) wirePilotForm(pilotForm);
  await Promise.all(PARTS.map(loadPart));
  scrollToHash();
}

start();
