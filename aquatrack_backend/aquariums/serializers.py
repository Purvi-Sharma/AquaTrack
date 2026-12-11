from rest_framework import serializers
from .models import Aquarium, AquariumImage


class AquariumImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = AquariumImage
        fields = ["id", "aquarium", "image", "caption", "is_primary", "uploaded_at"]
        read_only_fields = ["id", "uploaded_at"]

    def validate_image(self, file_obj):
        if file_obj.size > 5 * 1024 * 1024:
            raise serializers.ValidationError("Image size must not exceed 5 MB.")
        if not getattr(file_obj, "content_type", "").startswith("image/"):
            raise serializers.ValidationError("Only valid image uploads are permitted.")
        return file_obj


class AquariumSerializer(serializers.ModelSerializer):
    images = AquariumImageSerializer(many=True, read_only=True)

    class Meta:
        model = Aquarium
        fields = [
            "id",
            "name",
            "category",
            "length_cm",
            "width_cm",
            "height_cm",
            "volume_liters",
            "setup_date",
            "location",
            "description",
            "is_demo",
            "images",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "is_demo", "created_at", "updated_at"]
