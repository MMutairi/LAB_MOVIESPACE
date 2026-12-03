(function () {

    "use strict";

    const STORAGE_KEY = "moviespace-theme";
    const DEFAULT_THEME = "dark";

    const root = document.documentElement;


    // GET SAVED THEME

    function getSavedTheme() {

        try {

            const savedTheme = localStorage.getItem(STORAGE_KEY);

            if (savedTheme === "dark" || savedTheme === "light") {
                return savedTheme;
            }

        } catch (error) {

            console.warn("Unable to load saved theme.");

        }

        return DEFAULT_THEME;

    }


    // SAVE THEME

    function saveTheme(theme) {

        try {

            localStorage.setItem(STORAGE_KEY, theme);

        } catch (error) {

            console.warn("Unable to save theme.");

        }

    }


    // UPDATE THEME ICON

    function updateThemeIcon(theme) {

        const themeToggle = document.getElementById("themeToggle");
        const themeIcon = document.getElementById("themeIcon");

        if (!themeToggle || !themeIcon) {
            return;
        }

        if (theme === "dark") {

            themeIcon.className = "bi bi-sun";

            themeToggle.setAttribute(
                "aria-label",
                "Switch to light mode"
            );

            themeToggle.title = "Switch to light mode";

        } else {

            themeIcon.className = "bi bi-moon-stars";

            themeToggle.setAttribute(
                "aria-label",
                "Switch to dark mode"
            );

            themeToggle.title = "Switch to dark mode";

        }

    }


    // APPLY THEME

    function applyTheme(theme) {

        if (theme !== "dark" && theme !== "light") {
            theme = DEFAULT_THEME;
        }

        root.setAttribute("data-bs-theme", theme);

        const themeColor = document.querySelector(
            'meta[name="theme-color"]'
        );

        if (themeColor) {

            themeColor.setAttribute(
                "content",
                theme === "dark" ? "#090b10" : "#f1f5f9"
            );

        }

        updateThemeIcon(theme);

    }


    // TOGGLE THEME

    function toggleTheme() {

        const currentTheme = root.getAttribute(
            "data-bs-theme"
        );

        const newTheme = currentTheme === "dark"
            ? "light"
            : "dark";

        applyTheme(newTheme);
        saveTheme(newTheme);

    }


    // INITIALIZE THEME BEFORE PAGE RENDER

    applyTheme(getSavedTheme());


    // INITIALIZE THEME BUTTON

    document.addEventListener("DOMContentLoaded", function () {

        const currentTheme = root.getAttribute(
            "data-bs-theme"
        );

        applyTheme(currentTheme);

        const themeToggle = document.getElementById(
            "themeToggle"
        );

        if (themeToggle) {

            themeToggle.addEventListener(
                "click",
                toggleTheme
            );

        }

    });


    // SYNCHRONIZE THEME ACROSS BROWSER TABS

    window.addEventListener("storage", function (event) {

        if (event.key === STORAGE_KEY || event.key === null) {

            applyTheme(getSavedTheme());

        }

    });

})();