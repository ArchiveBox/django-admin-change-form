"""### `change_form_template`

Set this attribute on a `ModelAdmin` to [`django_admin_change_form/change_form.html`](django_admin_change_form/templates/django_admin_change_form/change_form.html)
or to a template that extends it. Django supplies the form and current record on each request.
After an invalid submission, the form displays the submitted values and errors.

- `toolbar_heading`, `toolbar_icon` and `toolbar_title` customize the record heading.
- `toolbar_extras` and `toolbar_end` add controls before or after the built-in actions.
- `fieldset_icon` selects the icon beside each panel heading.
- `change_diagram` shows relationships above the fields.
- `after_first_fieldset` inserts content once. `after_fieldset` repeats it after every group.

### `change_diagram.html`

Include [the SVG definitions](django_admin_change_form/templates/django_admin_change_form/change_diagram.html)
once in `change_diagram`. Include individual drawings such as `change_diagram.html#drives` and
`change_diagram.html#connector` where they belong. The surrounding template supplies the links and labels
for the record being edited. [See a complete diagram](tests/templates/site.html).
"""
