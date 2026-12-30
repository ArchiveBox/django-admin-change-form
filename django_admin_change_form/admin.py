from django.contrib import admin


class BaseModelAdmin(admin.ModelAdmin):
    change_form_template = "django_admin_change_form/change_form.html"

    def get_admin_toolbar_actions(self, request, obj):
        """Return extra toolbar actions. Django passes obj=None on add."""
        return []

    def render_change_form(self, request, context, add=False, change=False, form_url="", obj=None):
        context.setdefault("admin_actions", self.get_admin_toolbar_actions(request, obj))
        return super().render_change_form(request, context, add=add, change=change, form_url=form_url, obj=obj)
