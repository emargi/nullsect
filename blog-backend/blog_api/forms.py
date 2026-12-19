from django import forms

from .md_body import body_to_markdown, markdown_to_body
from .models import Post


class MarkdownTextarea(forms.Textarea):
    """Textarea with the NULLSECT preview chrome around it."""

    template_name = "admin/blog_api/markdown_body_widget.html"

    def __init__(self, attrs=None):
        # Textarea's default cols="40" fights the CSS width; drop it.
        super().__init__(attrs=attrs)
        self.attrs.pop("cols", None)


class PostAdminForm(forms.ModelForm):
    """ModelForm whose `body` JSON field is replaced by a markdown editor.

    - `body_markdown` is what the editor shows.
    - On load, existing blocks are converted back to markdown.
    - On save, markdown is converted to blocks and stored in `body`.
    """

    body_markdown = forms.CharField(
        widget=MarkdownTextarea(attrs={"rows": 24, "spellcheck": "false"}),
        required=False,
        label="Body (markdown)",
        help_text=(
            "Markdown -> blocks: ## heading, - list, ``` code ```, "
            "> quote, --- rule, plain text = paragraph. Saved as the "
            "block array the frontend renders."
        ),
    )

    class Meta:
        model = Post
        # `body` excluded on purpose: editors write markdown, not JSON.
        # `read_time` excluded too: it is computed from the body on save.
        fields = [
            "slug",
            "title",
            "tag",
            "date",
            "excerpt",
            "is_published",
            "body_markdown",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields["body_markdown"].initial = body_to_markdown(
                self.instance.body
            )

    def save(self, commit=True):
        instance = super().save(commit=False)
        md = self.cleaned_data.get("body_markdown") or ""
        instance.body = markdown_to_body(md)
        if commit:
            instance.save()
        return instance