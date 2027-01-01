from django.contrib import admin
from django.urls import reverse


def related_preview(queryset, filters):
    """Return up to three related records in `items`, a `more` flag and the admin list `url`.

    Pass a dictionary of Django field lookups as `filters` to apply the same criteria to the preview and the link.
    Fetch one extra row to detect more results without counting a large history.
    """
    opts = queryset.model._meta
    rows = list(queryset.filter(**filters)[:4])
    return {
        "items": rows[:3],
        "more": len(rows) > 3,
        "url": reverse(f"admin:{opts.app_label}_{opts.model_name}_changelist", query=filters),
    }


class BaseModelAdmin(admin.ModelAdmin):
    """`BaseModelAdmin` selects the panel layout and toolbar automatically. Override `change_form_template` to
    extend the layout with a diagram. For links that filter across relationships, list the permitted field paths
    in `diagram_lookups` on the destination admin.

    [`related_preview(queryset, filters)`](django_admin_change_form/admin.py) returns `items`, `more` and `url`. Pass records the current user can view. The preview and the link to the full list use the same filters.

    ```python
    from django_admin_change_form.admin import related_preview

    preview = related_preview(orders.order_by("-created_at"), {"customer_id": customer.pk})
    ```

    Django builds the toolbar each time it renders a form. Override `BaseModelAdmin.get_admin_toolbar_actions` to
    choose actions
    for the current user and record.
    """

    change_form_template = "django_admin_change_form/change_form.html"

    diagram_lookups: tuple[str, ...] = ()

    def lookup_allowed(self, lookup, value, request=None):
        # Only allow the exact relation paths linked by the diagram. Django
        # already handles the direct FK filters on the immediate children.
        return lookup in self.diagram_lookups or super().lookup_allowed(lookup, value, request=request)

    def get_admin_toolbar_actions(self, request, obj):
        """Return one dictionary per action. Use `label` for the button text and optionally `svg_icon` for its icon.

        - `url` opens a link.
        - `submit_name` submits the edit form with a named button.
        - `dropdown=True` displays `items` that post to `post_url`. An item can request confirmation with `confirm`.

        Django passes the saved record as `obj` on edit and `None` on add. Return an empty list to omit custom actions.
        """
        return []

    def render_change_form(self, request, context, add=False, change=False, form_url="", obj=None):
        context.setdefault("admin_actions", self.get_admin_toolbar_actions(request, obj))
        return super().render_change_form(request, context, add=add, change=change, form_url=form_url, obj=obj)
