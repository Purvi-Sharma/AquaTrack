from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import AquariumImageViewSet, AquariumViewSet

router = DefaultRouter()
router.register("images", AquariumImageViewSet, basename="aquarium-image")
router.register("", AquariumViewSet, basename="aquarium")

urlpatterns = [path("", include(router.urls))]
