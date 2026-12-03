"use strict";

window.MovieSpaceUtils = (() => {

    // CSRF TOKEN

    function getCsrfToken() {

        return document.querySelector(
            'input[name="csrfmiddlewaretoken"]'
        )?.value || "";

    }


    // REUSABLE AJAX REQUEST

    async function request(
        url,
        {
            method = "GET",
            body = null,
            signal = null
        } = {}
    ) {

        method = method.toUpperCase();

        const target = new URL(
            url,
            window.location.origin
        );

        if (target.origin !== window.location.origin) {
            throw new Error("Invalid request destination.");
        }

        const headers = {
            "X-Requested-With": "XMLHttpRequest",
            "Accept": "application/json"
        };

        if (!["GET", "HEAD", "OPTIONS"].includes(method)) {

            headers["X-CSRFToken"] = getCsrfToken();

        }

        const response = await fetch(target, {
            method,
            headers,
            body,
            signal,
            credentials: "same-origin"
        });

        let data;

        try {

            data = await response.json();

        } catch {

            throw new Error(
                `Unexpected server response (${response.status}).`
            );

        }

        if (!response.ok || data.success === false) {

            const error = new Error(
                data.message || "The request could not be completed."
            );

            error.data = data;
            error.status = response.status;

            throw error;

        }

        return data;

    }


    // BUTTON LOADING STATE

    function setButtonLoading(
        button,
        message = "Processing..."
    ) {

        if (!button) {
            return () => {};
        }

        const originalContent = button.innerHTML;
        const originalDisabled = button.disabled;

        button.disabled = true;
        button.setAttribute("aria-busy", "true");

        const spinner = document.createElement("span");

        spinner.className = "space-spinner space-spinner-sm";
        spinner.setAttribute("aria-hidden", "true");

        button.replaceChildren(
            spinner,
            document.createTextNode(` ${message}`)
        );

        return function restoreButton() {

            button.innerHTML = originalContent;
            button.disabled = originalDisabled;

            button.removeAttribute("aria-busy");

        };

    }


    // REUSABLE NOTIFICATIONS

    function notify(container, message, type = "success") {

        if (!container) {
            return;
        }

        const types = {
            success: {
                title: "Success",
                icon: "bi-check-circle-fill"
            },
            danger: {
                title: "Error",
                icon: "bi-x-circle-fill"
            },
            warning: {
                title: "Warning",
                icon: "bi-exclamation-triangle-fill"
            },
            info: {
                title: "Information",
                icon: "bi-info-circle-fill"
            }
        };

        if (!Object.hasOwn(types, type)) {
            type = "info";
        }

        const config = types[type];

        const alert = document.createElement("div");

        alert.className = `
            alert alert-${type}
            alert-dismissible fade show
            notification-alert
        `;

        alert.setAttribute("role", "alert");

        alert.innerHTML = `
            <div class="d-flex align-items-center gap-3">

                <i class="bi ${config.icon} notification-icon"
                   aria-hidden="true"></i>

                <div class="notification-content">

                    <strong class="notification-title">
                        ${config.title}
                    </strong>

                    <div class="notification-text"></div>

                </div>

            </div>

            <button type="button"
                    class="btn-close"
                    aria-label="Close">
            </button>
        `;

        alert.querySelector(
            ".notification-text"
        ).textContent = message;

        function closeNotification() {

            if (!alert.isConnected) {
                return;
            }

            if (window.bootstrap?.Alert) {

                bootstrap.Alert
                    .getOrCreateInstance(alert)
                    .close();

            } else {

                alert.remove();

            }

        }

        alert.querySelector(".btn-close")
            .addEventListener("click", closeNotification);

        container.appendChild(alert);

        if (type === "success" || type === "info") {

            setTimeout(closeNotification, 5000);

        }

    }


    // REUSABLE IMAGE PREVIEW

    function createImagePreview(
        file,
        className,
        alt = ""
    ) {

        const image = document.createElement("img");

        image.className = className;
        image.alt = alt;

        const reader = new FileReader();

        reader.addEventListener("load", () => {

            image.src = reader.result;

        });

        reader.addEventListener("error", () => {

            image.alt = "Unable to preview image";

        });

        reader.readAsDataURL(file);

        return image;

    }


    // PUBLIC UTILITIES

    return {
        getCsrfToken,
        request,
        setButtonLoading,
        notify,
        createImagePreview
    };

})();