import os
from pathlib import Path
from secrets import token_urlsafe

from django.contrib.admin.models import LogEntry
from django.contrib.auth.models import Permission, User
from django.contrib.sites.models import Site
from playwright.sync_api import expect, sync_playwright


def test_change_form(live_server):
    password = token_urlsafe()
    user = User.objects.create_superuser(username="admin", password=password)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 1140, "height": 422})
        assert page.goto(f"{live_server.url}/admin/sites/site/add/").ok
        page.get_by_label("Username:").fill(user.username)
        page.get_by_label("Password:").fill(password)
        page.get_by_role("button", name="Log in").click()
        toolbar = page.get_by_role("toolbar")
        expect(toolbar.get_by_role("button")).to_have_count(1)
        page.locator("#id_domain").fill("docs.python.org")
        page.locator("#id_name").fill("Python documentation")
        if directory := os.getenv("SCREENSHOT_DIR"):
            folder = Path(directory)
            folder.mkdir(parents=True, exist_ok=True)
            page.mouse.move(0, 0)
            page.screenshot(path=folder / "add.png", full_page=True)
        toolbar.get_by_role("button", name="Save").click()
        page.locator("#result_list").get_by_role("link", name="docs.python.org").click()
        expect(page.locator("#id_name")).to_have_value("Python documentation")
        expect(toolbar.get_by_role("button", name="Visit site")).to_have_attribute("href", "https://docs.python.org/")
        page.locator("#id_name").fill("Python docs")
        expect(toolbar).to_have_class("admin-toolbar is-dirty")
        page.locator("#id_name").fill("Python documentation")
        expect(toolbar).to_have_class("admin-toolbar")
        page.locator("#id_name").fill("Python docs")
        toolbar.get_by_role("button", name="Save").click()
        expect(page.locator(".success")).to_contain_text("changed successfully")
        page.reload()
        expect(page.locator("figure [aria-current]")).to_contain_text("Python docs")
        assert page.locator("figure .admin-node svg").count() == 3
        assert page.locator(".admin-section").count() == 2
        if directory:
            page.mouse.move(0, 0)
            page.screenshot(path=folder / "change_form.png", full_page=True)
        page.set_viewport_size({"width": 390, "height": 674})
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        if directory:
            page.screenshot(path=folder / "mobile.png", full_page=True)
        toolbar.get_by_role("button", name="History").click()
        expect(page.get_by_role("heading", name="Change history")).to_be_visible()
        browser.close()
    site = Site.objects.get(domain="docs.python.org")
    assert site.name == "Python docs"
    assert LogEntry.objects.get(user=user, object_id=str(site.pk), action_flag=2).is_change()


def test_view_only(db, client):
    password = token_urlsafe()
    user = User.objects.create_user(username="viewer", password=password, is_staff=True)
    user.user_permissions.add(Permission.objects.get(codename="view_site"))
    site = Site.objects.create(domain="docs.djangoproject.com", name="Django documentation")
    assert client.login(username=user.username, password=password)
    url = f"/admin/sites/site/{site.pk}/change/"
    response = client.get(url)
    assert response.status_code == 200
    assert b"Visit site" in response.content
    assert b"History" in response.content
    assert b"Delete this object" not in response.content
    assert b'name="_continue"' not in response.content
    assert client.post(url, {"domain": site.domain, "name": "Django"}).status_code == 403
    site.refresh_from_db()
    assert site.name == "Django documentation"


def test_related_preview(admin_client, django_assert_num_queries):
    from django_admin_change_form.admin import related_preview

    for name in ("docs", "www", "mail", "devguide"):
        Site.objects.create(domain=f"{name}.python.org", name=name)
    sites = Site.objects.order_by("domain")
    with django_assert_num_queries(1):
        preview = related_preview(sites, {"domain__endswith": ".python.org"})
    assert [site.name for site in preview["items"]] == ["devguide", "docs", "mail"]
    assert preview["more"] is True
    response = admin_client.get(preview["url"])
    assert response.status_code == 200
    assert response.context["cl"].result_count == 4
