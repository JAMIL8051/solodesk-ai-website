/**
 * Pure functions for the "Our Solution" and "Features" sections.
 * Like render.js, they only build HTML strings, and every value from a
 * data file is escaped before it is inserted.
 */
import { escapeHtml, icon } from "./render.js";

/** Label shown on the features the client wants to lead with. */
const CORE_LABEL = "Core focus";

/** Small pill labels inside a card, such as the availability modes. */
function renderModes(modes = []) {
  if (!modes.length) return "";
  const items = modes.map((mode) => `<li class="tag tag--quiet">${escapeHtml(mode)}</li>`).join("");
  return `<ul class="tag-list" role="list" aria-label="Modes">${items}</ul>`;
}

/** One signature feature card. Core features get a highlighted style and label. */
function renderFeatureCard(feature) {
  const tag = feature.core ? `<span class="tag">${CORE_LABEL}</span>` : "";
  const modifier = feature.core ? " card--core" : "";
  const modes = renderModes(feature.modes);
  return `
      <li class="card${modifier}">
        <div class="card__top">
          <span class="card__icon">${icon(feature.icon)}</span>
          ${tag}
        </div>
        <h3 class="card__title">${escapeHtml(feature.title)}</h3>
        <p>${escapeHtml(feature.text)}</p>
        ${modes}
      </li>`;
}

/** Signature feature cards, core features first, then the rest in data order. */
export function renderFeatureCards(features) {
  const core = features.filter((feature) => feature.core);
  const others = features.filter((feature) => !feature.core);
  return [...core, ...others].map(renderFeatureCard).join("");
}

/** A list of short items, each with a check mark. */
export function renderCheckList(items) {
  return items
    .map((item) => `<li class="check-list__item">${icon("check")}<span>${escapeHtml(item)}</span></li>`)
    .join("");
}
