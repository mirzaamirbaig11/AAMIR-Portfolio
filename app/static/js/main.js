/* ============================================================
   AAMIR° — Main JavaScript
   ============================================================ */

(function() {
    'use strict';

    // ========================================================
    // Utility Functions
    // ========================================================

    const $ = (selector, context = document) => context.querySelector(selector);
    const $$ = (selector, context = document) => [...context.querySelectorAll(selector)];

    function debounce(fn, delay) {
        let timeoutId;
        return (...args) => {
            clearTimeout(timeoutId);
            timeoutId = setTimeout(() => fn(...args), delay);
        };
    }

    function throttle(fn, limit) {
        let inThrottle;
        return (...args) => {
            if (!inThrottle) {
                fn(...args);
                inThrottle = true;
                setTimeout(() => inThrottle = false, limit);
            }
        };
    }

    function prefersReducedMotion() {
        return window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    }

    // ========================================================
    // Mobile Navigation
    // ========================================================

    function initMobileNav() {
        const hamburger = $('.nav-hamburger');
        const overlay = $('.nav-overlay');
        const closeBtn = $('.mobile-close');
        const mobileLinks = $$('.mobile-nav-link');

        if (!hamburger || !overlay) return;

        function openMenu() {
            hamburger.setAttribute('aria-expanded', 'true');
            overlay.hidden = false;
            // Force reflow for animation
            overlay.offsetHeight;
            document.body.style.overflow = 'hidden';
            // Focus first link for accessibility
            setTimeout(() => mobileLinks[0]?.focus(), 100);
        }

        function closeMenu() {
            hamburger.setAttribute('aria-expanded', 'false');
            overlay.hidden = true;
            document.body.style.overflow = '';
        }

        hamburger.addEventListener('click', () => {
            const isExpanded = hamburger.getAttribute('aria-expanded') === 'true';
            if (isExpanded) {
                closeMenu();
            } else {
                openMenu();
            }
        });

        closeBtn.addEventListener('click', closeMenu);

        // Close on link click
        mobileLinks.forEach(link => {
            link.addEventListener('click', closeMenu);
        });

        // Close on Escape
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && !overlay.hidden) {
                closeMenu();
                hamburger.focus();
            }
        });

        // Close on backdrop click
        overlay.addEventListener('click', (e) => {
            if (e.target === overlay) {
                closeMenu();
            }
        });

        // Trap focus in mobile menu
        overlay.addEventListener('keydown', (e) => {
            if (e.key === 'Tab' && !overlay.hidden) {
                const focusableElements = overlay.querySelectorAll(
                    'a[href], button, textarea, input, select, [tabindex]:not([tabindex="-1"])'
                );
                const firstElement = focusableElements[0];
                const lastElement = focusableElements[focusableElements.length - 1];

                if (e.shiftKey && document.activeElement === firstElement) {
                    e.preventDefault();
                    lastElement.focus();
                } else if (!e.shiftKey && document.activeElement === lastElement) {
                    e.preventDefault();
                    firstElement.focus();
                }
            }
        });
    }

    // ========================================================
    // Scroll Reveal Animation
    // ========================================================

    function initScrollReveal() {
        if (prefersReducedMotion()) return;

        const observerOptions = {
            root: null,
            rootMargin: '0px 0px -10% 0px',
            threshold: 0.1
        };

        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.classList.add('revealed');
                    observer.unobserve(entry.target);
                }
            });
        }, observerOptions);

        // Observe elements with data-reveal attribute
        $$('[data-reveal]').forEach(el => observer.observe(el));

        // Also observe common elements
        $$('.section-header, .project-card, .service-card, .skill-category-card, .process-step, .about-skill-category').forEach(el => {
            el.setAttribute('data-reveal', '');
            observer.observe(el);
        });
    }

    // ========================================================
    // Back to Top Button
    // ========================================================

    function initBackToTop() {
        const btn = $('.back-to-top');
        if (!btn) return;

        const toggleBtn = throttle(() => {
            if (window.scrollY > 300) {
                btn.hidden = false;
            } else {
                btn.hidden = true;
            }
        }, 100);

        window.addEventListener('scroll', toggleBtn, { passive: true });
        toggleBtn();

        btn.addEventListener('click', () => {
            window.scrollTo({ top: 0, behavior: prefersReducedMotion() ? 'auto' : 'smooth' });
        });
    }

    // ========================================================
    // Project Category Filtering
    // ========================================================

    function initProjectFilters() {
        const filterBtns = $$('.filter-btn');
        const projectCards = $$('.project-card-large, .project-card');

        if (!filterBtns.length || !projectCards.length) return;

        filterBtns.forEach(btn => {
            btn.addEventListener('click', () => {
                const category = btn.dataset.category;

                // Update active state
                filterBtns.forEach(b => b.classList.remove('active'));
                btn.classList.add('active');

                filterBtns.forEach(b => b.setAttribute('aria-pressed', b === btn ? 'true' : 'false'));

                // Filter projects
                let visible = 0;
                projectCards.forEach(card => {
                    const cardCategory = card.dataset.category;
                    if (!category || category === 'all' || cardCategory === category) {
                        card.style.display = '';
                        card.hidden = false;
                        visible++;
                    } else {
                        card.style.display = 'none';
                        card.hidden = true;
                    }
                });
                const empty = $('.projects-empty');
                if (empty) empty.hidden = visible > 0;
            });
        });
    }

    // ========================================================
    // Gallery Lightbox
    // ========================================================

    function initLightbox() {
        const lightbox = $('.lightbox');
        if (!lightbox) return;

        const lightboxImage = $('.lightbox-image');
        const lightboxClose = $('.lightbox-close');
        const lightboxPrev = $('.lightbox-prev');
        const lightboxNext = $('.lightbox-next');
        const galleryItems = $$('.gallery-item img');

        let currentIndex = 0;
        const images = [...galleryItems].map(img => ({
            src: img.src,
            alt: img.alt
        }));

        function openLightbox(index) {
            if (!images.length) return;
            currentIndex = index;
            updateLightbox();
            lightbox.hidden = false;
            document.body.style.overflow = 'hidden';
            // Focus close button for accessibility
            setTimeout(() => lightboxClose?.focus(), 100);
        }

        function closeLightbox() {
            lightbox.hidden = true;
            document.body.style.overflow = '';
        }

        function updateLightbox() {
            if (lightboxImage && images[currentIndex]) {
                lightboxImage.src = images[currentIndex].src;
                lightboxImage.alt = images[currentIndex].alt;
            }
        }

        function navigate(direction) {
            currentIndex = (currentIndex + direction + images.length) % images.length;
            updateLightbox();
        }

        // Open on gallery item click
        galleryItems.forEach((img, index) => {
            img.style.cursor = 'zoom-in';
            img.addEventListener('click', () => openLightbox(index));
        });

        // Close events
        lightboxClose?.addEventListener('click', closeLightbox);
        lightboxPrev?.addEventListener('click', () => navigate(-1));
        lightboxNext?.addEventListener('click', () => navigate(1));

        // Keyboard navigation
        document.addEventListener('keydown', (e) => {
            if (lightbox.hidden) return;
            if (e.key === 'Escape') closeLightbox();
            if (e.key === 'ArrowLeft') navigate(-1);
            if (e.key === 'ArrowRight') navigate(1);
        });

        // Close on backdrop click
        lightbox?.addEventListener('click', (e) => {
            if (e.target === lightbox) closeLightbox();
        });
    }

    // ========================================================
    // Form Validation Enhancement
    // ========================================================

    function initFormValidation() {
        const forms = $$('form[data-validate]');

        forms.forEach(form => {
            const inputs = form.querySelectorAll('input[required], textarea[required], select[required]');

            inputs.forEach(input => {
                input.addEventListener('blur', () => validateField(input));
                input.addEventListener('input', () => {
                    if (input.classList.contains('error')) {
                        validateField(input);
                    }
                });
            });

            form.addEventListener('submit', (e) => {
                let isValid = true;
                inputs.forEach(input => {
                    if (!validateField(input)) {
                        isValid = false;
                    }
                });
                if (!isValid) {
                    e.preventDefault();
                    // Focus first invalid field
                    const firstInvalid = form.querySelector('.error');
                    firstInvalid?.focus();
                }
            });
        });

        function validateField(input) {
            const errorEl = input.parentElement.querySelector('.form-error');
            let isValid = true;
            let message = '';

            // Required
            if (input.required && !input.value.trim()) {
                isValid = false;
                message = 'This field is required.';
            }

            // Email
            if (input.type === 'email' && input.value.trim()) {
                const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
                if (!emailRegex.test(input.value.trim())) {
                    isValid = false;
                    message = 'Please enter a valid email address.';
                }
            }

            // Min length
            if (input.minLength && input.value.trim().length < input.minLength) {
                isValid = false;
                message = `Please enter at least ${input.minLength} characters.`;
            }

            // Update UI
            input.classList.toggle('error', !isValid);
            if (errorEl) {
                errorEl.textContent = message;
            }

            return isValid;
        }
    }

    // ========================================================
    // Contact Form Submit
    // ========================================================

    function initContactForm() {
        const form = $('#contact-form');
        if (!form) return;

        form.addEventListener('submit', async (e) => {
            const submitBtn = form.querySelector('button[type="submit"]');
            const originalText = submitBtn?.textContent;

            // Show loading state
            if (submitBtn) {
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<span class="spinner"></span> Sending...';
            }

            // Let the form submit normally (server-side validation)
            // This is just for UX enhancement
        });
    }

    // ========================================================
    // Smooth Scroll for Anchor Links
    // ========================================================

    function initSmoothScroll() {
        $$('a[href^="#"]').forEach(anchor => {
            anchor.addEventListener('click', (e) => {
                const targetId = anchor.getAttribute('href');
                if (targetId === '#') return;

                const target = $(targetId);
                if (target) {
                    e.preventDefault();
                    const headerOffset = 80;
                    const elementPosition = target.getBoundingClientRect().top;
                    const offsetPosition = elementPosition + window.scrollY - headerOffset;

                    window.scrollTo({
                        top: offsetPosition,
                        behavior: prefersReducedMotion() ? 'auto' : 'smooth'
                    });

                    target.focus({ preventScroll: true });
                }
            });
        });
    }

    // ========================================================
    // Active Nav Link Highlighting
    // ========================================================

    function initActiveNavHighlight() {
        const currentPath = window.location.pathname;
        const navLinks = $$('.nav-link, .mobile-nav-link');

        navLinks.forEach(link => {
            const href = link.getAttribute('href');
            if (href && currentPath.startsWith(href) && href !== '/') {
                link.classList.add('active');
            } else if (href === '/' && currentPath === '/') {
                link.classList.add('active');
            }
        });
    }

    // ========================================================
    // Lucide Icons Initialization
    // ========================================================

    function initLucide() {
        if (window.lucide) {
            window.lucide.createIcons();
        }
    }

    // ========================================================
    // Image Lazy Loading Fallback
    // ========================================================

    function initLazyLoading() {
        if ('loading' in HTMLImageElement.prototype) {
            // Native lazy loading supported
            $$('img[loading="lazy"]').forEach(img => {
                img.loading = 'lazy';
            });
            return;
        }

        // Fallback for browsers without native lazy loading
        const lazyImages = $$('img[loading="lazy"]');
        const imageObserver = new IntersectionObserver((entries, observer) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    img.src = img.dataset.src || img.src;
                    img.removeAttribute('loading');
                    observer.unobserve(img);
                }
            });
        });

        lazyImages.forEach(img => imageObserver.observe(img));
    }

    // ========================================================
    // Copy to Clipboard
    // ========================================================

    function initCopyButtons() {
        $$('[data-copy]').forEach(btn => {
            btn.addEventListener('click', async () => {
                const text = btn.dataset.copy;
                try {
                    await navigator.clipboard.writeText(text);
                    const originalText = btn.textContent;
                    btn.textContent = 'Copied!';
                    btn.classList.add('copied');
                    setTimeout(() => {
                        btn.textContent = originalText;
                        btn.classList.remove('copied');
                    }, 2000);
                } catch (err) {
                    console.error('Copy failed:', err);
                }
            });
        });
    }

    // ========================================================
    // Initialize All
    // ========================================================

    function init() {
        // Wait for DOM to be ready
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', init);
            return;
        }

        initMobileNav();
        initScrollReveal();
        initBackToTop();
        initProjectFilters();
        initLightbox();
        initFormValidation();
        initContactForm();
        initSmoothScroll();
        initActiveNavHighlight();
        initLucide();
        initLazyLoading();
        initCopyButtons();

        // Re-initialize Lucide after dynamic content
        const observer = new MutationObserver(debounce(() => {
            if (window.lucide) {
                window.lucide.createIcons();
            }
        }, 100));

        observer.observe(document.body, {
            childList: true,
            subtree: true
        });
    }

    init();

})();