/**
 * Mobile navigation.
 * The menu button opens and closes the menu panel. The panel also
 * closes when a link is chosen, when Escape is pressed, and when the
 * screen grows to the desktop layout (keep in step with header.css).
 */
const DESKTOP_QUERY = "(min-width: 80rem)";

export function initNav(doc = document, win = window) {
  const toggle = doc.querySelector(".nav-toggle");
  const nav = doc.getElementById("site-nav");
  if (!toggle || !nav) return;

  const isOpen = () => toggle.getAttribute("aria-expanded") === "true";
  const setOpen = (open) => {
    toggle.setAttribute("aria-expanded", String(open));
    nav.classList.toggle("is-open", open);
  };

  toggle.addEventListener("click", () => setOpen(!isOpen()));

  nav.addEventListener("click", (event) => {
    if (event.target.closest("a")) setOpen(false);
  });

  doc.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && isOpen()) {
      setOpen(false);
      toggle.focus();
    }
  });

  const desktop = win.matchMedia(DESKTOP_QUERY);
  const closeOnDesktop = (event) => {
    if (event.matches) setOpen(false);
  };
  // Safari before version 14 only has the older addListener method.
  if (desktop.addEventListener) desktop.addEventListener("change", closeOnDesktop);
  else desktop.addListener(closeOnDesktop);
}
