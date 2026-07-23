// validate.js
// Task 3, step 5: validate the obituary form in the browser before it submits.
// This is a first line of defense only - submit_obituary.py re-checks everything
// server-side because JS validation can always be bypassed.

document.addEventListener("DOMContentLoaded", function () {
    const form = document.getElementById("obituary-form");
    if (!form) return;

    form.addEventListener("submit", function (event) {
        let isValid = true;
        clearErrors();

        const name = document.getElementById("name").value.trim();
        const dob = document.getElementById("date_of_birth").value;
        const dod = document.getElementById("date_of_death").value;
        const content = document.getElementById("content").value.trim();
        const author = document.getElementById("author").value.trim();

        if (name.length === 0) {
            showError("name", "Please enter the full name.");
            isValid = false;
        }

        if (dob.length === 0) {
            showError("date_of_birth", "Please enter a date of birth.");
            isValid = false;
        }

        if (dod.length === 0) {
            showError("date_of_death", "Please enter a date of death.");
            isValid = false;
        } else if (dob.length > 0 && new Date(dod) < new Date(dob)) {
            showError("date_of_death", "Date of death cannot be before date of birth.");
            isValid = false;
        }

        if (dod.length > 0 && new Date(dod) > new Date()) {
            showError("date_of_death", "Date of death cannot be in the future.");
            isValid = false;
        }

        if (content.length < 20) {
            showError("content", "Please write at least 20 characters describing the person.");
            isValid = false;
        }

        if (author.length === 0) {
            showError("author", "Please enter your name as the author.");
            isValid = false;
        }

        if (!isValid) {
            event.preventDefault(); // stop the form from submitting
        }
    });

    function showError(fieldId, message) {
        const errorSpan = document.getElementById(fieldId + "-error");
        if (errorSpan) {
            errorSpan.textContent = message;
        }
        document.getElementById(fieldId).classList.add("input-invalid");
    }

    function clearErrors() {
        document.querySelectorAll(".field-error").forEach(function (el) {
            el.textContent = "";
        });
        document.querySelectorAll(".input-invalid").forEach(function (el) {
            el.classList.remove("input-invalid");
        });
    }
});
