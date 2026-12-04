"use strict";


// STAR RATING

function initializeStarRatings() {

    const ratingGroups = document.querySelectorAll(
        "[data-star-rating]"
    );

    const ratingLabels = {
        0: "Select your rating",
        1: "1/5 — Poor",
        2: "2/5 — Fair",
        3: "3/5 — Good",
        4: "4/5 — Very Good",
        5: "5/5 — Excellent",
    };


    ratingGroups.forEach((group) => {

        const options = group.querySelectorAll(
            ".star-rating-option"
        );

        const inputs = group.querySelectorAll(
            'input[type="radio"]'
        );

        const feedback = group.closest(
            ".star-rating-field"
        )?.querySelector(
            "[data-rating-feedback]"
        );


        // Get the currently selected rating.

        function getSelectedRating() {

            const selected = group.querySelector(
                'input[type="radio"]:checked'
            );

            return selected
                ? Number(selected.value)
                : 0;

        }


        // Update stars and feedback text.

        function renderRating(rating) {

            options.forEach((option) => {

                const input = option.querySelector(
                    'input[type="radio"]'
                );

                const icon = option.querySelector("i");

                if (!input || !icon) {
                    return;
                }

                const value = Number(input.value);

                const isActive = value <= rating;


                option.classList.toggle(
                    "is-active",
                    isActive
                );

                icon.classList.toggle(
                    "bi-star-fill",
                    isActive
                );

                icon.classList.toggle(
                    "bi-star",
                    !isActive
                );

            });


            if (feedback) {

                feedback.textContent =
                    ratingLabels[rating]
                    || ratingLabels[0];

            }

        }


        // Preview rating when hovering.

        options.forEach((option) => {

            const input = option.querySelector(
                'input[type="radio"]'
            );

            if (!input) {
                return;
            }

            option.addEventListener(
                "mouseenter",
                () => {

                    renderRating(
                        Number(input.value)
                    );

                }
            );

        });


        // Restore selected rating after hovering.

        group.addEventListener(
            "mouseleave",
            () => {

                renderRating(
                    getSelectedRating()
                );

            }
        );


        // Update rating when selected.

        inputs.forEach((input) => {

            input.addEventListener(
                "change",
                () => {

                    renderRating(
                        getSelectedRating()
                    );

                }
            );

        });


        // Restore existing selection after form errors.

        renderRating(
            getSelectedRating()
        );

    });

}


// REVIEW CHARACTER COUNTER

function initializeReviewCounters() {

    const forms = document.querySelectorAll(
        ".movie-review-form"
    );


    forms.forEach((form) => {

        const textarea = form.querySelector(
            'textarea[name="text"]'
        );

        const counter = form.querySelector(
            "[data-review-counter]"
        );

        if (!textarea || !counter) {
            return;
        }


        const maxLength = textarea.maxLength > 0
            ? textarea.maxLength
            : 2000;


        function updateCounter() {

            const length = textarea.value.length;

            counter.textContent =
                `${length} / ${maxLength}`;

            counter.classList.toggle(
                "limit-reached",
                length >= maxLength
            );

        }


        textarea.addEventListener(
            "input",
            updateCounter
        );


        updateCounter();

    });

}


// INITIALIZATION

function initializeReviews() {

    initializeStarRatings();

    initializeReviewCounters();

}


if (document.readyState === "loading") {

    document.addEventListener(
        "DOMContentLoaded",
        initializeReviews
    );

} else {

    initializeReviews();

}