/* ============================================================================
   CampusFind – Frontend Interactivity
   Clean, beginner-friendly vanilla JavaScript
============================================================================ */

document.addEventListener("DOMContentLoaded", () => {
    initMobileNav();
    initFlashMessages();
    initScrollAnimations();
    initStatCounters();
    initBrowseFilters();
    initImageUploadPreview();
    initReportFormValidation();
    initCopyContact();
    initPasswordToggle();
    initDeleteModal();
});

/* ----------------------------------------------------------------------------
   1. Mobile Navigation Toggle
---------------------------------------------------------------------------- */
function initMobileNav() {
    const toggle = document.getElementById("navToggle");
    const navLinks = document.getElementById("navLinks");
    if (!toggle || !navLinks) return;

    toggle.addEventListener("click", () => {
        const isOpen = navLinks.classList.toggle("open");
        toggle.setAttribute("aria-expanded", String(isOpen));
        toggle.innerHTML = isOpen
            ? '<i class="fa-solid fa-xmark"></i>'
            : '<i class="fa-solid fa-bars"></i>';
    });
}

/* ----------------------------------------------------------------------------
   2. Dismissible & Auto-hiding Flash Messages
---------------------------------------------------------------------------- */
function initFlashMessages() {
    const messages = document.querySelectorAll(".flash-message");
    messages.forEach((msg) => {
        const closeBtn = msg.querySelector(".flash-close");
        const dismiss = () => {
            msg.style.opacity = "0";
            msg.style.transform = "translateY(-8px)";
            setTimeout(() => msg.remove(), 350);
        };

        if (closeBtn) {
            closeBtn.addEventListener("click", dismiss);
        }
        // Automatically close success notifications after 5 seconds
        if (msg.classList.contains("flash-success")) {
            setTimeout(dismiss, 5000);
        }
    });
}

/* ----------------------------------------------------------------------------
   3. Smooth Scroll-Reveal Animations
---------------------------------------------------------------------------- */
function initScrollAnimations() {
    const elements = document.querySelectorAll(".animate-on-scroll");
    if (!elements.length) return;

    if (!("IntersectionObserver" in window)) {
        elements.forEach((el) => el.classList.add("visible"));
        return;
    }

    const observer = new IntersectionObserver(
        (entries) => {
            entries.forEach((entry) => {
                if (entry.isIntersecting) {
                    entry.target.classList.add("visible");
                    observer.unobserve(entry.target);
                }
            });
        },
        { threshold: 0.12 }
    );

    elements.forEach((el) => observer.observe(el));
}

/* ----------------------------------------------------------------------------
   4. Animated Stat Counters (Home Page)
---------------------------------------------------------------------------- */
function initStatCounters() {
    const counters = document.querySelectorAll(".counter");
    if (!counters.length) return;

    const animateCounter = (el) => {
        const target = parseInt(el.dataset.target || "0", 10);
        if (target === 0) {
            el.textContent = "0";
            return;
        }
        const duration = 700;
        const startTime = performance.now();

        const step = (now) => {
            const progress = Math.min((now - startTime) / duration, 1);
            el.textContent = Math.floor(progress * target);
            if (progress < 1) {
                requestAnimationFrame(step);
            } else {
                el.textContent = target;
            }
        };
        requestAnimationFrame(step);
    };

    if ("IntersectionObserver" in window) {
        const observer = new IntersectionObserver(
            (entries) => {
                entries.forEach((entry) => {
                    if (entry.isIntersecting) {
                        animateCounter(entry.target);
                        observer.unobserve(entry.target);
                    }
                });
            },
            { threshold: 0.3 }
        );
        counters.forEach((counter) => observer.observe(counter));
    } else {
        counters.forEach(animateCounter);
    }
}

/* ----------------------------------------------------------------------------
   5. Browse Page Auto-Submit Filter Dropdowns
---------------------------------------------------------------------------- */
function initBrowseFilters() {
    const form = document.getElementById("filterForm");
    if (!form) return;

    const selects = form.querySelectorAll(".auto-submit");
    selects.forEach((select) => {
        select.addEventListener("change", () => form.submit());
    });
}

/* ----------------------------------------------------------------------------
   6. Image Upload Drag & Drop + Instant Preview
---------------------------------------------------------------------------- */
function initImageUploadPreview() {
    const fileInput = document.getElementById("image");
    const uploadZone = document.getElementById("uploadZone");
    const placeholder = document.getElementById("uploadPlaceholder");
    const preview = document.getElementById("uploadPreview");
    const previewImg = document.getElementById("previewImg");
    const previewName = document.getElementById("previewName");
    const removeBtn = document.getElementById("removeImageBtn");

    if (!fileInput || !uploadZone) return;

    const allowedTypes = ["image/png", "image/jpeg", "image/gif", "image/webp"];
    const maxBytes = 5 * 1024 * 1024; // 5 MB

    const clearSelection = () => {
        fileInput.value = "";
        preview.style.display = "none";
        placeholder.style.display = "block";
        previewImg.src = "";
        previewName.textContent = "";
    };

    const showFile = (file) => {
        if (!file) {
            clearSelection();
            return;
        }
        if (!allowedTypes.includes(file.type)) {
            alert("Please choose a PNG, JPG, JPEG, GIF, or WEBP image file.");
            clearSelection();
            return;
        }
        if (file.size > maxBytes) {
            alert("Image is too large. Please upload a file under 5 MB.");
            clearSelection();
            return;
        }

        const reader = new FileReader();
        reader.onload = (e) => {
            previewImg.src = e.target.result;
            previewName.textContent = file.name;
            placeholder.style.display = "none";
            preview.style.display = "flex";
        };
        reader.readAsDataURL(file);
    };

    fileInput.addEventListener("change", () => {
        showFile(fileInput.files[0]);
    });

    if (removeBtn) {
        removeBtn.addEventListener("click", (e) => {
            e.preventDefault();
            e.stopPropagation();
            clearSelection();
        });
    }

    // Visual highlight when dragging a file over the dropzone
    ["dragenter", "dragover"].forEach((eventName) => {
        uploadZone.addEventListener(eventName, (e) => {
            e.preventDefault();
            uploadZone.classList.add("dragover");
        });
    });

    ["dragleave", "drop"].forEach((eventName) => {
        uploadZone.addEventListener(eventName, (e) => {
            e.preventDefault();
            uploadZone.classList.remove("dragover");
        });
    });
}

/* ----------------------------------------------------------------------------
   7. Client-Side Validation for Report Lost / Found Forms
---------------------------------------------------------------------------- */
function initReportFormValidation() {
    const form = document.getElementById("reportForm");
    if (!form) return;

    const rules = [
        { id: "student_name", min: 2, message: "Please enter at least 2 characters." },
        { id: "item_name", min: 3, message: "Please enter at least 3 characters." },
        { id: "category", required: true, message: "Please select a category." },
        { id: "item_date", required: true, message: "Please select a valid date." },
        { id: "location", min: 2, message: "Please enter the campus location." },
        { id: "contact", min: 6, message: "Please enter a valid email or phone number." },
        { id: "description", min: 10, message: "Please add at least 10 characters of description." },
    ];

    const setFieldError = (input, message) => {
        const group = input.closest(".form-group");
        if (!group) return;
        const errorEl = group.querySelector(".field-error");
        if (message) {
            group.classList.add("has-error");
            if (errorEl) errorEl.textContent = message;
        } else {
            group.classList.remove("has-error");
            if (errorEl) errorEl.textContent = "";
        }
    };

    rules.forEach((rule) => {
        const input = document.getElementById(rule.id);
        if (!input) return;
        input.addEventListener("input", () => setFieldError(input, ""));
        input.addEventListener("change", () => setFieldError(input, ""));
    });

    form.addEventListener("submit", (e) => {
        let isValid = true;
        let firstInvalid = null;

        rules.forEach((rule) => {
            const input = document.getElementById(rule.id);
            if (!input) return;

            const value = input.value.trim();
            if (!value || (rule.min && value.length < rule.min)) {
                setFieldError(input, rule.message);
                isValid = false;
                if (!firstInvalid) firstInvalid = input;
            } else if (rule.id === "item_date") {
                const today = new Date().toISOString().split("T")[0];
                if (value > today) {
                    setFieldError(input, "Date cannot be in the future.");
                    isValid = false;
                    if (!firstInvalid) firstInvalid = input;
                }
            } else {
                setFieldError(input, "");
            }
        });

        if (!isValid) {
            e.preventDefault();
            if (firstInvalid) {
                firstInvalid.focus();
                firstInvalid.scrollIntoView({ behavior: "smooth", block: "center" });
            }
        }
    });
}

/* ----------------------------------------------------------------------------
   8. Copy Contact Information Button (Item Details Page)
---------------------------------------------------------------------------- */
function initCopyContact() {
    const copyBtn = document.getElementById("copyContactBtn");
    if (!copyBtn) return;

    copyBtn.addEventListener("click", async () => {
        const text = copyBtn.dataset.copy || "";
        try {
            await navigator.clipboard.writeText(text);
        } catch {
            // Fallback for older browsers
            const temp = document.createElement("textarea");
            temp.value = text;
            document.body.appendChild(temp);
            temp.select();
            document.execCommand("copy");
            temp.remove();
        }

        const original = copyBtn.innerHTML;
        copyBtn.innerHTML = '<i class="fa-solid fa-check"></i> Copied!';
        setTimeout(() => {
            copyBtn.innerHTML = original;
        }, 2000);
    });
}

/* ----------------------------------------------------------------------------
   9. Show/Hide Password Toggle (Admin Login)
---------------------------------------------------------------------------- */
function initPasswordToggle() {
    const btn = document.getElementById("togglePassword");
    const input = document.getElementById("password");
    if (!btn || !input) return;

    btn.addEventListener("click", () => {
        const isPassword = input.type === "password";
        input.type = isPassword ? "text" : "password";
        btn.innerHTML = isPassword
            ? '<i class="fa-regular fa-eye-slash"></i>'
            : '<i class="fa-regular fa-eye"></i>';
    });
}

/* ----------------------------------------------------------------------------
   10. Custom Delete Confirmation Modal (Admin Dashboard)
---------------------------------------------------------------------------- */
function initDeleteModal() {
    const modal = document.getElementById("deleteModal");
    const form = document.getElementById("deleteConfirmForm");
    const nameEl = document.getElementById("deleteItemName");
    const cancelBtn = document.getElementById("cancelDeleteBtn");
    const triggers = document.querySelectorAll(".open-delete-modal");

    if (!modal || !form || !triggers.length) return;

    const closeModal = () => {
        modal.classList.remove("show");
        modal.setAttribute("aria-hidden", "true");
    };

    triggers.forEach((btn) => {
        btn.addEventListener("click", () => {
            form.action = btn.dataset.action || "#";
            nameEl.textContent = `"${btn.dataset.name || "this item"}"`;
            modal.classList.add("show");
            modal.setAttribute("aria-hidden", "false");
        });
    });

    if (cancelBtn) {
        cancelBtn.addEventListener("click", closeModal);
    }

    modal.addEventListener("click", (e) => {
        if (e.target === modal) closeModal();
    });

    document.addEventListener("keydown", (e) => {
        if (e.key === "Escape" && modal.classList.contains("show")) {
            closeModal();
        }
    });
}
