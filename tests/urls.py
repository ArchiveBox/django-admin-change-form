from django.contrib import admin
from django.contrib.sites.models import Site
from django.urls import path

from django_admin_change_form.admin import BaseModelAdmin


class SiteAdmin(BaseModelAdmin):
    change_form_template = "site.html"
    fieldsets = (("URLs", {"fields": ["domain"]}), ("Overview", {"fields": ["name"]}))

    def get_admin_toolbar_actions(self, request, obj):
        if not obj:
            return []
        return [{"label": "Visit site", "url": f"https://{obj.domain}/", "svg_icon": "external"}]


admin.site.unregister(Site)
admin.site.register(Site, SiteAdmin)
admin.site.enable_nav_sidebar = False
urlpatterns = [path("admin/", admin.site.urls)]
