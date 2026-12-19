from django.db import models


class Tag(models.Model):
    """Topic tags used by the frontend filter bar (Posts.jsx)."""

    slug = models.SlugField(max_length=50, unique=True)
    label = models.CharField(max_length=50)  # display label, e.g. "Security"

    class Meta:
        ordering = ["label"]

    def __str__(self):
        return self.label


class Post(models.Model):
    """A blog post matching the shape the frontend expects.

    List/card views use: slug, title, tag, date, read_time, excerpt.
    Detail view additionally returns `body` — a JSON array of blocks:
      {"t": "h2"|"p"|"ul"|"pre"|"quote"|"hr", "v": str}  or
      {"t": "ul", "items": [str, ...]}
    """

    slug = models.SlugField(max_length=120, unique=True)
    title = models.CharField(max_length=255)
    tag = models.ForeignKey(
        Tag, on_delete=models.PROTECT, related_name="posts"
    )
    date = models.DateField()
    read_time = models.CharField(
        max_length=20,
        blank=True,
        help_text="Computed from the body on save, e.g. '8 min'",
    )
    excerpt = models.TextField()
    body = models.JSONField(
        default=list,
        help_text="Array of content blocks rendered by PostPage.jsx",
    )
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date", "-created_at"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        """Keep read_time in sync with the body on every save.

        Runs for the admin, the API, the shell, fixtures and the seed
        command alike, because they all go through Model.save().
        """
        from .reading_time import format_read_time

        self.read_time = format_read_time(self.body)

        # A caller passing update_fields would otherwise skip read_time and
        # leave a stale value in the database, so add it to the write set.
        update_fields = kwargs.get("update_fields")
        if update_fields is not None:
            kwargs["update_fields"] = set(update_fields) | {"read_time"}

        super().save(*args, **kwargs)