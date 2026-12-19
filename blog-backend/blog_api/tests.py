"""Tests for automatic read_time computation."""

from django.test import TestCase

from .models import Post, Tag
from .reading_time import (
    CODE_WPM,
    PROSE_WPM,
    estimate_minutes,
    format_read_time,
    word_counts,
)


def words(n, word="word"):
    return " ".join([word] * n)


class ReadingTimeUnitTests(TestCase):
    """The estimator itself, with no database involved."""

    def test_prose_at_prose_rate(self):
        body = [{"t": "p", "v": words(PROSE_WPM * 3)}]
        self.assertEqual(estimate_minutes(body), 3)

    def test_rounds_up(self):
        # 201 words at 200 wpm is 1.005 minutes -> 2
        body = [{"t": "p", "v": words(PROSE_WPM + 1)}]
        self.assertEqual(estimate_minutes(body), 2)

    def test_floor_is_one_minute(self):
        self.assertEqual(estimate_minutes([]), 1)
        self.assertEqual(estimate_minutes([{"t": "p", "v": "short"}]), 1)

    def test_code_counts_slower_than_prose(self):
        # 200 words: prose is exactly 1 minute, the same words as code
        # take 200/120 = 1.67 -> 2 minutes.
        code_body = [{"t": "pre", "v": words(PROSE_WPM)}]
        prose_body = [{"t": "p", "v": words(PROSE_WPM)}]
        self.assertEqual(estimate_minutes(prose_body), 1)
        self.assertEqual(estimate_minutes(code_body), 2)

    def test_list_items_count_as_prose(self):
        body = [{"t": "ul", "items": [words(PROSE_WPM * 2)]}]
        self.assertEqual(estimate_minutes(body), 2)

    def test_headings_and_rules_add_little(self):
        body = [
            {"t": "h2", "v": "A heading"},
            {"t": "hr"},
            {"t": "p", "v": words(10)},
        ]
        self.assertEqual(estimate_minutes(body), 1)

    def test_markdown_string_input(self):
        # "Title" adds one word, so 401 words -> 2.005 -> 3 minutes.
        md = "# Title\n\n" + words(PROSE_WPM * 2) + "\n"
        self.assertEqual(estimate_minutes(md), 3)

    def test_markdown_heading_words_are_counted(self):
        md = "# " + words(10) + "\n\n" + words(10) + "\n"
        self.assertEqual(word_counts(md)["prose_words"], 20)

    def test_markdown_code_fence_uses_code_rate(self):
        md = "```\n" + words(CODE_WPM * 3) + "\n```\n"
        self.assertEqual(estimate_minutes(md), 3)

    def test_format_is_display_string(self):
        self.assertEqual(format_read_time([{"t": "p", "v": words(400)}]), "2 min")

    def test_word_counts_diagnostics(self):
        body = [{"t": "p", "v": words(50)}, {"t": "pre", "v": words(30)}]
        counts = word_counts(body)
        self.assertEqual(counts["prose_words"], 50)
        self.assertEqual(counts["code_words"], 30)


class ReadTimeOnSaveTests(TestCase):
    """read_time is derived on every save path."""

    def setUp(self):
        self.tag = Tag.objects.create(slug="linux", label="Linux")

    def make(self, body, **kwargs):
        return Post.objects.create(
            slug=kwargs.pop("slug", "a-post"),
            title="A post",
            tag=self.tag,
            date="2026-12-12",
            excerpt="x",
            body=body,
            **kwargs,
        )

    def test_set_on_create(self):
        post = self.make([{"t": "p", "v": words(PROSE_WPM * 4)}])
        self.assertEqual(post.read_time, "4 min")

    def test_recomputed_on_edit(self):
        post = self.make([{"t": "p", "v": words(PROSE_WPM * 2)}])
        self.assertEqual(post.read_time, "2 min")

        post.body = [{"t": "p", "v": words(PROSE_WPM * 6)}]
        post.save()
        post.refresh_from_db()
        self.assertEqual(post.read_time, "6 min")

    def test_recomputed_with_update_fields(self):
        """A partial save must not leave a stale read_time behind."""
        post = self.make([{"t": "p", "v": words(PROSE_WPM * 5)}])
        self.assertEqual(post.read_time, "5 min")

        post.body = [{"t": "p", "v": words(PROSE_WPM)}]
        post.save(update_fields=["body"])
        post.refresh_from_db()
        self.assertEqual(post.read_time, "1 min")

    def test_client_supplied_value_is_overwritten(self):
        post = self.make([{"t": "p", "v": words(PROSE_WPM)}], read_time="99 min")
        self.assertEqual(post.read_time, "1 min")

    def test_empty_body_gets_floor(self):
        post = self.make([])
        self.assertEqual(post.read_time, "1 min")


class AdminFormReadTimeTests(TestCase):
    """The markdown editor path computes read_time from the markdown."""

    def setUp(self):
        self.tag = Tag.objects.create(slug="linux", label="Linux")

    def test_form_computes_from_markdown(self):
        from .forms import PostAdminForm

        # "Intro" adds one word: 601 words -> 3.005 -> 4 minutes.
        md = "# Intro\n\n" + words(PROSE_WPM * 3) + "\n"
        form = PostAdminForm(
            data={
                "slug": "form-post",
                "title": "Form post",
                "tag": self.tag.pk,
                "date": "2026-12-12",
                "excerpt": "x",
                "is_published": "on",
                "body_markdown": md,
            }
        )
        self.assertTrue(form.is_valid(), form.errors)
        post = form.save()
        self.assertEqual(post.read_time, "4 min")

    def test_read_time_not_an_editable_field(self):
        from .forms import PostAdminForm

        self.assertNotIn("read_time", PostAdminForm.base_fields)


class MarkdownConversionTests(TestCase):
    """Regression tests for the markdown -> block conversion."""

    def test_fenced_code_stays_a_pre_block(self):
        """A ``` fence must not be eaten by the inline-code rule.

        The old pattern turned "```bash" into "\bash", i.e. a backspace
        character followed by "ash", and the block became a paragraph.
        """
        from .md_body import markdown_to_body

        md = "```bash\nexiftool -all= image.jpg\n```\n"
        blocks = markdown_to_body(md)
        self.assertEqual(len(blocks), 1)
        self.assertEqual(blocks[0]["t"], "pre")
        self.assertEqual(blocks[0]["v"], "exiftool -all= image.jpg")
        self.assertNotIn("\x08", blocks[0]["v"])

    def test_backslashes_in_replacement_are_literal(self):
        """Captured text containing a backslash must survive verbatim."""
        from .md_body import _clean_inline

        self.assertEqual(_clean_inline(r"`C:\path\to`"), r"C:\path\to")
        self.assertEqual(_clean_inline(r"**C:\temp**"), r"C:\temp")

    def test_inline_code_still_unwrapped(self):
        from .md_body import _clean_inline

        self.assertEqual(_clean_inline("use `ls -la` here"), "use ls -la here")

    def test_full_document_block_types(self):
        from .md_body import markdown_to_body

        md = (
            "## Heading\n\n"
            "A paragraph.\n\n"
            "```\ncode here\n```\n\n"
            "> A quote\n\n"
            "- one\n- two\n\n"
            "---\n\n"
            "Last.\n"
        )
        kinds = [b["t"] for b in markdown_to_body(md)]
        self.assertEqual(
            kinds, ["h2", "p", "pre", "quote", "ul", "hr", "p"]
        )

    def test_round_trip_is_stable(self):
        from .md_body import body_to_markdown, markdown_to_body

        md = (
            "## Heading\n\nText.\n\n```\ncode\n```\n\n"
            "> Quote\n\n- one\n- two\n\n---\n\nEnd.\n"
        )
        first = markdown_to_body(md)
        second = markdown_to_body(body_to_markdown(first))
        self.assertEqual(first, second)


class AdminWidgetTests(TestCase):
    """The body textarea must actually submit its value."""

    def test_textarea_has_a_name_attribute(self):
        """Without name= the browser sends nothing and body is always empty."""
        from .forms import PostAdminForm

        html = str(PostAdminForm()["body_markdown"])
        self.assertIn('name="body_markdown"', html)
        self.assertNotIn('name=""', html)

    def test_textarea_has_an_id(self):
        from .forms import PostAdminForm

        html = str(PostAdminForm()["body_markdown"])
        self.assertIn('id="id_body_markdown"', html)

    def test_no_cols_attribute(self):
        """cols="40" would override the CSS width of the editor."""
        from .forms import PostAdminForm

        html = str(PostAdminForm()["body_markdown"])
        self.assertNotIn("cols=", html)

    def test_existing_body_is_prefilled(self):
        from .forms import PostAdminForm

        tag = Tag.objects.create(slug="linux", label="Linux")
        post = Post.objects.create(
            slug="prefill",
            title="Prefill",
            tag=tag,
            date="2026-12-13",
            excerpt="x",
            body=[{"t": "h2", "v": "Heading"}, {"t": "p", "v": "Text."}],
        )
        html = str(PostAdminForm(instance=post)["body_markdown"])
        self.assertIn("## Heading", html)
        self.assertIn("Text.", html)
