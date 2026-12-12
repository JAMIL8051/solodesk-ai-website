/**
 * Pure functions that turn site data into HTML strings.
 * They never touch the page directly, which keeps them easy to check.
 * Every value that comes from a data file is escaped before it is inserted.
 */
const SPRITE = "assets/icons/sprite.svg";

/** Escape text so it is always shown as text and never run as HTML. */
export function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

/** An icon from the SVG sprite. Icons are decorative, so screen readers skip them. */
export function icon(name) {
  return `<svg class="icon" aria-hidden="true" focusable="false"><use href="${SPRITE}#${escapeHtml(name)}"></use></svg>`;
}

/** Simple cards with an icon, a title and a sentence: problems, capabilities and more. */
export function renderCards(cards) {
  return cards
    .map(
      (card) => `
      <li class="card">
        <span class="card__icon">${icon(card.icon)}</span>
        <h3 class="card__title">${escapeHtml(card.title)}</h3>
        <p>${escapeHtml(card.text)}</p>
      </li>`,
    )
    .join("");
}

/** Small pill labels, such as the list of customer types. */
export function renderChips(items) {
  return items.map((item) => `<li class="chip">${escapeHtml(item)}</li>`).join("");
}

/** One numbered step of the simulated call card. `body` is already-escaped HTML. */
function step(iconName, label, body) {
  return `
      <li class="demo-step">
        <span class="demo-step__icon">${icon(iconName)}</span>
        <div>
          <p class="demo-step__label">${escapeHtml(label)}</p>
          ${body}
        </div>
      </li>`;
}

/** The simulated call card shown in the hero. */
export function renderHeroDemo(demo) {
  const { call, summary, request, approval } = demo;
  const fields = request.fields
    .map((field) => `<div><dt>${escapeHtml(field.name)}</dt><dd>${escapeHtml(field.value)}</dd></div>`)
    .join("");
  const choices = approval.choices
    .map(
      (choice) =>
        `<button class="btn btn--small btn--secondary" type="button" data-choice="${escapeHtml(choice.id)}" aria-pressed="false">${escapeHtml(choice.label)}</button>`,
    )
    .join("");

  return `
    <article class="demo-card" aria-label="${escapeHtml(demo.badge)}: ${escapeHtml(demo.title)}">
      <div class="demo-card__header">
        <p class="demo-card__title">${escapeHtml(demo.title)}</p>
        <span class="demo-badge">${escapeHtml(demo.badge)}</span>
      </div>
      <ol class="demo-steps">
        ${step("phone", call.label, `<p class="demo-step__text"><strong>${escapeHtml(call.caller)}</strong></p>
          <p class="demo-step__text">${escapeHtml(call.detail)}</p>`)}
        ${step("message", summary.label, `<p class="demo-step__text">${escapeHtml(summary.text)}</p>`)}
        ${step("clipboard", request.label, `<dl class="demo-fields">${fields}</dl>`)}
        ${step("check", approval.label, `<p class="demo-step__text">${escapeHtml(approval.prompt)}</p>
          <div class="demo-choices" role="group" aria-label="${escapeHtml(approval.label)}">${choices}</div>
          <p class="demo-status" aria-live="polite" data-demo-status></p>`)}
      </ol>
    </article>`;
}

/** The simulated outcome for one owner choice, or an empty string if unknown. */
export function choiceResponse(demo, id) {
  const choice = demo.approval.choices.find((item) => item.id === id);
  return choice ? choice.response : "";
}
