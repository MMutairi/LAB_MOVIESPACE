"use strict";

document.addEventListener("DOMContentLoaded", function () {

    initializeNotifications();
    initializeMobileNavigation();
    initializeTooltips();
    initializeBackToTop();
    initializeLoadingButtons();
    initializeScrollReveal();

});


// NOTIFICATION MESSAGES

function initializeNotifications() {

    const notifications = document.querySelectorAll(
        ".notification-alert"
    );

    notifications.forEach(function (notification) {

        const isError = notification.classList.contains(
            "alert-danger"
        );

        const isWarning = notification.classList.contains(
            "alert-warning"
        );

        // Keep important messages visible.
        if (isError || isWarning) {
            return;
        }

        setTimeout(function () {

            if (!notification.isConnected) {
                return;
            }

            if (typeof bootstrap !== "undefined") {

                const alert = bootstrap.Alert.getOrCreateInstance(
                    notification
                );

                alert.close();

            } else {

                notification.remove();

            }

        }, 5000);

    });

}


// MOBILE NAVIGATION

function initializeMobileNavigation() {

    const navbar = document.getElementById("mainNavbar");

    if (!navbar || typeof bootstrap === "undefined") {
        return;
    }

    const navigationLinks = navbar.querySelectorAll(
        ".nav-link"
    );

    navigationLinks.forEach(function (link) {

        link.addEventListener("click", function () {

            if (
                window.innerWidth < 992 &&
                navbar.classList.contains("show")
            ) {

                const collapse = bootstrap.Collapse.getOrCreateInstance(
                    navbar,
                    {
                        toggle: false
                    }
                );

                collapse.hide();

            }

        });

    });

}


// BOOTSTRAP TOOLTIPS

function initializeTooltips() {

    if (typeof bootstrap === "undefined") {
        return;
    }

    const tooltipElements = document.querySelectorAll(
        '[data-bs-toggle="tooltip"]'
    );

    tooltipElements.forEach(function (element) {

        bootstrap.Tooltip.getOrCreateInstance(element);

    });

}


// BACK TO TOP BUTTON

function initializeBackToTop() {

    const button = document.createElement("button");

    button.type = "button";
    button.id = "backToTop";
    button.className = "back-to-top";

    button.setAttribute(
        "aria-label",
        "Back to top"
    );

    button.title = "Back to top";

    button.innerHTML = '<i class="bi bi-arrow-up"></i>';

    document.body.appendChild(button);


    function updateButtonVisibility() {

        button.classList.toggle(
            "visible",
            window.scrollY > 400
        );

    }


    window.addEventListener(
        "scroll",
        updateButtonVisibility,
        {
            passive: true
        }
    );


    button.addEventListener("click", function () {

        const reducedMotion = window.matchMedia(
            "(prefers-reduced-motion: reduce)"
        ).matches;

        window.scrollTo({
            top: 0,
            behavior: reducedMotion ? "instant" : "smooth"
        });

    });


    updateButtonVisibility();

}


// FORM LOADING BUTTONS

function initializeLoadingButtons() {

    const forms = document.querySelectorAll(
        'form[data-loading="true"]'
    );

    forms.forEach(function (form) {

        form.addEventListener("submit", function (event) {

            if (form.dataset.submitting === "true") {

                event.preventDefault();
                return;

            }

            if (event.defaultPrevented) {
                return;
            }

            const submitButton =
                event.submitter ||
                form.querySelector('button[type="submit"]');

            if (!submitButton) {
                return;
            }

            form.dataset.submitting = "true";

            submitButton.dataset.originalContent =
                submitButton.innerHTML;

            submitButton.setAttribute(
                "aria-disabled",
                "true"
            );

            submitButton.innerHTML = `
                <span class="space-spinner space-spinner-sm"
                      aria-hidden="true"></span>
                Processing...
            `;

        });

    });


    // Restore buttons when returning using browser navigation.
    window.addEventListener("pageshow", function () {

        forms.forEach(function (form) {

            delete form.dataset.submitting;

            const buttons = form.querySelectorAll(
                "[data-original-content]"
            );

            buttons.forEach(function (button) {

                button.innerHTML =
                    button.dataset.originalContent;

                button.removeAttribute("aria-disabled");

                delete button.dataset.originalContent;

            });

        });

    });

}


// SCROLL REVEAL ANIMATIONS

function initializeScrollReveal() {

    const elements = document.querySelectorAll(
        "[data-reveal]"
    );

    if (!elements.length) {
        return;
    }

    const reducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    ).matches;

    if (
        reducedMotion ||
        !("IntersectionObserver" in window)
    ) {
        return;
    }

    const observer = new IntersectionObserver(

        function (entries) {

            entries.forEach(function (entry) {

                if (!entry.isIntersecting) {
                    return;
                }

                entry.target.classList.add(
                    "animate-fade-up"
                );

                observer.unobserve(entry.target);

            });

        },

        {
            threshold: 0.05,
        }

    );

    elements.forEach(function (element) {

        observer.observe(element);

    });

}