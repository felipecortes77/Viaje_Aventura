from datetime import datetime
from decimal import Decimal, InvalidOperation


class Booking:
    def __init__(
        self,
        user_id: int,
        package_id: int,
        booking_code: str,
        spot_quantity: int,
        total_cost: Decimal,
        booking_date: datetime,
        status: str,
        booking_id: int | None = None,
    ):
        self._booking_id = booking_id
        self._user_id = user_id
        self._package_id = package_id
        self._booking_code = booking_code
        self._spot_quantity = spot_quantity
        self._total_cost = total_cost
        self._booking_date = booking_date
        self._status = status
        self._validate()

    @property
    def booking_id(self) -> int | None:
        return self._booking_id

    @booking_id.setter
    def booking_id(self, value: int | None):
        if value is not None and (
            isinstance(value, bool) or not isinstance(value, int) or value <= 0
        ):
            raise ValueError("El ID de la reserva debe ser un entero positivo.")
        self._booking_id = value

    @property
    def user_id(self) -> int:
        return self._user_id

    @user_id.setter
    def user_id(self, value: int):
        self._user_id = self._positive_integer(value, "El ID del usuario")

    @property
    def package_id(self) -> int:
        return self._package_id

    @package_id.setter
    def package_id(self, value: int):
        self._package_id = self._positive_integer(value, "El ID del paquete")

    @property
    def booking_code(self) -> str:
        return self._booking_code

    @booking_code.setter
    def booking_code(self, value: str):
        if not isinstance(value, str):
            raise TypeError("El código de reserva debe ser texto.")
        value = value.strip()
        if not value:
            raise ValueError("El código de reserva es obligatorio.")
        if len(value) > 20:
            raise ValueError("El código de reserva no puede superar 20 caracteres.")
        self._booking_code = value

    @property
    def spot_quantity(self) -> int:
        return self._spot_quantity

    @spot_quantity.setter
    def spot_quantity(self, value: int):
        self._spot_quantity = self._positive_integer(value, "La cantidad de cupos")

    @property
    def total_cost(self) -> Decimal:
        return self._total_cost

    @total_cost.setter
    def total_cost(self, value: Decimal):
        self._total_cost = self._valid_money(value, "El costo total")

    @property
    def booking_date(self) -> datetime:
        return self._booking_date

    @booking_date.setter
    def booking_date(self, value: datetime):
        if not isinstance(value, datetime):
            raise TypeError("La fecha de reserva debe incluir fecha y hora.")
        self._booking_date = value

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str):
        if not isinstance(value, str):
            raise TypeError("El estado de la reserva debe ser texto.")
        value = value.strip()
        if not value:
            raise ValueError("El estado de la reserva es obligatorio.")
        if len(value) > 20:
            raise ValueError("El estado de la reserva no puede superar 20 caracteres.")
        self._status = value

    @staticmethod
    def _positive_integer(value: int, field: str) -> int:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{field} debe ser un número entero.")
        if value <= 0:
            raise ValueError(f"{field} debe ser mayor que cero.")
        return value

    @staticmethod
    def _valid_money(value: Decimal, field: str) -> Decimal:
        try:
            amount = Decimal(str(value))
        except (InvalidOperation, ValueError):
            raise TypeError(f"{field} debe ser un número válido.") from None
        if not amount.is_finite() or amount < 0:
            raise ValueError(f"{field} debe ser un número finito no negativo.")
        if amount > Decimal("99999999.99"):
            raise ValueError(f"{field} no puede superar 99999999.99.")
        try:
            if amount != amount.quantize(Decimal("0.01")):
                raise ValueError(f"{field} admite como máximo dos decimales.")
        except InvalidOperation:
            raise ValueError(f"{field} admite como máximo dos decimales.") from None
        return amount

    def _validate(self):
        self.booking_id = self._booking_id
        self.user_id = self._user_id
        self.package_id = self._package_id
        self.booking_code = self._booking_code
        self.spot_quantity = self._spot_quantity
        self.total_cost = self._total_cost
        self.booking_date = self._booking_date
        self.status = self._status

    def calculate_total(self, package) -> Decimal:
        from domain.package import Package

        if not isinstance(package, Package):
            raise TypeError("Debe proporcionar un paquete válido.")
        if package.package_id is not None and package.package_id != self.package_id:
            raise ValueError("El paquete no corresponde a esta reserva.")
        self.total_cost = package.calculate_total() * self.spot_quantity
        return self.total_cost

    def confirm(self):
        if self.status.lower() == "cancelled":
            raise ValueError("No se puede confirmar una reserva cancelada.")
        self.status = "confirmed"

    def cancel(self):
        self.status = "cancelled"

    def __str__(self) -> str:
        return (
            f"Reserva {self.booking_code}: {self.spot_quantity} cupo(s), "
            f"costo {self.total_cost}, estado {self.status}"
        )