/**
 * Shared behaviour for every simulated demo: a group of [data-choice]
 * buttons where exactly one can be chosen at a time.
 */

/**
 * Make the [data-choice] buttons inside `root` act as a single-choice picker.
 * The chosen button gets aria-pressed="true", the others "false", and
 * `onChoose` receives the chosen id. Returns `choose(id)` so a demo can
 * show a starting choice.
 */
export function wireChoices(root, onChoose) {
  const choose = (id) => {
    root.querySelectorAll("[data-choice]").forEach((button) => {
      button.setAttribute("aria-pressed", String(button.dataset.choice === id));
    });
    onChoose(id);
  };

  root.addEventListener("click", (event) => {
    const button = event.target.closest("[data-choice]");
    if (button && root.contains(button)) choose(button.dataset.choice);
  });

  return choose;
}
