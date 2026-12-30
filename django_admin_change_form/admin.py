from django.contrib import admin
from django.urls import reverse


def related_preview(queryset, filters):
    # Return up to three related records in `items`, a `more` flag and the admin list `url`.
    #
    # Pass a dictionary of Django field lookups as `filters` to apply the same criteria to the preview and the link.
    # Fetch one extra row to detect more results without counting a large history.
    opts = queryset.model._meta
    rows = list(queryset.filter(**filters)[:4])
    return {
        "items": rows[:3],
        "more": len(rows) > 3,
        "url": reverse(f"admin:{opts.app_label}_{opts.model_name}_changelist", query=filters),
    }


class BaseModelAdmin(admin.ModelAdmin):
    """Use this as the base for a model's Django admin to put actions above its add and edit forms.

    Django builds the toolbar each time it renders a form. Override `BaseModelAdmin.get_admin_toolbar_actions` to choose actions
    for the current user and record.
    """

    change_form_template = "django_admin_change_form/change_form.html"

    diagram_lookups: tuple[str, ...] = ()

    def lookup_allowed(self, lookup, value, request=None):
        # Only allow the exact relation paths linked by the diagram. Django
        # already handles the direct FK filters on the immediate children.
        return lookup in self.diagram_lookups or super().lookup_allowed(lookup, value, request=request)

    def get_admin_toolbar_actions(self, request, obj):
        """Return a list of actions for this request. For a link, supply a dictionary with `label`, `url` and optionally `svg_icon`.

        Django passes the saved record as `obj` on edit and `None` on add. Return an empty list to omit custom actions.
        """
        return []

    def render_change_form(self, request, context, add=False, change=False, form_url="", obj=None):
        context.setdefault("admin_actions", self.get_admin_toolbar_actions(request, obj))
        return super().render_change_form(request, context, add=add, change=change, form_url=form_url, obj=obj)
