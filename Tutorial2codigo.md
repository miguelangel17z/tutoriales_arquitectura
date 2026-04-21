# Tutorial 2 codigo

### Respuesta por consola
![image1](image.png)

### infra/factories.py
~~~python 3.0
import os

from .gateways import BancoNacionalProcesador
import os
from .gateways import BancoNacionalProcesador
from ..domain.interfaces import ProcesadorPago


class MockPaymentProcessor:
    def pagar(self, monto: float) -> bool:
        print(f"[DEBUG] Mock Payment: Procesando pago de ${monto} sin cargo real.")
        return True


class PaymentFactory:
    PROVIDERS_VALIDOS = {'BANCO', 'MOCK'}

    @staticmethod
    def get_processor() -> ProcesadorPago:
        provider = os.getenv('PAYMENT_PROVIDER', 'BANCO')

        if provider not in PaymentFactory.PROVIDERS_VALIDOS:
            raise ValueError(
                f"PAYMENT_PROVIDER='{provider}' no es válido. "
                f"Opciones: {PaymentFactory.PROVIDERS_VALIDOS}"
            )

        if provider == 'MOCK':
            return MockPaymentProcessor()

        return BancoNacionalProcesador()

~~~


### domain/builders.py
~~~ python
from decimal import Decimal

from .logic import CalculadorImpuestos
from ..models import Libro, Orden


class OrdenBuilder:
    def __init__(self):
        self.reset()

    def reset(self):
        self._usuario = None
        self._libro = None
        self._cantidad = 1
        self._direccion = ""

    def con_usuario(self, usuario):
        self._usuario = usuario
        return self

    def con_libro(self, libro_id):
        self._libro = Libro.objects.get(id=libro_id)
        return self

    def con_cantidad(self, cantidad):
        self._cantidad = cantidad
        return self

    def para_envio(self, direccion):
        self._direccion = direccion
        return self

    def build(self) -> Orden:
        if not self._libro:
            raise ValueError("Datos insuficientes para crear la orden.")

        total_unitario = CalculadorImpuestos.obtener_total_con_iva(self._libro.precio)
        total = Decimal(total_unitario) * self._cantidad

        orden = Orden.objects.create(
            usuario=self._usuario,
            libro=self._libro,
            total=total,
            direccion_envio=self._direccion,
        )
        

        self.reset()
        return orden
~~~

Reflexión:
El `OrdenBuilder` reduce el riesgo de errores porque centraliza toda la lógica de construcción de una orden en su propia clase. Sin eso, cada vez que un desarrollador necesite crear una orden tendría que recordar calcular el IVA, validar que el usuario y los productos existan, y guardar correctamente las relaciones.