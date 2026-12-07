const HTML_ESCAPES = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
function escapeHtml(value) {
  return String(value == null ? "" : value).replace(/[&<>"']/g, c => HTML_ESCAPES[c]);
}
