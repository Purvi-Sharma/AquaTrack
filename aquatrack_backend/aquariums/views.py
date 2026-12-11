from rest_framework import permissions, viewsets
from aquatrack_backend.permissions import IsOwner
from .models import Aquarium, AquariumImage
from .serializers import AquariumImageSerializer, AquariumSerializer


class AquariumViewSet(viewsets.ModelViewSet):
    serializer_class = AquariumSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]
    filterset_fields = ["category", "is_demo"]
    search_fields = ["name", "location", "description"]
    ordering_fields = ["name", "volume_liters", "setup_date", "updated_at"]

    def get_queryset(self):
        return Aquarium.objects.filter(owner=self.request.user).prefetch_related("images")

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class AquariumImageViewSet(viewsets.ModelViewSet):
    serializer_class = AquariumImageSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]

    def get_queryset(self):
        return AquariumImage.objects.filter(aquarium__owner=self.request.user)
