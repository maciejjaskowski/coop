const PAGE_LANGUAGE_KEY = "interactive-doc-lang";
const PAGE_BASE_LANGUAGE = "en";
const PAGE_PLACEHOLDER_PATTERN = /\{(\w+)\}/g;
const PAGE_BINDINGS = [
  { attribute: "data-i18n-text", apply: (element, text) => { element.textContent = text; } },
  { attribute: "data-i18n-title", apply: (element, text) => element.setAttribute("title", text) },
  { attribute: "data-i18n-placeholder", apply: (element, text) => element.setAttribute("placeholder", text) },
  { attribute: "data-i18n-aria-label", apply: (element, text) => element.setAttribute("aria-label", text) },
];

function storedPageLanguage() {
  try {
    return localStorage.getItem(PAGE_LANGUAGE_KEY);
  } catch (error) {
    return null;
  }
}

function writePageLanguage(language) {
  try {
    localStorage.setItem(PAGE_LANGUAGE_KEY, language);
  } catch (error) {
    console.warn("UI language cannot be saved", error);
  }
}

function supportedPageLanguage(languageTag) {
  const primary = String(languageTag || "").toLowerCase().split("-")[0];
  return Object.hasOwn(MESSAGE_CATALOGS, primary) ? primary : null;
}

function pageLanguage() {
  return supportedPageLanguage(storedPageLanguage()) || supportedPageLanguage(navigator.language) || PAGE_BASE_LANGUAGE;
}

function t(key, params = {}) {
  const language = [pageLanguage(), PAGE_BASE_LANGUAGE].find(candidate => Object.hasOwn(MESSAGE_CATALOGS[candidate], key));
  if (!language) return key;
  return MESSAGE_CATALOGS[language][key].replace(PAGE_PLACEHOLDER_PATTERN, (placeholder, name) => (Object.hasOwn(params, name) ? params[name] : placeholder));
}

function applyPageMessages(root = document) {
  document.documentElement.lang = pageLanguage();
  for (const { attribute, apply } of PAGE_BINDINGS) {
    root.querySelectorAll(`[${attribute}]`).forEach(element => apply(element, t(element.getAttribute(attribute))));
  }
}
