/**
 * Entry point.
 * Starts the navigation, then loads the content files in data/ and
 * renders the data-driven parts of the page.
 */
import { initNav } from "./nav.js";
import { choiceResponse, renderChips, renderHeroDemo, renderProblems } from "./render.js";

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

async function start() {
  try {
    const [site, problems, demo] = await Promise.all([
      loadJson("data/site.json"),
      loadJson("data/problems.json"),
      loadJson("data/hero-demo.json"),
    ]);
    applyBrand(site.brandName);
    fill("[data-problems]", renderProblems(problems.problems));
    fill("[data-customer-types]", renderChips(problems.customerTypes));
    mountHeroDemo(demo);
  } catch (error) {
    console.error(error);
    fill("[data-hero-demo]", '<p class="placeholder-note">The simulated example could not be loaded.</p>');
  }
}

start();
