from rest_framework import serializers

from .models import Post, Tag


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ["slug", "label"]


class PostListSerializer(serializers.ModelSerializer):
    """Card shape: everything PostCard.jsx / Home.jsx need, without body."""

    tag = serializers.CharField(source="tag.slug")

    class Meta:
        model = Post
        fields = ["slug", "title", "tag", "date", "read_time", "excerpt"]


class PostDetailSerializer(serializers.ModelSerializer):
    """Full post shape for PostPage.jsx, including the block array body."""

    tag = serializers.CharField(source="tag.slug")
    # Computed from the body on save; never client-supplied.
    read_time = serializers.CharField(read_only=True)

    class Meta:
        model = Post
        fields = [
            "slug",
            "title",
            "tag",
            "date",
            "read_time",
            "excerpt",
            "body",
        ]