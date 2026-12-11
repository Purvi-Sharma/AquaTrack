from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import WaterParameterConfigViewSet, WaterTestRecordViewSet

router = DefaultRouter()
router.register("configs", WaterParameterConfigViewSet, basename="water-param-config")
router.register("tests", WaterTestRecordViewSet, basename="water-test")

urlpatterns = [path("", include(router.urls))]
