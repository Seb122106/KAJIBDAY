(() => {
    const scrollbar = document.querySelector(".cat-scrollbar");
    if (!scrollbar) {
        return;
    }
    const cat = scrollbar.querySelector(".cat-scrollbar__cat");

    const maximumScroll = () =>
        Math.max(0, document.documentElement.scrollHeight - window.innerHeight);
    let dragging = false;

    const updateScrollbar = () => {
        const maxScroll = maximumScroll();
        scrollbar.hidden = maxScroll === 0;

        const progress = maxScroll > 0
            ? Math.min(1, Math.max(0, window.scrollY / maxScroll))
            : 0;
        const value = Math.round(progress * 100);
        cat.style.setProperty(
            "--cat-height",
            `${Math.max(52, (window.innerHeight - 28) * progress)}px`,
        );
        scrollbar.setAttribute("aria-valuenow", String(value));
    };

    const scrollToPointer = (clientY) => {
        const bounds = scrollbar.getBoundingClientRect();
        const progress = Math.min(
            1,
            Math.max(0, (clientY - bounds.top) / bounds.height),
        );
        window.scrollTo(0, maximumScroll() * progress);
    };

    scrollbar.addEventListener("pointerdown", (event) => {
        dragging = true;
        scrollbar.setPointerCapture(event.pointerId);
        scrollToPointer(event.clientY);
    });

    scrollbar.addEventListener("pointermove", (event) => {
        if (dragging) {
            scrollToPointer(event.clientY);
        }
    });

    const stopDragging = () => {
        dragging = false;
    };
    scrollbar.addEventListener("pointerup", stopDragging);
    scrollbar.addEventListener("pointercancel", stopDragging);

    scrollbar.addEventListener("keydown", (event) => {
        const scrollAmount = event.key.startsWith("Page") ? window.innerHeight : 40;
        let nextPosition;

        switch (event.key) {
            case "ArrowUp":
                nextPosition = window.scrollY - 40;
                break;
            case "ArrowDown":
                nextPosition = window.scrollY + 40;
                break;
            case "PageUp":
                nextPosition = window.scrollY - scrollAmount;
                break;
            case "PageDown":
                nextPosition = window.scrollY + scrollAmount;
                break;
            case "Home":
                nextPosition = 0;
                break;
            case "End":
                nextPosition = maximumScroll();
                break;
            default:
                return;
        }

        event.preventDefault();
        window.scrollTo(0, nextPosition);
    });

    window.addEventListener("scroll", updateScrollbar, { passive: true });
    window.addEventListener("resize", updateScrollbar);
    document.addEventListener("load", updateScrollbar, true);
    updateScrollbar();
})();
