from rest_framework import permissions, serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView


class VolumeCalcSerializer(serializers.Serializer):
    length_cm = serializers.FloatField(min_value=1)
    width_cm = serializers.FloatField(min_value=1)
    height_cm = serializers.FloatField(min_value=1)
    displacement_pct = serializers.FloatField(min_value=0, max_value=50, default=12)


class WaterChangeCalcSerializer(serializers.Serializer):
    volume_liters = serializers.FloatField(min_value=1)
    change_percent = serializers.FloatField(min_value=1, max_value=90)
    current_nitrate_ppm = serializers.FloatField(min_value=0, default=0)


class SalinityCalcSerializer(serializers.Serializer):
    specific_gravity = serializers.FloatField(min_value=1.0, max_value=1.035)


class VolumeCalculatorView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        s = VolumeCalcSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        d = s.validated_data
        gross_l = (d["length_cm"] * d["width_cm"] * d["height_cm"]) / 1000.0
        net_l = gross_l * (1.0 - d["displacement_pct"] / 100.0)
        return Response(
            {
                "gross_liters": round(gross_l, 2),
                "net_liters": round(net_l, 2),
                "net_us_gallons": round(net_l * 0.264172, 2),
                "explanation": "Gross = (L*W*H)/1000; Net subtracts hardscape/substrate displacement.",
            },
            status=status.HTTP_200_OK,
        )


class WaterChangeCalculatorView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        s = WaterChangeCalcSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        d = s.validated_data
        liters = d["volume_liters"] * (d["change_percent"] / 100.0)
        projected_no3 = d["current_nitrate_ppm"] * (1.0 - d["change_percent"] / 100.0)
        return Response(
            {
                "replace_liters": round(liters, 2),
                "replace_us_gallons": round(liters * 0.264172, 2),
                "marine_salt_grams_35ppt": round(liters * 38.2, 1),
                "projected_nitrate_ppm": round(projected_no3, 2),
                "explanation": "Assumes 0 ppm nitrate RODI replacement water and ~38.2 g/L marine salt mix for 35 ppt.",
            }
        )


class SalinityConverterView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        s = SalinityCalcSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        sg = s.validated_data["specific_gravity"]
        ppt = (sg - 1.0) / 0.000754
        return Response(
            {
                "specific_gravity": sg,
                "ppt": round(ppt, 2),
                "conductivity_ms_cm": round(ppt * 1.514, 2),
                "explanation": "Calculated at 25 C reference temperature.",
            }
        )
