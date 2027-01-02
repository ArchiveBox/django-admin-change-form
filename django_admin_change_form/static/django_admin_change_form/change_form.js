// Window runs after document listeners have populated widget backing fields.
// Use the Save button's form, since toolbar actions can own independent POSTs.
window.addEventListener('DOMContentLoaded', () => {
    const toolbar = document.querySelector('.admin-toolbar');
    const form = toolbar?.querySelector('button[type=submit][name="_continue"], button[type=submit][name="_save"]')?.form;
    if (!form) return;
    // Compare what the browser would submit, including controls enabled,
    // replaced or added by widgets after the page loaded. Empty file inputs
    // produce a fresh File on each read, so ignore its synthetic timestamp.
    const values = () => JSON.stringify(Array.from(new FormData(form), ([key, value]) => [
        key, value instanceof File ? [value.name, value.size, value.name && value.lastModified] : value
    ]));
    const original = values();
    const rejected = toolbar.classList.contains('is-dirty') || Boolean(form.querySelector('.errornote'));
    let frame;
    function updateToolbar() {
        // Custom widgets can also update hidden
        // inputs. Compare the final values once, including edits undone.
        cancelAnimationFrame(frame);
        frame = requestAnimationFrame(() => {
            toolbar.classList.toggle('is-dirty', rejected || values() !== original);
        });
    }
    form.addEventListener('input', updateToolbar);
    form.addEventListener('change', updateToolbar);
    form.addEventListener('reset', updateToolbar);
    // Actions wrap into multiple rows on narrow screens.
    new ResizeObserver(() => {
        document.documentElement.style.setProperty('--toolbar-height', toolbar.offsetHeight + 'px');
    }).observe(toolbar);
    updateToolbar();
});
