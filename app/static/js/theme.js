const themeToggle = document.querySelector("#theme-toggle");
const themeToggleIcon = document.querySelector(".theme-toggle-icon");
const currentTheme = document.documentElement.dataset.theme || "light";

function applyTheme(theme) {
  const isDark = theme === "dark";
  document.documentElement.dataset.theme = theme;
  themeToggle.setAttribute("aria-pressed", isDark ? "true" : "false");
  themeToggle.setAttribute(
    "aria-label",
    isDark ? "ライトモードに切り替える" : "ダークモードに切り替える",
  );
  themeToggleIcon.textContent = isDark ? "☀" : "☾";
}

applyTheme(currentTheme);

themeToggle.addEventListener("click", () => {
  const nextTheme =
    document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  localStorage.setItem("theme", nextTheme);
  applyTheme(nextTheme);
});
