from django.db.models import Count
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Post, Tag
from .serializers import PostDetailSerializer, PostListSerializer, TagSerializer


class TagViewSet(viewsets.ReadOnlyModelViewSet):
    """GET /api/tags/ -> all tags. GET /api/tags/{slug}/ -> one tag.

    GET /api/tags/{slug}/posts/ -> posts for that tag.
    """

    queryset = Tag.objects.all()
    serializer_class = TagSerializer

    @action(detail=True, methods=["get"])
    def posts(self, request, slug=None):
        tag = self.get_object()
        qs = Post.objects.filter(tag=tag, is_published=True)
        return Response(PostListSerializer(qs, many=True).data)


class PostViewSet(viewsets.ReadOnlyModelViewSet):
    """GET /api/posts/ -> published posts, newest first.
    Supports ?tag=<slug> filtering.
    GET /api/posts/{slug}/ -> full post with body blocks.

    GET /api/posts/home/ -> { featured, latest, total } for Home.jsx.
    """

    queryset = Post.objects.filter(is_published=True)
    lookup_field = "slug"

    def get_serializer_class(self):
        if self.action == "retrieve":
            return PostDetailSerializer
        return PostListSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        tag = self.request.query_params.get("tag")
        if tag:
            qs = qs.filter(tag__slug=tag)
        return qs

    @action(detail=False, methods=["get"])
    def home(self, request):
        """Data the Home page needs in one shot:
        featured (first post), latest (first 3), and total count."""
        qs = self.get_queryset()
        featured = qs.first()
        latest = qs[:3]
        return Response(
            {
                "featured": PostListSerializer(featured).data if featured else None,
                "latest": PostListSerializer(latest, many=True).data,
                "total": qs.count(),
            }
        )