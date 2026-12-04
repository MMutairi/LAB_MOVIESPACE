"use strict";


function initializeGalleries() {

    if (typeof bootstrap === "undefined") {
        return;
    }

    const galleries = document.querySelectorAll(
        ".space-gallery"
    );


    galleries.forEach((gallery) => {

        const modal = gallery.querySelector(
            "[data-gallery-modal]"
        );

        if (!modal) {
            return;
        }


        const carouselElement = modal.querySelector(
            ".gallery-carousel"
        );

        const counter = modal.querySelector(
            "[data-gallery-counter]"
        );


        if (!carouselElement) {
            return;
        }


        const slides = Array.from(
            carouselElement.querySelectorAll(
                ".carousel-item"
            )
        );

        if (!slides.length) {
            return;
        }


        const carousel = bootstrap.Carousel.getOrCreateInstance(
            carouselElement,
            {
                interval: false,
                keyboard: true,
                touch: true,
                wrap: true,
            }
        );


        // Load an image only when needed.

        function loadImage(index) {

            const slide = slides[index];

            if (!slide) {
                return;
            }

            const image = slide.querySelector(
                "img[data-src]"
            );

            if (image) {

                image.src = image.dataset.src;

                image.removeAttribute("data-src");

            }

        }


        // Update image counter.

        function updateCounter(index) {

            if (counter) {

                counter.textContent =
                    `${index + 1} / ${slides.length}`;

            }

        }


        // Prepare selected and adjacent images.

        function prepareImages(index) {

            loadImage(index);

            if (slides.length > 1) {

                loadImage(
                    (index + 1) % slides.length
                );

                loadImage(
                    (index - 1 + slides.length)
                    % slides.length
                );

            }

        }


        // Open the selected thumbnail.

        modal.addEventListener(
            "show.bs.modal",
            (event) => {

                const trigger = event.relatedTarget;

                const selectedIndex = Number(
                    trigger?.dataset.galleryIndex ?? 0
                );

                const index = (
                    Number.isInteger(selectedIndex)
                    && selectedIndex >= 0
                    && selectedIndex < slides.length
                ) ? selectedIndex : 0;


                prepareImages(index);


                slides.forEach((slide, slideIndex) => {

                    slide.classList.toggle(
                        "active",
                        slideIndex === index
                    );

                });


                updateCounter(index);

            }
        );


        // Prepare the next image before sliding.

        carouselElement.addEventListener(
            "slide.bs.carousel",
            (event) => {

                prepareImages(event.to);

            }
        );


        // Update the counter after navigation.

        carouselElement.addEventListener(
            "slid.bs.carousel",
            (event) => {

                updateCounter(event.to);

            }
        );


        // Keyboard navigation inside the modal.

        modal.addEventListener(
            "keydown",
            (event) => {

                if (carouselElement.contains(event.target)) {
                    return;
                }

                if (event.key === "ArrowLeft") {

                    event.preventDefault();

                    carousel.prev();

                }

                if (event.key === "ArrowRight") {

                    event.preventDefault();

                    carousel.next();

                }

            }
        );

    });

}


if (document.readyState === "loading") {

    document.addEventListener(
        "DOMContentLoaded",
        initializeGalleries
    );

} else {

    initializeGalleries();

}