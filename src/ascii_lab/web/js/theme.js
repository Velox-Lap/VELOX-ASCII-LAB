// สีและขนาดตัวอักษรของช่องแสดงผล
const preview = document.getElementById("preview");
const themeButtons = document.querySelectorAll("[data-theme]");
const load = (key) => { try { return localStorage.getItem(key); } catch { return null; } };
const save = (key, value) => { try { localStorage.setItem(key, value); } catch {} };

function setTheme(name) {
  preview.dataset.skin = name;
  themeButtons.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.theme === name)));
  save("ascii-theme", name);
}
function setZoom(size) {
  preview.style.setProperty("--art-size", size + "px");
  save("ascii-zoom", size);
}
themeButtons.forEach((b) => b.addEventListener("click", () => setTheme(b.dataset.theme)));
const zoom = document.getElementById("zoom");
zoom.addEventListener("input", () => setZoom(zoom.value));
zoom.value = load("ascii-zoom") || zoom.value;
setZoom(zoom.value);
setTheme(load("ascii-theme") || "green");
