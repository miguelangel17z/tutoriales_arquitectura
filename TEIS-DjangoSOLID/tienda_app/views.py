from django.shortcuts import render
from django.views import View

from .infra.factories import PaymentFactory
from .services import CompraService
from django.views import View
from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse
from .models import Libro, Inventario
from .infra.factories import PaymentFactory
from .services import CompraRapidaService


class CompraView(View):
    """
    CBV: Vista Basada en Clases.
    Actúa como un "Portero": recibe la petición y delega al servicio.
    """

    template_name = 'tienda_app/compra.html'

    def setup_service(self):
        gateway = PaymentFactory.get_processor()
        return CompraService(procesador_pago = gateway)

    def get(self, request, libro_id):
        servicio = self.setup_service()
        contexto = servicio.obtener_detalle_producto(libro_id)
        return render(request, self.template_name, contexto)

    def post(self, request, libro_id):
        servicio = self.setup_service()
        try:
            servicio.ejecutar_proceso_compra(
                usuario=request.user,
                libro=libro_id,
                cantidad=int(request.POST.get('cantidad', 1)),
                direccion=request.POST.get('direccion', '')
            )
            return HttpResponse("Compra realizada exitosamente.")
        except (ValueError, Exception) as e:
            return render(request, self.template_name, {'error': str(e)}, status=400)
        

class CompraRapidaView(View):
    template_name = 'tienda_app/compra_rapida.html'

    def setup_service(self):  
        gateway = PaymentFactory.get_processor()
        return CompraRapidaService(procesador_pago=gateway)

    def get(self, request, libro_id):
        libro = get_object_or_404(Libro, id=libro_id)
        total = float(libro.precio) * 1.19
        return render(request, self.template_name, {
            'libro': libro,
            'total': total
        })

    def post(self, request, libro_id):
        servicio = self.setup_service()  
        try:
            total = servicio.procesar(libro_id) 
            return HttpResponse(f"Comprado via CBV. Total: ${total}")
        except ValueError as e:
            return HttpResponse(str(e), status=400)