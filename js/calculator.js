/**
 * Productivity savings calculator.
 * Estimates the hypothetical value of the time an owner might save, minus
 * the plan price. It is not cash savings, and the page says so.
 * Everything runs in the browser: nothing typed here leaves the page.
 */
import { escapeHtml } from "./render.js";

const MONTHS_PER_YEAR = 12;
// Both digit limits are set: older browsers reject a maximum below the currency default of 2.
const CAD = new Intl.NumberFormat("en-CA", {
  style: "currency", currency: "CAD", minimumFractionDigits: 0, maximumFractionDigits: 0,
});

/** Turn a form value into an amount. Blanks, text and negative numbers count as zero. */
export function toAmount(value) {
  const number = Number(value);
  return Number.isFinite(number) && number > 0 ? number : 0;
}

/** Hypothetical monthly and annual net time value: hours × hourly value − plan price. */
export function netTimeValue(hours, rate, cost) {
  const monthly = toAmount(hours) * toAmount(rate) - toAmount(cost);
  return { monthly, annual: monthly * MONTHS_PER_YEAR };
}

/** A whole-dollar amount in Canadian dollars, such as "$1,200". */
export function formatCad(value) {
  return CAD.format(value);
}

/** Options for the plan picker. Each option's value is the plan's monthly price. */
export function renderPlanOptions(plans, selectedId) {
  return plans
    .map((plan) => {
      const selected = plan.id === selectedId ? " selected" : "";
      return `<option value="${escapeHtml(plan.price)}"${selected}>${escapeHtml(plan.name)}: ${escapeHtml(formatCad(plan.price))} per month</option>`;
    })
    .join("");
}

/** The two results, plus a plain note when the plan would cost more than the time saved. */
export function renderResult({ monthly, annual }) {
  const warning =
    monthly < 0 ? '<p class="small">At these numbers, the plan would cost more than the value of the time saved.</p>' : "";
  return `
      <p>Hypothetical monthly net time value: <strong>${escapeHtml(formatCad(monthly))}</strong></p>
      <p>Hypothetical annual net time value: <strong>${escapeHtml(formatCad(annual))}</strong></p>
      ${warning}`;
}

/** Shown instead of the figures when a number is above its field's limit. */
function renderOverLimit(maxHours, maxRate) {
  return `<p>Enter up to ${escapeHtml(maxHours)} hours and an hourly value of up to ${escapeHtml(formatCad(Number(maxRate)))} to see an estimate.</p>`;
}

/** Recalculate whenever a field changes. The form never submits anywhere. */
export function wireCalculator(form) {
  const result = form.querySelector("[data-calc-result]");
  const update = () => {
    const { hours, rate, cost } = form.elements;
    result.innerHTML = hours.validity.rangeOverflow || rate.validity.rangeOverflow
      ? renderOverLimit(hours.max, rate.max)
      : renderResult(netTimeValue(hours.value, rate.value, cost.value));
  };
  form.addEventListener("input", update);
  form.addEventListener("change", update);
  form.addEventListener("submit", (event) => event.preventDefault());
  update();
}
