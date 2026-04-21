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
