# django-admin-change-form

[![Tests](https://github.com/ArchiveBox/django-admin-change-form/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/ArchiveBox/django-admin-change-form/actions/workflows/tests.yml)
![Django 6.0+](https://img.shields.io/badge/Django-6.0%2B-0C4B33?logo=django&logoColor=white)
![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-306998?logo=python&logoColor=white)

🗂️ Group **Save**, **History**, **Delete** and custom actions in a toolbar above Django’s record editor, the **change form**. On long forms, staff can reach these controls without scrolling to the bottom.

![Editing the Python documentation site with links to the Sites list, live site and change history](docs/images/change_form.png)

1. **Install**

   ```sh
   uv add git+https://github.com/ArchiveBox/django-admin-change-form.git
   ```

2. **`settings.py`**

   ```python
   INSTALLED_APPS += ["django_admin_change_form"]
   ```

3. **`admin.py` · existing `ModelAdmin` class**

   ```python
   change_form_template = "django_admin_change_form/change_form.html"
   ```

4. **`admin.py` · optional toolbar actions with `BaseModelAdmin`**

   ```python
   from django_admin_change_form.admin import BaseModelAdmin


   class SiteAdmin(BaseModelAdmin):
       def get_admin_toolbar_actions(self, request, obj):
           if obj is None:
               return []
           return [{"label": "Visit site", "url": f"https://{obj.domain}/", "svg_icon": "external"}]
   ```

```mermaid
flowchart LR
    A["Saved object"] --> B["Diagram and toolbar"]
    A --> C["Editable fieldsets"]
    C -->|Save| D["Django admin validation"]
```

![Entering docs.python.org and a display name before the first save](docs/images/add.png)

- Named `fieldsets` sit side by side on wide screens and stack on phones.
- The optional `change_diagram` block displays links to related records. [Template example](tests/templates/site.html) · [SVG icons](django_admin_change_form/templates/django_admin_change_form/change_diagram.html)

<img src="docs/images/mobile.png" alt="The site toolbar and diagram above stacked domain and display name fields" width="390">

[Django sites](https://docs.djangoproject.com/en/6.0/ref/contrib/sites/) · django-object-actions ([PyPI](https://pypi.org/project/django-object-actions/), [GitHub](https://github.com/crccheck/django-object-actions))

## API Reference

[`change_form_template`](#change_form_template) · [`change_diagram.html`](#change_diagramhtml) · [`BaseModelAdmin`](#basemodeladmin)

### `change_form_template`

Set this attribute on a `ModelAdmin` to [`django_admin_change_form/change_form.html`](django_admin_change_form/templates/django_admin_change_form/change_form.html)
or to a template that extends it. Django supplies the form and current record on each request.
After an invalid submission, the form displays the submitted values and errors.

- `toolbar_extras` adds controls to the toolbar.
- `change_diagram` shows relationships above the fields.
- `after_first_fieldset` inserts content once. `after_fieldset` repeats it after every group.

### `change_diagram.html`

Include [the SVG definitions](django_admin_change_form/templates/django_admin_change_form/change_diagram.html)
once in `change_diagram`. Include individual drawings such as `change_diagram.html#drives` and
`change_diagram.html#connector` where they belong. The surrounding template supplies the links and labels
for the record being edited. [See a complete diagram](tests/templates/site.html).

### `BaseModelAdmin`

[`from django_admin_change_form.admin import BaseModelAdmin`](django_admin_change_form/admin.py#L19)

Use this as the base for a model's Django admin to put actions above its add and edit forms.

Django builds the toolbar each time it renders a form. Override [`BaseModelAdmin.get_admin_toolbar_actions`](#basemodeladminget_admin_toolbar_actions) to choose actions
for the current user and record.

#### `BaseModelAdmin.get_admin_toolbar_actions`

Return a list of actions for this request. For a link, supply a dictionary with `label`, `url` and optionally `svg_icon`.

Django passes the saved record as `obj` on edit and `None` on add. Return an empty list to omit custom actions.

`get_admin_toolbar_actions(request, obj)`
