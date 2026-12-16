from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import Producto
from .serializers import ProductoSerializer


class ProductoViewSet(viewsets.ModelViewSet):
    serializer_class = ProductoSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        productos = Producto.objects.prefetch_related("skills")

        if self.request.user.is_staff:
            return productos

        return productos.filter(
            propietario=self.request.user
        )

    def perform_create(self, serializer):
        serializer.save(
            propietario=self.request.user
        )
