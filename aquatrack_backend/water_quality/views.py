from rest_framework import permissions, viewsets
from aquatrack_backend.permissions import IsOwner
from .models import WaterParameterConfig, WaterTestRecord
from .serializers import WaterParameterConfigSerializer, WaterTestRecordSerializer


class WaterParameterConfigViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = WaterParameterConfig.objects.all()
    serializer_class = WaterParameterConfigSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["category"]


class WaterTestRecordViewSet(viewsets.ModelViewSet):
    serializer_class = WaterTestRecordSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]
    filterset_fields = ["aquarium"]
    ordering_fields = ["tested_at", "ph", "nitrate", "alkalinity"]

    def get_queryset(self):
        return WaterTestRecord.objects.filter(aquarium__owner=self.request.user).select_related("aquarium")
