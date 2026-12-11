/**
 * Entry point.
 * Starts the navigation, then loads each content file in data/ and renders
 * its part of the page. Parts load independently, so one missing file never
 * blanks the rest of the page.
 */
import { initNav } from "./nav.js";
import { renderCheckList, renderFeatureCards } from "./render-features.js";
import { choiceResponse, renderCards, renderChips, renderHeroDemo } from "./render.js";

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

  container.addEventListener("click", (event) => {
    const button = event.target.closest("[data-choice]");
    if (!button) return;
    container.querySelectorAll("[data-choice]").forEach((choice) => {
      choice.setAttribute("aria-pressed", String(choice === button));
    });
    status.textContent = choiceResponse(demo, button.dataset.choice);
  });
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
];

const LOAD_ERROR = '<p class="placeholder-note">This simulated example could not be loaded.</p>';

PARTS.forEach(({ path, mount, fallback }) => {
  loadJson(path)
    .then(mount)
    .catch((error) => {
      console.error(error);
      if (fallback) fill(fallback, LOAD_ERROR);
    });
});
