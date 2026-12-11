/**
 * Pure functions for the "How It Works" section and its simulated demos.
 * Every demo card has the same shape: a title, a "Simulated" badge, a short
 * intro, a row of choices and an output area that screen readers announce
 * when it changes. Every value from a data file is escaped.
 */
import { renderCheckList } from "./render-features.js";
import { escapeHtml } from "./render.js";

/** Who is speaking in a simulated call, and the style used for that line. */
const SPEAKERS = {
  AI: { label: "AI assistant", modifier: "ai" },
  Caller: { label: "Caller", modifier: "caller" },
};

/** The proposed workflow as numbered steps. */
export function renderWorkflow(steps) {
  return steps.map((step) => `<li class="workflow__step">${escapeHtml(step)}</li>`).join("");
}

/** Title and badge row shared by every demo card. */
function renderDemoHeader(title, badge) {
  return `
      <div class="demo-card__header">
        <h4 class="demo-card__title">${escapeHtml(title)}</h4>
        <span class="demo-badge">${escapeHtml(badge)}</span>
      </div>`;
}

function renderChoiceButtons(choices) {
  return choices
    .map(
      (choice) =>
        `<button class="btn btn--small btn--secondary" type="button" data-choice="${escapeHtml(choice.id)}" aria-pressed="false">${escapeHtml(choice.label)}</button>`,
    )
    .join("");
}

/**
 * A demo card with a row of choices and an empty output area.
 * `extra` is already-built HTML shown between the intro and the choices.
 */
export function renderChoiceDemo(demo, badge, extra = "") {
  return `
    <article class="demo-card demo-panel">
      ${renderDemoHeader(demo.title, badge)}
      <p class="demo-panel__intro">${escapeHtml(demo.intro)}</p>
      ${extra}
      <div class="demo-choices" role="group" aria-label="${escapeHtml(demo.prompt)}">${renderChoiceButtons(demo.choices)}</div>
      <div class="demo-output" aria-live="polite" data-demo-output></div>
    </article>`;
}

/** The transcript of one simulated call. */
export function renderConversation(choice) {
  const lines = choice.lines
    .map((line) => {
      const speaker = SPEAKERS[line.who] || SPEAKERS.Caller;
      return `<li class="transcript__line transcript__line--${escapeHtml(speaker.modifier)}"><span class="transcript__who">${escapeHtml(speaker.label)}</span>${escapeHtml(line.text)}</li>`;
    })
    .join("");
  return `
      <p class="demo-output__label">${escapeHtml(choice.business)}</p>
      <ol class="transcript" role="list">${lines}</ol>`;
}

/** The text message the owner receives about a new request. */
export function renderSms(message) {
  return `<p class="sms"><span class="sms__from">Text from your assistant</span>${escapeHtml(message)}</p>`;
}

/** The owner's reply and the simulated steps that follow it. */
export function renderOwnerOutcome(choice) {
  return `
      <p class="sms sms--owner"><span class="sms__from">Your reply</span>${escapeHtml(choice.reply)}</p>
      <p class="demo-output__label">What happens next</p>
      <ul class="outcome-steps" role="list">${renderCheckList(choice.steps)}</ul>`;
}

/** What callers hear, and what the assistant does, in one availability mode. */
export function renderMode(choice) {
  return `
      <dl class="mode-result">
        <div><dt>Callers hear</dt><dd class="mode-result__quote">“${escapeHtml(choice.greeting)}”</dd></div>
        <div><dt>What the assistant does</dt><dd>${escapeHtml(choice.behaviour)}</dd></div>
      </dl>`;
}

/** The sample weekly report, with illustrative numbers only. */
export function renderReport(report) {
  const metrics = report.metrics
    .map((metric) => `<div class="report__metric"><dt>${escapeHtml(metric.label)}</dt><dd>${escapeHtml(metric.value)}</dd></div>`)
    .join("");
  return `
    <article class="demo-card demo-panel">
      ${renderDemoHeader(report.title, report.badge)}
      <dl class="report">${metrics}</dl>
      <p class="demo-panel__intro small">${escapeHtml(report.note)}</p>
    </article>`;
}
