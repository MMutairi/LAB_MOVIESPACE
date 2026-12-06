"use strict";

document.addEventListener("DOMContentLoaded", () => {

    const config = document.getElementById(
        "managementConfig"
    );

    if (!config) {
        console.error("Management configuration is missing.");
        return;
    }

    if (!window.bootstrap) {
        console.error("Bootstrap failed to load.");
        return;
    }

    if (!window.MovieSpaceUtils) {
        console.error("MovieSpace utils.js failed to load.");
        return;
    }

    console.log("MovieSpace Management initialized successfully.");

    const {
        request,
        setButtonLoading,
        notify,
        createImagePreview
    } = window.MovieSpaceUtils;


    // DASHBOARD ELEMENTS

    const dashboardUrl = config.dataset.dashboardUrl;

    const panel = document.querySelector(
        ".management-panel"
    );

    const searchInput = document.getElementById(
        "managementSearch"
    );

    const notifications = document.getElementById(
        "managementNotifications"
    );

    const modalElement = document.getElementById(
        "managementModal"
    );

    const modalContent = document.getElementById(
        "managementModalContent"
    );

    const deleteModalElement = document.getElementById(
        "deleteConfirmationModal"
    );

    const deleteForm = document.getElementById(
        "deleteConfirmationForm"
    );

    const confirmDeleteButton = document.getElementById(
        "confirmDeleteButton"
    );

    const managementModal = bootstrap.Modal.getOrCreateInstance(
        modalElement
    );

    const deleteModal = bootstrap.Modal.getOrCreateInstance(
        deleteModalElement
    );

    const originalPreviews = new WeakMap();

    let currentQuery = searchInput.value.trim();
    let dashboardController = null;

    let openingModal = false;
    let submitting = false;

    let deleteTarget = null;
    let returnToMovie = false;


    // NOTIFICATION HELPER

    function showNotification(message, type = "success") {

        notify(notifications, message, type);

    }


    // REFRESH DASHBOARD

    async function refreshDashboard(query = currentQuery) {

        currentQuery = query.trim();

        if (dashboardController) {
            dashboardController.abort();
        }

        const controller = new AbortController();

        dashboardController = controller;

        const url = new URL(
            dashboardUrl,
            window.location.origin
        );

        url.searchParams.set("partial", "1");

        if (currentQuery) {
            url.searchParams.set("q", currentQuery);
        }

        panel.classList.add("is-loading");
        panel.setAttribute("aria-busy", "true");

        try {

            const data = await request(url, {
                signal: controller.signal
            });

            if (dashboardController !== controller) {
                return;
            }

            const tables = {
                moviesTableContainer: data.movies_html,
                actorsTableContainer: data.actors_html,
                awardsTableContainer: data.awards_html
            };

            for (const [id, html] of Object.entries(tables)) {

                const container = document.getElementById(id);

                if (container && typeof html === "string") {

                    container.innerHTML = html;

                }

            }

            updateStatistics(data.stats || {});

            // Preserve the search when refreshing the browser.

            const pageUrl = new URL(
                window.location.href
            );

            if (currentQuery) {

                pageUrl.searchParams.set("q", currentQuery);

            } else {

                pageUrl.searchParams.delete("q");

            }

            window.history.replaceState(
                null,
                "",
                pageUrl
            );

        } catch (error) {

            if (error.name !== "AbortError") {

                showNotification(
                    "Unable to refresh the dashboard. Please try again.",
                    "danger"
                );

            }

        } finally {

            if (dashboardController === controller) {

                panel.classList.remove("is-loading");
                panel.removeAttribute("aria-busy");

                dashboardController = null;

            }

        }

    }


    // UPDATE DASHBOARD STATISTICS

    function updateStatistics(stats) {

        document.querySelectorAll(
            "[data-stat]"
        ).forEach(element => {

            const key = element.dataset.stat;

            if (Object.hasOwn(stats, key)) {

                element.textContent = stats[key];

            }

        });

    }


    // OPEN ADD / EDIT MODAL

    async function openForm(button) {

        if (
            openingModal ||
            submitting ||
            deleteTarget ||
            modalElement.classList.contains("show")
        ) {
            return;
        }

        openingModal = true;

        const restoreButton = setButtonLoading(
            button,
            "Loading..."
        );

        try {

            const data = await request(
                button.dataset.url
            );

            modalContent.innerHTML = data.html;

            initializeModalContent();

            const section = button.dataset.section;

            modalElement.addEventListener(
                "shown.bs.modal",
                () => {

                    if (section) {
                        scrollToModalSection(section);
                    }

                },
                { once: true }
            );

            managementModal.show(button);

        } catch (error) {

            showNotification(
                error.message,
                "danger"
            );

        } finally {

            openingModal = false;

            restoreButton();

        }

    }


    // INITIALIZE MODAL CONTENT

    function initializeModalContent() {

        // Restore deleted cast rows after validation.

        modalContent.querySelectorAll(
            "[data-cast-row]"
        ).forEach(row => {

            const deleteCheckbox = row.querySelector(
                'input[name$="-DELETE"]'
            );

            if (deleteCheckbox?.checked) {

                hideCastRow(row);

            }

        });

    }


    // SCROLL TO MODAL SECTION

    function scrollToModalSection(sectionName) {

        const section = Array.from(

            modalContent.querySelectorAll(
                "[data-modal-section]"
            )

        ).find(element => {

            return element.dataset.modalSection === sectionName;

        });

        const body = modalContent.querySelector(
            ".modal-body"
        );

        if (!section || !body) {
            return;
        }

        const top =
            section.getBoundingClientRect().top -
            body.getBoundingClientRect().top +
            body.scrollTop - 15;

        const reducedMotion = window.matchMedia(
            "(prefers-reduced-motion: reduce)"
        ).matches;

        body.scrollTo({
            top,
            behavior: reducedMotion ? "instant" : "smooth"
        });

    }


    // SUBMIT MANAGEMENT FORM

    async function submitManagementForm(form) {

        if (submitting) {
            return;
        }

        submitting = true;

        const formData = new FormData(form);

        const hadSelectedFile = Array.from(
            form.querySelectorAll('input[type="file"]')
        ).some(input => input.files.length > 0);

        const submitButton = document.getElementById(
            "managementSubmitButton"
        );

        const restoreButton = setButtonLoading(
            submitButton,
            "Saving..."
        );

        form.classList.add("is-submitting");

        let saved = false;

        try {

            const data = await request(form.action, {
                method: "POST",
                body: formData
            });

            saved = true;

            showNotification(data.message);

        } catch (error) {

            if (error.data?.html) {

                modalContent.innerHTML = error.data.html;

                initializeModalContent();

                const firstError = Array.from(

                    modalContent.querySelectorAll(
                        ".errorlist, .alert-danger"
                    )

                ).find(element => {

                    return element.getClientRects().length > 0;

                });

                if (firstError) {

                    firstError.scrollIntoView({
                        behavior: "instant",
                        block: "nearest"
                    });

                }

                showNotification(
                    hadSelectedFile
                        ? "Please correct the errors and reselect your image."
                        : "Please correct the form errors.",
                    "warning"
                );

            } else {

                showNotification(
                    error.message,
                    "danger"
                );

            }

        } finally {

            submitting = false;

            form.classList.remove("is-submitting");

            restoreButton();

        }

        if (saved) {

            managementModal.hide();

            await refreshDashboard();

        }

    }


    // DYNAMIC CAST FORMSETS

    function addCastRow() {

        const totalForms = document.getElementById(
            "id_cast-TOTAL_FORMS"
        );

        const maxForms = document.getElementById(
            "id_cast-MAX_NUM_FORMS"
        );

        const castRows = document.getElementById(
            "castRows"
        );

        const template = document.getElementById(
            "emptyCastTemplate"
        );

        if (!totalForms || !castRows || !template) {
            return;
        }

        const index = Number(totalForms.value);

        const limit = Number(maxForms?.value || 1000);

        if (index >= limit) {

            showNotification(
                "The maximum number of cast forms has been reached.",
                "warning"
            );

            return;

        }

        const html = template.innerHTML.replaceAll(
            "__prefix__",
            String(index)
        );

        castRows.insertAdjacentHTML(
            "beforeend",
            html
        );

        totalForms.value = index + 1;

        const newRow = castRows.lastElementChild;

        newRow?.querySelector("select")?.focus();

    }


    function hideCastRow(row) {

        const deleteCheckbox = row.querySelector(
            'input[name$="-DELETE"]'
        );

        if (!deleteCheckbox) {
            return;
        }

        deleteCheckbox.checked = true;

        // Prevent hidden inputs from blocking browser validation.

        row.querySelectorAll("[required]").forEach(input => {

            input.required = false;

        });

        row.hidden = true;

    }


    function removeCastRow(button) {

        const row = button.closest("[data-cast-row]");

        if (row) {

            hideCastRow(row);

        }

    }


    // SHARED POSTER / AVATAR PREVIEW

    function previewSingleImage(
        input,
        containerId,
        imageClass
    ) {

        const container = document.getElementById(
            containerId
        );

        if (!container) {
            return;
        }

        if (!originalPreviews.has(container)) {

            originalPreviews.set(
                container,
                container.innerHTML
            );

        }

        const file = input.files[0];

        if (!file) {

            container.innerHTML = originalPreviews.get(
                container
            );

            return;

        }

        if (file.type && !file.type.startsWith("image/")) {

            input.value = "";

            container.innerHTML = originalPreviews.get(
                container
            );

            showNotification(
                "Please select a valid image file.",
                "warning"
            );

            return;

        }

        const image = createImagePreview(
            file,
            imageClass,
            file.name
        );

        container.replaceChildren(image);

    }


    // MULTIPLE GALLERY PREVIEWS

    function previewGalleryImages() {

        const input = document.getElementById(
            "galleryImagesInput"
        );

        const section = document.getElementById(
            "galleryPreviewSection"
        );

        const container = document.getElementById(
            "galleryPreviewContainer"
        );

        const count = document.getElementById(
            "gallerySelectedCount"
        );

        if (!input || !section || !container || !count) {
            return;
        }

        container.replaceChildren();

        const files = Array.from(input.files);

        if (files.length === 0) {

            section.hidden = true;

            count.textContent = "0 images selected";

            return;

        }

        const invalid = files.some(file => {

            return file.type && !file.type.startsWith("image/");

        });

        if (invalid) {

            input.value = "";

            section.hidden = true;

            count.textContent = "0 images selected";

            showNotification(
                "Please select image files only.",
                "warning"
            );

            return;

        }

        files.forEach(file => {

            const item = document.createElement("div");

            item.className = "gallery-preview-item";

            const wrapper = document.createElement("div");

            wrapper.className = "gallery-preview-image-wrapper";

            const image = createImagePreview(
                file,
                "gallery-preview-image",
                file.name
            );

            const name = document.createElement("span");

            name.className = "gallery-preview-name";
            name.textContent = file.name;

            wrapper.appendChild(image);

            item.append(wrapper, name);

            container.appendChild(item);

        });

        count.textContent = `
            ${files.length}
            ${files.length === 1 ? "image" : "images"}
            selected
        `;

        section.hidden = false;

    }


    // CLEAR GALLERY SELECTION

    function clearGallerySelection() {

        const input = document.getElementById(
            "galleryImagesInput"
        );

        if (input) {

            input.value = "";

        }

        previewGalleryImages();

        showGalleryErrors(null);

    }


    // GALLERY VALIDATION ERRORS

    function showGalleryErrors(error) {

        const container = document.getElementById(
            "galleryUploadErrors"
        );

        if (!container) {
            return;
        }

        container.replaceChildren();

        if (!error) {

            container.hidden = true;

            return;

        }

        container.className = "alert alert-danger mt-3";

        const message = document.createElement("div");

        message.textContent = error.message;

        container.appendChild(message);

        const details = error.data?.errors || [];

        if (details.length) {

            const list = document.createElement("ul");

            list.className = "mb-0 mt-2";

            details.forEach(item => {

                Object.values(item.errors || {})
                    .flat()
                    .forEach(validationError => {

                        const li = document.createElement("li");

                        li.textContent =
                            `${item.filename}: ${validationError.message}`;

                        list.appendChild(li);

                    });

            });

            container.appendChild(list);

        }

        container.hidden = false;

    }


    // UPDATE GALLERY

    function updateGallery(data) {

        const gallery = document.getElementById(
            "galleryManagement"
        );

        const container = document.getElementById(
            "galleryItemsContainer"
        );

        const count = document.getElementById(
            "galleryImageCount"
        );

        if (
            !gallery ||
            gallery.dataset.movieId !== String(data.movie_id)
        ) {
            return;
        }

        if (container && typeof data.gallery_html === "string") {

            container.innerHTML = data.gallery_html;

        }

        if (count) {

            count.textContent =
                `${data.image_count} ` +
                `${data.image_count === 1 ? "image" : "images"}`;

        }

    }


    // UPLOAD GALLERY IMAGES

    async function uploadGallery(form) {

        if (submitting) {
            return;
        }

        const formData = new FormData(form);

        submitting = true;

        const button = document.getElementById(
            "uploadGalleryButton"
        );

        const input = document.getElementById(
            "galleryImagesInput"
        );

        const clearButton = document.getElementById(
            "clearGallerySelection"
        );

        const restoreButton = setButtonLoading(
            button,
            "Uploading..."
        );

        input.disabled = true;
        clearButton.disabled = true;

        showGalleryErrors(null);

        form.classList.add("is-submitting");

        let saved = false;

        try {

            const data = await request(form.action, {
                method: "POST",
                body: formData
            });

            updateGallery(data);

            clearGallerySelection();

            showNotification(data.message);

            saved = true;

        } catch (error) {

            showGalleryErrors(error);

        } finally {

            submitting = false;

            input.disabled = false;
            clearButton.disabled = false;

            form.classList.remove("is-submitting");

            restoreButton();

        }

        if (saved) {

            await refreshDashboard();

        }

    }


    // UNIVERSAL DELETE MODAL

    async function openDeleteModal(button) {

        if (submitting || deleteTarget || openingModal) {
            return;
        }

        const labels = {
            movie: "Movie",
            actor: "Actor",
            award: "Award",
            gallery: "Gallery Image"
        };

        const type = button.dataset.type;

        const label = labels[type] || "Record";

        deleteTarget = {
            url: button.dataset.url,
            name: button.dataset.name,
            type
        };

        deleteForm.action = deleteTarget.url;

        document.getElementById(
            "deleteModalTitle"
        ).textContent = `Delete ${label}?`;

        document.getElementById(
            "deleteRecordName"
        ).textContent = deleteTarget.name;

        document.getElementById(
            "confirmDeleteLabel"
        ).textContent = `Delete ${label}`;

        deleteModalElement.querySelectorAll(
            "[data-delete-warning]"
        ).forEach(element => {

            const warningType = Object.hasOwn(labels, type)
                ? type
                : "default";

            element.hidden =
                element.dataset.deleteWarning !== warningType;

        });

        const errorContainer = document.getElementById(
            "deleteModalError"
        );

        errorContainer.hidden = true;
        errorContainer.textContent = "";

        confirmDeleteButton.disabled = false;


        // Bootstrap supports one active modal at a time.

        returnToMovie = modalElement.classList.contains(
            "show"
        );

        if (returnToMovie) {

            await new Promise(resolve => {

                modalElement.addEventListener(
                    "hidden.bs.modal",
                    resolve,
                    { once: true }
                );

                managementModal.hide();

            });

        }

        deleteModal.show(button);

    }


    // CONFIRM DELETE REQUEST

    async function confirmDeletion() {

        if (!deleteTarget || submitting) {
            return;
        }

        submitting = true;

        const restoreButton = setButtonLoading(
            confirmDeleteButton,
            "Deleting..."
        );

        const errorContainer = document.getElementById(
            "deleteModalError"
        );

        errorContainer.hidden = true;

        let deleted = false;

        try {

            const data = await request(
                deleteTarget.url,
                {
                    method: "POST",
                    body: new FormData(deleteForm)
                }
            );

            if (deleteTarget.type === "gallery") {

                updateGallery(data);

            }

            showNotification(data.message);

            deleted = true;

        } catch (error) {

            errorContainer.textContent = error.message;

            errorContainer.hidden = false;

        } finally {

            submitting = false;

            restoreButton();

        }

        if (deleted) {

            deleteModal.hide();

            await refreshDashboard();

        }

    }


    // MODAL LIFECYCLE

    modalElement.addEventListener(
        "hide.bs.modal",
        event => {

            if (submitting) {

                event.preventDefault();

            }

        }
    );

    modalElement.addEventListener(
        "hidden.bs.modal",
        () => {

            // Keep unsaved movie information during gallery deletion.

            if (!returnToMovie) {

                modalContent.replaceChildren();

            }

        }
    );

    deleteModalElement.addEventListener(
        "hide.bs.modal",
        event => {

            if (submitting) {

                event.preventDefault();

            }

        }
    );

    deleteModalElement.addEventListener(
        "hidden.bs.modal",
        () => {

            deleteTarget = null;

            deleteForm.removeAttribute("action");

            confirmDeleteButton.disabled = true;

            if (returnToMovie) {

                returnToMovie = false;

                managementModal.show();

            }

        }
    );


    // SHARED CLICK EVENT HANDLING

    document.addEventListener("click", event => {

        const openButton = event.target.closest(
            ".js-open-modal"
        );

        if (openButton) {

            event.preventDefault();

            openForm(openButton);

            return;

        }

        const deleteButton = event.target.closest(
            ".js-delete"
        );

        if (deleteButton) {

            event.preventDefault();

            openDeleteModal(deleteButton);

            return;

        }

        const clearSearch = event.target.closest(
            "#clearManagementSearch, .js-clear-search"
        );

        if (clearSearch) {

            event.preventDefault();

            searchInput.value = "";

            refreshDashboard("");

            return;

        }

        if (submitting) {
            return;
        }

        if (event.target.closest(".js-add-cast")) {

            addCastRow();

            return;

        }

        const removeCastButton = event.target.closest(
            ".js-remove-cast"
        );

        if (removeCastButton) {

            removeCastRow(removeCastButton);

            return;

        }

        if (event.target.closest("#clearGallerySelection")) {

            clearGallerySelection();

        }

    });


    // SHARED FORM SUBMISSION HANDLING

    document.addEventListener("submit", event => {

        const form = event.target;

        if (form.id === "managementSearchForm") {

            event.preventDefault();

            refreshDashboard(searchInput.value);

            return;

        }

        if (form.matches(".js-management-form")) {

            event.preventDefault();

            submitManagementForm(form);

            return;

        }

        if (form.matches(".js-gallery-form")) {

            event.preventDefault();

            uploadGallery(form);

            return;

        }

        if (form.id === "deleteConfirmationForm") {

            event.preventDefault();

            confirmDeletion();

        }

    });


    // SHARED IMAGE INPUT HANDLING

    document.addEventListener("change", event => {

        const input = event.target;

        if (input.id === "id_featured_image") {

            previewSingleImage(
                input,
                "moviePosterPreview",
                "poster-preview-image"
            );

        }

        if (input.id === "id_avatar") {

            previewSingleImage(
                input,
                "actorAvatarPreview",
                "avatar-preview-image"
            );

        }

        if (input.id === "galleryImagesInput") {

            showGalleryErrors(null);

            previewGalleryImages();

        }

    });

    // MANAGEMENT SHORTCUTS

    function handleManagementShortcut() {

        const url = new URL(window.location.href);

        const action = url.searchParams.get("action");
        const pk = url.searchParams.get("pk") || "";

        const allowedActions = [
            "movie-add",
            "movie-edit",
            "movie-delete",
            "actor-add",
            "actor-edit",
            "actor-delete"
        ];

        if (!allowedActions.includes(action)) {
            return;
        }

        if (
            !action.endsWith("-add") &&
            !/^[1-9]\d*$/.test(pk)
        ) {
            return;
        }

        const buttons = document.querySelectorAll(
            "[data-shortcut-action]"
        );

        const button = Array.from(buttons).find(
            item => {

                return (
                    item.dataset.shortcutAction === action &&
                    (item.dataset.shortcutPk || "") ===
                    (action.endsWith("-add") ? "" : pk)
                );

            }
        );

        // Prevent reopening the modal on refresh.

        url.searchParams.delete("action");
        url.searchParams.delete("pk");

        window.history.replaceState(
            window.history.state,
            "",
            url
        );

        if (!button) {

            showNotification(
                "The requested record was not found.",
                "error"
            );

            return;
        }

        const tabId = action.startsWith("actor-")
            ? "actors-tab"
            : "movies-tab";

        const tab = document.getElementById(tabId);

        if (tab && !tab.classList.contains("active")) {

            tab.addEventListener(
                "shown.bs.tab",
                () => button.click(),
                { once: true }
            );

            bootstrap.Tab
                .getOrCreateInstance(tab)
                .show();

        } else {

            button.click();

        }

    }

    handleManagementShortcut();

});