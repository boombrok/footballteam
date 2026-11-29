const initMobileMenu = () => {
    const toggleButton = document.getElementById("mobile-menu-toggle");
    const mobileMenu = document.getElementById("mobile-menu");
    const openIcon = document.getElementById("menu-icon-open");
    const closeIcon = document.getElementById("menu-icon-close");

    if (!toggleButton || !mobileMenu) {
        return;
    }

    const setExpanded = (isOpen) => {
        toggleButton.setAttribute("aria-expanded", String(isOpen));
        mobileMenu.classList.toggle("hidden", !isOpen);
        if (openIcon && closeIcon) {
            openIcon.classList.toggle("hidden", isOpen);
            closeIcon.classList.toggle("hidden", !isOpen);
        }
    };

    toggleButton.addEventListener("click", () => {
        const isCurrentlyOpen = toggleButton.getAttribute("aria-expanded") === "true";
        setExpanded(!isCurrentlyOpen);
    });

    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape") {
            setExpanded(false);
        }
    });
};

const padTwoDigits = (value) => String(value).padStart(2, "0");

const initMatchCountdown = () => {
    const containers = document.querySelectorAll("[data-match-date]");
    if (!containers.length) {
        return;
    }

    containers.forEach((container) => {
        const rawDate = container.dataset.matchDate;
        const targetTimestamp = Date.parse(rawDate);
        if (Number.isNaN(targetTimestamp)) {
            return;
        }

        const daysEl = container.querySelector("[data-countdown-days]");
        const hoursEl = container.querySelector("[data-countdown-hours]");
        const minutesEl = container.querySelector("[data-countdown-minutes]");
        const secondsEl = container.querySelector("[data-countdown-seconds]");
        const gridEl = container.querySelector("[data-countdown-grid]");
        const liveNoticeEl = container.querySelector("[data-countdown-live]");

        let intervalId = null;

        const updateTimer = () => {
            const diffMs = targetTimestamp - Date.now();
            if (diffMs <= 0) {
                if (daysEl) daysEl.textContent = "00";
                if (hoursEl) hoursEl.textContent = "00";
                if (minutesEl) minutesEl.textContent = "00";
                if (secondsEl) secondsEl.textContent = "00";
                if (gridEl) gridEl.classList.add("hidden");
                if (liveNoticeEl) liveNoticeEl.classList.remove("hidden");
                if (intervalId !== null) {
                    window.clearInterval(intervalId);
                    intervalId = null;
                }
                return false;
            }

            const totalSeconds = Math.floor(diffMs / 1000);
            const days = Math.floor(totalSeconds / 86400);
            const hours = Math.floor((totalSeconds % 86400) / 3600);
            const minutes = Math.floor((totalSeconds % 3600) / 60);
            const seconds = totalSeconds % 60;

            if (daysEl) daysEl.textContent = padTwoDigits(days);
            if (hoursEl) hoursEl.textContent = padTwoDigits(hours);
            if (minutesEl) minutesEl.textContent = padTwoDigits(minutes);
            if (secondsEl) secondsEl.textContent = padTwoDigits(seconds);
            return true;
        };

        if (updateTimer()) {
            intervalId = window.setInterval(updateTimer, 1000);
        }
    });
};

document.addEventListener("DOMContentLoaded", () => {
    initMobileMenu();
    initMatchCountdown();
});

