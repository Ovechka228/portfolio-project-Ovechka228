(function () {
    "use strict";

    function initQuizTimer() {
        const timerEl = document.getElementById("timer");
        const form = document.querySelector('form[method="POST"]');
        if (!timerEl || !form) return;

        let remaining = Number(timerEl.dataset.timeLimit || 120);
        if (!Number.isFinite(remaining) || remaining <= 0) {
            remaining = 120;
        }

        const timerBox = timerEl.closest(".quiz-timer-box");

        function renderTime() {
            const mins = Math.floor(remaining / 60);
            const secs = remaining % 60;
            timerEl.textContent = `${String(mins).padStart(2, "0")}:${String(secs).padStart(2, "0")}`;

            if (remaining <= 15 && timerBox) {
                timerBox.classList.add("is-urgent");
            }
        }

        renderTime();

        const interval = setInterval(() => {
            remaining -= 1;
            if (remaining <= 0) {
                clearInterval(interval);
                timerEl.textContent = "00:00";
                form.dataset.submitting = "true";
                form.submit();
                return;
            }
            renderTime();
        }, 1000);

        form.addEventListener("submit", () => {
            form.dataset.submitting = "true";
            clearInterval(interval);
        });
    }

    function initSelectedOptionHighlight() {
        const inputs = document.querySelectorAll('.quiz-option-row input[type="radio"], .quiz-option-row input[type="checkbox"]');
        if (!inputs.length) return;

        function syncRow(input) {
            const row = input.closest(".quiz-option-row");
            if (!row) return;
            if (input.type === "radio") {
                document
                    .querySelectorAll(`input[type="radio"][name="${CSS.escape(input.name)}"]`)
                    .forEach((radio) => {
                        const rRow = radio.closest(".quiz-option-row");
                        if (rRow) rRow.classList.toggle("is-selected", radio.checked);
                    });
            } else {
                row.classList.toggle("is-selected", input.checked);
            }
        }

        inputs.forEach((input) => {
            syncRow(input);
            input.addEventListener("change", () => syncRow(input));
        });
    }

    function initFilterShortcuts() {
        const filterForm = document.querySelector('form[method="GET"]');
        if (!filterForm) return;

        filterForm.addEventListener("keydown", (event) => {
            if (event.key === "Escape") {
                filterForm.querySelectorAll('input[type="text"]').forEach((input) => {
                    input.value = "";
                });
                filterForm.querySelectorAll("select").forEach((select) => {
                    select.selectedIndex = 0;
                });
                filterForm.submit();
            }
        });
    }

    function initUnsavedFormGuard() {
        const postForm = document.querySelector('form[method="POST"][data-guard-unsaved="true"]');
        if (!postForm) return;

        let isDirty = false;

        postForm.addEventListener("input", () => {
            isDirty = true;
        });

        postForm.addEventListener("change", () => {
            isDirty = true;
        });

        postForm.addEventListener("submit", () => {
            isDirty = false;
        });

        window.addEventListener("beforeunload", (event) => {
            if (!isDirty || postForm.dataset.submitting === "true") return;
            event.preventDefault();
            event.returnValue = "";
        });
    }

    document.addEventListener("DOMContentLoaded", () => {
        initQuizTimer();
        initSelectedOptionHighlight();
        initFilterShortcuts();
        initUnsavedFormGuard();
    });
})();
