from rest_framework import serializers

from .models import ExchangeRate


class ExchangeRateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExchangeRate
        fields = ["id", "code", "name", "rate", "effective_date", "table"]


class CurrencySerializer(serializers.Serializer):
    code = serializers.CharField()
    name = serializers.CharField()


class FetchRequestSerializer(serializers.Serializer):
    start_date = serializers.DateField(required=False)
    end_date = serializers.DateField(required=False)

    def validate(self, attrs):
        start = attrs.get("start_date")
        end = attrs.get("end_date")
        if start and end and start > end:
            raise serializers.ValidationError(
                "start_date must be on or before end_date."
            )
        return attrs


class GroupedRateSerializer(serializers.Serializer):
    code = serializers.CharField()
    name = serializers.CharField()
    period = serializers.CharField()
    average_rate = serializers.DecimalField(max_digits=12, decimal_places=4)
    min_rate = serializers.DecimalField(max_digits=12, decimal_places=4)
    max_rate = serializers.DecimalField(max_digits=12, decimal_places=4)
    samples = serializers.IntegerField()
