/**
 * Shared by every page: load a data file and apply the brand name.
 * The home page uses these through main.js. The Privacy and Terms pages
 * call applySiteBrand() so the brand still changes in one place.
 * Search engines and link previews read the <title> and meta tags before any
 * script runs, so those are edited by hand. A test checks they use the brand.
 */
const SITE_DATA = "data/site.json";

export async function loadJson(path) {
  const response = await fetch(path);
  if (!response.ok) throw new Error(`Could not load ${path} (${response.status})`);
  return response.json();
}

/** Replace the brand name everywhere it is marked with data-brand, and in the tab title. */
export function applyBrand(name) {
  const elements = document.querySelectorAll("[data-brand]");
  const previous = elements.length ? elements[0].textContent : "";
  elements.forEach((element) => {
    element.textContent = name;
  });
  if (previous) document.title = document.title.replace(previous, name);
}

/** Load data/site.json and apply its brand name. The page keeps its default name if this fails. */
export async function applySiteBrand() {
  try {
    applyBrand((await loadJson(SITE_DATA)).brandName);
  } catch (error) {
    console.error(error);
  }
}
