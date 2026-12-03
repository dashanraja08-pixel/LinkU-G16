
// LINKU THEME SWITCHER

const themeToggle = document.getElementById("themeToggle");

// Load previously saved theme
const savedTheme = localStorage.getItem("linku-theme") || "light";

// Apply theme
document.body.setAttribute("data-theme", savedTheme);

// Update toggle icon
function updateThemeIcon(theme) {
    if (themeToggle) {
        themeToggle.textContent = theme === "dark" ? "🌙" : "☀️";
    }
}

updateThemeIcon(savedTheme);

// Toggle between light and dark mode
if (themeToggle) {
    themeToggle.addEventListener("click", function () {

        const currentTheme = document.body.getAttribute("data-theme");

        const newTheme = currentTheme === "dark" ? "light" : "dark";

        document.body.setAttribute("data-theme", newTheme);

        localStorage.setItem("linku-theme", newTheme);

        updateThemeIcon(newTheme);
    });
}
