from django.contrib import admin
from django.urls import include, path

from blog_api.admin import site as admin_site

urlpatterns = [
    path("admin/", admin_site.urls),
    path("", include("blog_api.urls")),
]