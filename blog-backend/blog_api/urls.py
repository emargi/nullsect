from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import PostViewSet, TagViewSet

router = DefaultRouter()
router.register("posts", PostViewSet, basename="post")
router.register("tags", TagViewSet, basename="tag")

urlpatterns = [
    path("api/", include(router.urls)),
]