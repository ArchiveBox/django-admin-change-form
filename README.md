# django-admin-change-form

[![Tests](https://github.com/ArchiveBox/django-admin-change-form/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/ArchiveBox/django-admin-change-form/actions/workflows/tests.yml)
![Django 6.0+](https://img.shields.io/badge/Django-6.0%2B-0C4B33?logo=django&logoColor=white)
![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-306998?logo=python&logoColor=white)

🗂️ Put Save, History, Delete and your own actions in one toolbar above a Django admin change form. Named fieldsets sit side by side on wide screens and stack on phones.

![Editing the Python documentation site in Django admin](docs/images/change_form.png)

Install with Django 6 or later and add `"django_admin_change_form"` to `INSTALLED_APPS`.

```sh
uv add git+https://github.com/ArchiveBox/django-admin-change-form.git
```

```mermaid
flowchart LR
    A["Saved object"] --> B["Diagram and toolbar"]
    A --> C["Editable fieldsets"]
    C -->|Save| D["Django admin validation"]
```

Use `BaseModelAdmin` in place of `admin.ModelAdmin`. For a project using Django’s Sites framework, replace the default registration with this one.

```python
from django.contrib import admin
from django.contrib.sites.models import Site
from django_admin_change_form.admin import BaseModelAdmin

admin.site.unregister(Site)


@admin.register(Site)
class SiteAdmin(BaseModelAdmin):
    fieldsets = (("URLs", {"fields": ["domain"]}), ("Overview", {"fields": ["name"]}))

    def get_admin_toolbar_actions(self, request, obj):
        if not obj:
            return []
        return [{"label": "Visit site", "url": f"https://{obj.domain}/", "svg_icon": "external"}]
```

To show the diagram above, set `change_form_template = "site.html"` on `SiteAdmin` and copy [site.html](tests/templates/site.html) into your template directory. The `change_diagram` block uses the saved object and Django admin URLs. You choose which records to link and which [SVG icons](django_admin_change_form/templates/django_admin_change_form/change_diagram.html) to include.

<img src="docs/images/mobile.png" alt="The same Django admin change form on a phone" width="390">
