
from django.shortcuts import get_object_or_404
from django.db import transaction

from .domain.builders import OrdenBuilder
from .domain.logic import CalculadorImpuestos
from .models import Inventario, Libro
from .domain.builders import OrdenBuilder

import logging
logger = logging.getLogger(__name__)


class CompraService:

    """
    SERVICE LAYER: Orquesta la interacción entre el dominio,
    la infraestructura y la base de datos.
    """

    def __init__(self, procesador_pago):
        self.procesador_pago = procesador_pago
        self.builder = OrdenBuilder()

    def obtener_detalle_producto(self, libro_id):
        libro = get_object_or_404(Libro, id=libro_id)
        total = CalculadorImpuestos.obtener_total_con_iva(libro.precio)
        return {"libro": libro, "total": total}

    def ejecutar_proceso_compra(self, usuario, libro, cantidad, direccion):
        libro_real = get_object_or_404(Libro, id=libro)

        inv = Inventario.objects.get(libro=libro)

        if inv.cantidad < cantidad:
            raise ValueError("Stock insuficiente")

        with transaction.atomic():
            orden = (OrdenBuilder()
                .con_usuario(None)
                .con_libro(libro)
                .con_cantidad(cantidad)
                .para_envio(direccion)
                .build())

            if not self.procesador_pago.pagar(orden.total):
                raise Exception("Error en la pasarela de pagos.")

            # ✅ Dentro del atomic, si algo falla arriba esto no se ejecuta
            inv.cantidad -= cantidad
            inv.save()

            logger.info(f"[PAGO] Orden {orden.id} procesada. Total: {orden.total}")
            logger.info(f"[INVENTARIO] Libro '{libro_real.titulo}' stock actualizado: {inv.cantidad + cantidad} → {inv.cantidad}")

        return f"Orden {orden.id} procesada exitosamente."
        
    
class CompraRapidaService:
    def __init__(self, procesador_pago):
        self.procesador_pago = procesador_pago

    def procesar(self, libro_id):
        libro = Libro.objects.get(id=libro_id)
        inv = Inventario.objects.get(libro=libro)

        if inv.cantidad <= 0:
            raise ValueError("No hay existencias.")

        total = CalculadorImpuestos.obtener_total_con_iva(libro.precio)

        if self.procesador_pago.pagar(total):
            inv.cantidad -= 1
            inv.save()
            return total

        return None
