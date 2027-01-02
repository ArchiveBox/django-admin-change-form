// Window runs after document listeners have populated widget backing fields.
// Use the Save button's form, since toolbar actions can own independent POSTs.
window.addEventListener('DOMContentLoaded', () => {
    const toolbar = document.querySelector('.admin-toolbar');
    const form = toolbar?.querySelector('button[type=submit][name="_continue"], button[type=submit][name="_save"]')?.form;
    if (!form) return;
    // Read current controls on each edit, including fields enabled or replaced
    // by widgets. Constructing FormData would also run submit-time hooks.
    function values() {
        const fields = [];
        for (const input of form.elements) {
            if (!input.name || input.matches(':disabled, button, fieldset, input:is([type=submit],[type=reset],[type=button])')) continue;
            if (input.matches('input:is([type=radio],[type=checkbox])') && !input.checked) continue;
            if (input.type === 'file') {
                // Keeping File references distinguishes different selections
                // without loading the contents of large uploads.
                for (const file of input.files) fields.push(input.name, file);
            } else if (input.type === 'select-multiple') {
                for (const option of input.selectedOptions) fields.push(input.name, option.value);
            } else {
                fields.push(input.name, input.value);
            }
        }
        return fields;
    }
    const original = values();
    const rejected = toolbar.classList.contains('is-dirty') || Boolean(form.querySelector('.errornote'));
    let frame;
    function updateToolbar() {
        // Custom widgets can also update hidden
        // inputs. Compare the final values once, including edits undone.
        cancelAnimationFrame(frame);
        frame = requestAnimationFrame(() => {
            const current = values();
            toolbar.classList.toggle('is-dirty', rejected || current.length !== original.length || current.some((value, i) => value !== original[i]));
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
