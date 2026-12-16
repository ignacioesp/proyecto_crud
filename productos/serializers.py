from rest_framework import serializers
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
