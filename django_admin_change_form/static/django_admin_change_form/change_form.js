// Window runs after document listeners have populated widget backing fields.
// Use the Save button's form, since toolbar actions can own independent POSTs.
window.addEventListener('DOMContentLoaded', () => {
    const toolbar = document.querySelector('.admin-toolbar');
    const form = toolbar?.querySelector('button[type=submit][name="_continue"], button[type=submit][name="_save"]')?.form;
    if (!form) return;
    const value = input => input.multiple ? JSON.stringify([...input.selectedOptions].map(option => option.value)) : input.type === 'checkbox' || input.type === 'radio' ? input.checked : input.value;
    const fields = [...form.elements].filter(input => input.name && !input.disabled);
    const original = new Map(fields.map(input => [input, value(input)]));
    const rejected = toolbar.classList.contains('is-dirty') || Boolean(form.querySelector('.errornote'));
    let frame;
    function updateToolbar() {
        // Custom widgets can also update hidden
        // inputs. Compare the final values once, including edits undone.
        cancelAnimationFrame(frame);
        frame = requestAnimationFrame(() => {
            toolbar.classList.toggle('is-dirty', rejected || fields.some(input => value(input) !== original.get(input)));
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
