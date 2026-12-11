from django.urls import path
from .views import SalinityConverterView, VolumeCalculatorView, WaterChangeCalculatorView

urlpatterns = [
    path("volume/", VolumeCalculatorView.as_view(), name="calc-volume"),
    path("water-change/", WaterChangeCalculatorView.as_view(), name="calc-water-change"),
    path("salinity/", SalinityConverterView.as_view(), name="calc-salinity"),
]
