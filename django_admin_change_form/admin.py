from django.contrib import admin
from django.urls import reverse


def related_preview(queryset, filters):
    """Link to the same filtered set as the preview, without counting large histories."""
    opts = queryset.model._meta
    rows = list(queryset.filter(**filters)[:4])
    return {
        "items": rows[:3],
        "more": len(rows) > 3,
        "url": reverse(f"admin:{opts.app_label}_{opts.model_name}_changelist", query=filters),
    }


class BaseModelAdmin(admin.ModelAdmin):
    change_form_template = "django_admin_change_form/change_form.html"

    diagram_lookups: tuple[str, ...] = ()

    def lookup_allowed(self, lookup, value, request=None):
        # Only allow the exact relation paths linked by the diagram. Django
        # already handles the direct FK filters on the immediate children.
        return lookup in self.diagram_lookups or super().lookup_allowed(lookup, value, request=request)

    def get_admin_toolbar_actions(self, request, obj):
        """Return extra toolbar actions. Django passes obj=None on add."""
        return []

    def render_change_form(self, request, context, add=False, change=False, form_url="", obj=None):
        context.setdefault("admin_actions", self.get_admin_toolbar_actions(request, obj))
        return super().render_change_form(request, context, add=add, change=change, form_url=form_url, obj=obj)
