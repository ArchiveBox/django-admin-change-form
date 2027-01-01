# django-admin-change-form

[![Tests](https://github.com/ArchiveBox/django-admin-change-form/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/ArchiveBox/django-admin-change-form/actions/workflows/tests.yml)
![Django 6.0+](https://img.shields.io/badge/Django-6.0%2B-0C4B33?logo=django&logoColor=white)
![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-306998?logo=python&logoColor=white)

🗂️ **Organize Django admin forms with field panels, relationship diagrams and a toolbar for common actions.**

![Editing the Python documentation site with links to the Sites list, live site and change history](https://raw.githubusercontent.com/ArchiveBox/django-admin-change-form/main/docs/images/change_form.png)

| While editing a record | What appears on the form |
|---|---|
| Find a field | Labeled panels with icons and a responsive layout |
| Follow a relationship | A diagram with arrows, links and a highlight on the current record |
| Check related records | A preview and a link to the full filtered list |
| Take action | A toolbar with Save, History, Delete and custom actions |

1. **Install**

   ```sh
   uv add django-admin-change-form
   ```

2. **`settings.py`**

   ```python
   INSTALLED_APPS += ["django_admin_change_form"]
   ```

3. **Panels and toolbar** · `admin.py` · inside a `ModelAdmin` for Django’s `Site` model

   ```python
   change_form_template = "django_admin_change_form/change_form.html"
   fieldsets = (
       ("URLs", {"fields": ["domain"]}),
       ("Overview", {"fields": ["name"]}),
   )
   ```

4. **Diagram and custom actions** · [`admin.py`](https://github.com/ArchiveBox/django-admin-change-form/blob/main/tests/urls.py) + [`templates/site.html`](https://github.com/ArchiveBox/django-admin-change-form/blob/main/tests/templates/site.html)

   `templates/site.html` · Extend the form and use [the diagram](#change_diagramhtml) to link the current site to the list of sites and its change history.

   ```python
   from django_admin_change_form.admin import BaseModelAdmin


   class SiteAdmin(BaseModelAdmin):
       change_form_template = "site.html"
       fieldsets = (("URLs", {"fields": ["domain"]}), ("Overview", {"fields": ["name"]}))

       def get_admin_toolbar_actions(self, request, obj):
           if obj is None:
               return []
           return [{"label": "Visit site", "url": f"https://{obj.domain}/", "svg_icon": "external"}]
   ```

```mermaid
flowchart LR
    A["Sites"] --> B["Python docs"] --> C["Change history"]
    B --> D["Visit site"]
```

![Entering docs.python.org and a display name before the first save](https://raw.githubusercontent.com/ArchiveBox/django-admin-change-form/main/docs/images/add.png)

[Panel icons](https://github.com/ArchiveBox/django-admin-change-form/blob/main/django_admin_change_form/templates/django_admin_change_form/fieldset_icon.html) · [Diagram icons and connectors](https://github.com/ArchiveBox/django-admin-change-form/blob/main/django_admin_change_form/templates/django_admin_change_form/change_diagram.html)

<img src="https://raw.githubusercontent.com/ArchiveBox/django-admin-change-form/main/docs/images/mobile.png" alt="The site toolbar and diagram above stacked domain and display name fields" width="390">

[Django sites](https://docs.djangoproject.com/en/6.0/ref/contrib/sites/) · [ArchiveBox form](https://github.com/ArchiveBox/ArchiveBox/blob/dev/archivebox/templates/admin/archivebox_change_form.html) · [ArchiveBox diagrams](https://github.com/ArchiveBox/ArchiveBox/blob/dev/archivebox/templates/admin/change_diagram.html) · django-object-actions ([PyPI](https://pypi.org/project/django-object-actions/), [GitHub](https://github.com/crccheck/django-object-actions))

## API Reference

[`change_form_template`](#change_form_template) · [`change_diagram.html`](#change_diagramhtml) · [`related_preview`](#related_preview) · [`BaseModelAdmin`](#basemodeladmin)

### `change_form_template`

Set this attribute on a `ModelAdmin` to [`django_admin_change_form/change_form.html`](https://github.com/ArchiveBox/django-admin-change-form/blob/main/django_admin_change_form/templates/django_admin_change_form/change_form.html)
or to a template that extends it. Django supplies the form and current record on each request.
After an invalid submission, the form displays the submitted values and errors.

- `toolbar_heading`, `toolbar_icon` and `toolbar_title` customize the record heading.
- `toolbar_extras` and `toolbar_end` add controls before or after the built-in actions.
- `fieldset_icon` selects the icon beside each panel heading.
- `change_diagram` shows relationships above the fields.
- `after_first_fieldset` inserts content once. `after_fieldset` repeats it after every group.

### `change_diagram.html`

Include [the SVG definitions](https://github.com/ArchiveBox/django-admin-change-form/blob/main/django_admin_change_form/templates/django_admin_change_form/change_diagram.html)
once in `change_diagram`. Include individual drawings such as `change_diagram.html#drives` and
`change_diagram.html#connector` where they belong. The surrounding template supplies the links and labels
for the record being edited. [See a complete diagram](https://github.com/ArchiveBox/django-admin-change-form/blob/main/tests/templates/site.html).

### `related_preview`

[`from django_admin_change_form.admin import related_preview`](https://github.com/ArchiveBox/django-admin-change-form/blob/main/django_admin_change_form/admin.py#L5)

```python
def related_preview(queryset, filters): ...
```

Return up to three related records in `items`, a `more` flag and the admin list `url`.

Pass a dictionary of Django field lookups as `filters` to apply the same criteria to the preview and the link.
Fetch one extra row to detect more results without counting a large history.

### `BaseModelAdmin`

[`from django_admin_change_form.admin import BaseModelAdmin`](https://github.com/ArchiveBox/django-admin-change-form/blob/main/django_admin_change_form/admin.py#L20)

```python
class BaseModelAdmin(admin.ModelAdmin):
    def lookup_allowed(self, lookup, value, request=None): ...

    def get_admin_toolbar_actions(self, request, obj): ...

    def render_change_form(self, request, context, add=False, change=False, form_url="", obj=None): ...
```

`BaseModelAdmin` selects the panel layout and toolbar automatically. Override `change_form_template` to
extend the layout with a diagram. For links that filter across relationships, list the permitted field paths
in `diagram_lookups` on the destination admin.

[`related_preview(queryset, filters)`](https://github.com/ArchiveBox/django-admin-change-form/blob/main/django_admin_change_form/admin.py) returns `items`, `more` and `url`. Pass records the current user can view. The preview and the link to the full list use the same filters.

```python
from django_admin_change_form.admin import related_preview

preview = related_preview(orders.order_by("-created_at"), {"customer_id": customer.pk})
```

Django builds the toolbar each time it renders a form. Override [`BaseModelAdmin.get_admin_toolbar_actions`](#basemodeladminget_admin_toolbar_actions) to
choose actions
for the current user and record.

#### `BaseModelAdmin.get_admin_toolbar_actions`

```python
def get_admin_toolbar_actions(self, request, obj): ...
```

Return one dictionary per action. Use `label` for the button text and optionally `svg_icon` for its icon.

- `url` opens a link.
- `submit_name` submits the edit form with a named button.
- `dropdown=True` displays `items` that post to `post_url`. An item can request confirmation with `confirm`.

Django passes the saved record as `obj` on edit and `None` on add. Return an empty list to omit custom actions.
