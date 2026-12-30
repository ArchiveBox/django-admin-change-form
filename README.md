# django-admin-change-form

[![Tests](https://github.com/ArchiveBox/django-admin-change-form/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/ArchiveBox/django-admin-change-form/actions/workflows/tests.yml)
![Django 6.0+](https://img.shields.io/badge/Django-6.0%2B-0C4B33?logo=django&logoColor=white)
![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-306998?logo=python&logoColor=white)

🗂️ Django calls the page where staff edit a saved record a **change form**. The standard form suits a short edit. When editors also need to check a record’s history or open the website it describes, this template puts those actions beside **Save** at the top of the page.

![Editing the Python documentation site with links to the Sites list, live site and change history](docs/images/change_form.png)

Install the package and add `"django_admin_change_form"` to `INSTALLED_APPS` in `settings.py`.

```sh
uv add git+https://github.com/ArchiveBox/django-admin-change-form.git
```

```mermaid
flowchart LR
    A["Saved object"] --> B["Diagram and toolbar"]
    A --> C["Editable fieldsets"]
    C -->|Save| D["Django admin validation"]
```

Django’s Sites app stores a domain and a display name for each website. In a project with `django.contrib.sites` enabled before your own app, put this in your app’s `admin.py`. `BaseModelAdmin` supplies the toolbar, and `fieldsets` groups related inputs under a heading.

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

Open **Sites → Add site**. The new record has no saved domain yet, so the function returns an empty list and the toolbar shows only **Save**.

![Entering docs.python.org and a display name before the first save](docs/images/add.png)

Save and reopen the site to see **Visit site**. To add the diagram, copy [site.html](tests/templates/site.html) into your template directory and set `change_form_template = "site.html"` on `SiteAdmin`. Its `change_diagram` block uses [SVG icons](django_admin_change_form/templates/django_admin_change_form/change_diagram.html) to link the record to the Sites list and its change history. On phones, the two groups of inputs stack vertically.

<img src="docs/images/mobile.png" alt="The site toolbar and diagram above stacked domain and display name fields" width="390">

For custom actions on individual records, see [django-object-actions on PyPI](https://pypi.org/project/django-object-actions/) and [GitHub](https://github.com/crccheck/django-object-actions). [Django’s Sites guide](https://docs.djangoproject.com/en/6.0/ref/contrib/sites/) explains the records in this example, and [ArchiveBox’s change form](https://github.com/ArchiveBox/ArchiveBox/blob/dev/archivebox/templates/admin/archivebox_change_form.html) shows a larger toolbar and diagram.
