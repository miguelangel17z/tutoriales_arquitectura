import traceback

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from tienda_app.infra.factories import PaymentFactory
from tienda_app.services import CompraService

from .serializers import OrdenInputSerializer
import traceback


class CompraAPIView(APIView):
    """
    Endpoint para procesar compras via JSON.
    POST /api/v1/comprar/
    Payload: {"libro_id": 1, "direccion_envio": "Calle 123", "cantidad": 1}
    """

    def post(self, request):
        serializer = OrdenInputSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        datos = serializer.validated_data

        try:
            gateway = PaymentFactory.get_processor()
            servicio = CompraService(procesador_pago=gateway)
            #usuario = request.user if request.user.is_authenticated else None
            resultado = servicio.ejecutar_proceso_compra(
                libro=datos['libro_id'],
                cantidad=datos.get('cantidad', 1),
                direccion=datos.get('direccion_envio', ''),
                usuario=None,
            )

            return Response(
                {
                    'estado': 'exito',
                    'mensaje': f'Orden creada. Total: {resultado}',
                },
                status=status.HTTP_201_CREATED,
            )

        except ValueError as e:
            return Response({'error': str(e)}, status=status.HTTP_409_CONFLICT)
        except Exception as e:

            traceback.print_exc()  # Esto lo imprime en la consola del servidor
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
