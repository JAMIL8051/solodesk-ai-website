/**
 * The pilot interest form.
 * It is not connected to any form service yet. It checks the answers in the
 * browser and then says plainly that nothing was sent or saved.
 */

/** Shown after a complete submission. It must never suggest the answers were received. */
export const NOT_SENT =
  "Thank you. Your answers are complete. Pilot sign-up is not open yet, so nothing was sent or saved.";

/** Shown when the value is there but in the wrong shape, by input type. */
const FORMAT_ERRORS = {
  email: "Enter an email address, such as name@example.ca.",
  tel: "Enter a phone number with at least 7 digits. Spaces, brackets and dashes are fine.",
};

/** The error message for one field, or "" when its answer is fine. */
function fieldError(field) {
  if (field.validity.valid) return "";
  if (field.validity.valueMissing) return field.dataset.error;
  return FORMAT_ERRORS[field.type] || field.dataset.error || "Check this answer.";
}

/** The message element under a field, created the first time it is needed. */
function messageFor(field) {
  const id = `${field.id}-error`;
  let message = field.ownerDocument.getElementById(id);
  if (!message) {
    message = field.ownerDocument.createElement("p");
    message.id = id;
    message.className = "field__error";
    field.closest(".field").append(message);
    const described = field.getAttribute("aria-describedby");
    field.setAttribute("aria-describedby", described ? `${described} ${id}` : id);
  }
  return message;
}

/** Show or clear one field's error. Returns true when the field has a problem. */
function check(field) {
  const text = fieldError(field);
  if (!text && !field.hasAttribute("aria-invalid")) return false;
  const message = messageFor(field);
  message.textContent = text;
  message.hidden = !text;
  if (text) field.setAttribute("aria-invalid", "true");
  else field.removeAttribute("aria-invalid");
  return Boolean(text);
}

function summary(count) {
  return `Please check ${count} ${count === 1 ? "answer" : "answers"} in the form above.`;
}

/**
 * After an answer changes, the last result may be out of date. Update the count
 * of answers still flagged, or clear the line so it never says "complete" wrongly.
 */
function refreshStatus(status, fields) {
  const flagged = fields.filter((field) => field.hasAttribute("aria-invalid")).length;
  if (status.dataset.state === "error" && flagged) {
    status.textContent = summary(flagged);
  } else if (status.dataset.state) {
    status.textContent = "";
    delete status.dataset.state;
  }
}

/** Check every answer on submit, and re-check a field as soon as it changes. */
export function wirePilotForm(form) {
  const fields = [...form.querySelectorAll("input, select, textarea")];
  const status = form.querySelector("[data-form-status]");

  form.addEventListener("submit", (event) => {
    event.preventDefault(); // nothing is sent anywhere
    const invalid = fields.filter(check);
    status.dataset.state = invalid.length ? "error" : "done";
    status.textContent = invalid.length ? summary(invalid.length) : NOT_SENT;
    if (invalid.length) invalid[0].focus();
  });

  form.addEventListener("change", (event) => {
    if (event.target.hasAttribute("aria-invalid")) check(event.target);
    refreshStatus(status, fields);
  });
}
