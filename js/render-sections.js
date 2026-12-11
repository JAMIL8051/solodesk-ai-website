/**
 * Pure functions for the Industries, Pricing, Canadian Impact, Technology
 * and Contact sections. Every value from a data file is escaped.
 */
import { formatCad } from "./calculator.js";
import { renderCheckList } from "./render-features.js";
import { escapeHtml, icon } from "./render.js";

/** Shown on every plan: prices are not final. */
const PRELIMINARY = "Preliminary";

/** Shown until a contact address is verified and added to data/contact.json. */
const PENDING_CONTACT = "To be confirmed";

/** One card per industry: a typical challenge and how the product could help. */
export function renderIndustryCards(industries) {
  return industries
    .map(
      (industry) => `
      <li class="card">
        <span class="card__icon">${icon(industry.icon)}</span>
        <h3 class="card__title">${escapeHtml(industry.title)}</h3>
        <p><strong class="card__label">The challenge</strong>${escapeHtml(industry.problem)}</p>
        <p><strong class="card__label">How it could help</strong>${escapeHtml(industry.help)}</p>
      </li>`,
    )
    .join("");
}

/** Sample intake questions for one industry: the output of the industry selector. */
export function renderQuestions(industry) {
  const items = industry.questions.map((question) => `<li>${escapeHtml(question)}</li>`).join("");
  return `
      <p class="demo-output__label">${escapeHtml(industry.title)}</p>
      <ol class="question-list">${items}</ol>`;
}

/** One card per plan. There is no checkout: every plan points to the pilot program. */
export function renderPlans(plans) {
  return plans
    .map((plan) => {
      const includes = plan.includes
        ? `<p class="plan__includes">Everything in ${escapeHtml(plan.includes)}, plus:</p>`
        : "";
      return `
      <li class="plan">
        <div class="card__top">
          <h3 class="plan__name">${escapeHtml(plan.name)}</h3>
          <span class="tag">${PRELIMINARY}</span>
        </div>
        <p class="plan__price"><span class="plan__amount">${escapeHtml(formatCad(plan.price))}</span> CAD per month</p>
        <p class="plan__minutes">${escapeHtml(plan.minutes)} voice minutes per month</p>
        ${includes}
        <ul class="check-list plan__features" role="list">${renderCheckList(plan.features)}</ul>
        <a class="btn btn--secondary plan__action" href="#pilot">Join Our Pilot Program</a>
      </li>`;
    })
    .join("");
}

/** Planned development areas, each with its current status. */
export function renderAreas(areas) {
  return areas
    .map(
      (area) =>
        `<li class="area"><span>${escapeHtml(area.name)}</span><span class="tag tag--quiet">${escapeHtml(area.status)}</span></li>`,
    )
    .join("");
}

/** One card per contact category. An empty email shows that it is not confirmed yet. */
export function renderContacts(categories) {
  return categories
    .map((category) => {
      const detail = category.email
        ? `<a href="mailto:${escapeHtml(category.email)}">${escapeHtml(category.email)}</a>`
        : `<span class="tag tag--quiet">${PENDING_CONTACT}</span>`;
      return `
      <li class="card">
        <span class="card__icon">${icon(category.icon)}</span>
        <h3 class="card__title">${escapeHtml(category.title)}</h3>
        <p>${escapeHtml(category.text)}</p>
        <p class="contact-detail"><span class="card__label">Email</span>${detail}</p>
      </li>`;
    })
    .join("");
}
