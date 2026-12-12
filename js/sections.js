/**
 * Page sections after the problem section live in sections/<name>.html,
 * so every file stays small and easy to edit. index.html keeps an empty
 * <section data-section="name"> shell for each one (with its id, so menu
 * links always work), and this module fills the shells.
 */
const SECTION_DIR = "sections";
const LOAD_ERROR = '<div class="container"><p class="placeholder-note">This section could not be loaded.</p></div>';

async function loadSection(shell) {
  const path = `${SECTION_DIR}/${shell.dataset.section}.html`;
  try {
    const response = await fetch(path);
    if (!response.ok) throw new Error(`Could not load ${path} (${response.status})`);
    shell.innerHTML = await response.text();
  } catch (error) {
    console.error(error);
    shell.innerHTML = LOAD_ERROR;
  }
}

/** Fill every section shell. Resolves when all of them are done, even if one fails. */
export function loadSections(doc = document) {
  return Promise.all([...doc.querySelectorAll("[data-section]")].map(loadSection));
}

/**
 * When the page is opened with a link such as #pricing, the browser scrolls
 * before the sections are filled. Scroll again once the content is in place.
 */
export function scrollToHash(doc = document) {
  const id = hashId(doc.location.hash);
  const target = id && doc.getElementById(id);
  if (!target) return;
  const root = doc.documentElement;
  root.style.scrollBehavior = "auto"; // jump straight there; smooth scrolling is for clicks
  target.scrollIntoView();
  root.style.removeProperty("scroll-behavior");
}

/** The id in a link such as #pricing. A badly encoded link is used as typed. */
function hashId(hash) {
  try {
    return decodeURIComponent(hash.slice(1));
  } catch (error) {
    return hash.slice(1);
  }
}
