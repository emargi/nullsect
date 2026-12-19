from django.contrib import admin

from .forms import PostAdminForm
from .models import Post, Tag

# NOTE: registration lives on a custom AdminSite (below), NOT on the
# default admin.site. Django's autodiscover only auto-registers models
# decorated with @admin.register, so nothing in this module is decorated.

site = admin.AdminSite(name="nullsect admin")


class PostAdmin(admin.ModelAdmin):
    form = PostAdminForm
    list_display = ["title", "tag", "date", "read_time", "is_published"]
    list_filter = ["tag", "is_published", "date"]
    search_fields = ["title", "excerpt"]
    prepopulated_fields = {"slug": ("title",)}
    date_hierarchy = "date"
    fieldsets = (
        (None, {
            "fields": ("title", "slug", "tag", "date", "is_published"),
        }),
        ("Content", {
            "fields": ("excerpt", "body_markdown"),
        }),
    )


class TagAdmin(admin.ModelAdmin):
    list_display = ["label", "slug", "post_count"]

    @admin.display(description="posts")
    def post_count(self, obj):
        return obj.posts.count()


site.register(Post, PostAdmin)
site.register(Tag, TagAdmin)