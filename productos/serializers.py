from rest_framework import serializers

from .forms import NOMBRE_MIN, STOCK_MAX
from .models import Producto, Skill


class ProductoSerializer(serializers.ModelSerializer):
    skills = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Skill.objects.all(),
        required=False,
    )

    propietario = serializers.ReadOnlyField(
        source="propietario.username"
    )

    class Meta:
        model = Producto
        fields = [
            "id",
            "nombre",
            "descripcion",
            "precio",
            "stock",
            "skills",
            "propietario",
        ]
        read_only_fields = ["id", "propietario"]

    # Mismas reglas de negocio que el formulario web (productos/forms.py)
    def validate_nombre(self, value):
        value = value.strip()
        if len(value) < NOMBRE_MIN:
            raise serializers.ValidationError(
                f"El nombre debe tener al menos {NOMBRE_MIN} caracteres."
            )
        return value

    def validate_precio(self, value):
        if value < 0:
            raise serializers.ValidationError("El precio no puede ser negativo.")
        return value

    def validate_stock(self, value):
        if value < 0:
            raise serializers.ValidationError("El stock no puede ser negativo.")
        if value > STOCK_MAX:
            raise serializers.ValidationError(
                f"El stock no puede superar {STOCK_MAX} unidades."
            )
        return value
