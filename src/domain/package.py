from datetime import date, datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


PACKAGE_TYPES = ("Aventura", "Cultural", "Descanso")


class Package:
    def __init__(
        self,
        name: str,
        start_date: date,
        end_date: date,
        total_spots: int,
        available_spots: int,
        tax_pct: Decimal,
        additional_fees: Decimal = Decimal("0"),
        total_cost: Decimal = Decimal("0"),
        package_id: int | None = None,
        package_type: str = "Aventura",
    ):
        self._package_id = package_id
        self._package_type = package_type
        self._name = name
        self._start_date = start_date
        self._end_date = end_date
        self._total_spots = total_spots
        self._available_spots = available_spots
        self._tax_pct = tax_pct
        self._additional_fees = additional_fees
        self._total_cost = total_cost
        self._destinations = []
        self._validate()

    @property
    def package_type(self) -> str:
        return self._package_type

    @package_type.setter
    def package_type(self, value: str):
        if not isinstance(value, str):
            raise TypeError("El tipo de paquete debe ser texto.")
        value = value.strip().lower()
        for package_type in PACKAGE_TYPES:
            if value == package_type.lower():
                self._package_type = package_type
                return
        raise ValueError(
            "El tipo de paquete debe ser Aventura, Cultural o Descanso."
        )

    @property
    def package_id(self) -> int | None:
        return self._package_id

    @package_id.setter
    def package_id(self, value: int | None):
        if value is not None and (
            isinstance(value, bool) or not isinstance(value, int) or value <= 0
        ):
            raise ValueError("El ID del paquete debe ser un entero positivo.")
        self._package_id = value

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str):
        if not isinstance(value, str):
            raise TypeError("El nombre del paquete debe ser texto.")
        value = value.strip()
        if not value:
            raise ValueError("El nombre del paquete es obligatorio.")
        if len(value) > 100:
            raise ValueError("El nombre del paquete no puede superar 100 caracteres.")
        self._name = value

    @property
    def start_date(self) -> date:
        return self._start_date

    @start_date.setter
    def start_date(self, value: date):
        self._check_date(value, "La fecha de inicio")
        if value > self.end_date:
            raise ValueError("La fecha de inicio no puede ser posterior a la de término.")
        self._start_date = value

    @property
    def end_date(self) -> date:
        return self._end_date

    @end_date.setter
    def end_date(self, value: date):
        self._check_date(value, "La fecha de término")
        if self.start_date > value:
            raise ValueError("La fecha de inicio no puede ser posterior a la de término.")
        self._end_date = value

    @property
    def total_spots(self) -> int:
        return self._total_spots

    @total_spots.setter
    def total_spots(self, value: int):
        value = self._positive_integer(value, "El total de cupos", allow_zero=False)
        if value < self._available_spots:
            raise ValueError("El total de cupos no puede ser menor que los disponibles.")
        self._total_spots = value

    @property
    def available_spots(self) -> int:
        return self._available_spots

    @available_spots.setter
    def available_spots(self, value: int):
        value = self._positive_integer(value, "Los cupos disponibles", allow_zero=True)
        if value > self._total_spots:
            raise ValueError("Los cupos disponibles no pueden superar el total.")
        self._available_spots = value

    @property
    def tax_pct(self) -> Decimal:
        return self._tax_pct

    @tax_pct.setter
    def tax_pct(self, value: Decimal):
        value = self._valid_money(value, "El porcentaje de impuesto")
        if value > Decimal("99.99"):
            raise ValueError("El porcentaje de impuesto no puede superar 99.99.")
        self._tax_pct = value

    @property
    def additional_fees(self) -> Decimal:
        return self._additional_fees

    @additional_fees.setter
    def additional_fees(self, value: Decimal):
        self._additional_fees = self._valid_money(value, "Los cargos adicionales")

    @property
    def total_cost(self) -> Decimal:
        return self._total_cost

    @total_cost.setter
    def total_cost(self, value: Decimal):
        self._total_cost = self._valid_money(value, "El costo total")

    @property
    def destinations(self) -> tuple:
        return tuple(self._destinations)

    @staticmethod
    def _check_date(value: date, field: str):
        if not isinstance(value, date) or isinstance(value, datetime):
            raise TypeError(f"{field} debe ser una fecha válida.")

    @staticmethod
    def _positive_integer(value: int, field: str, allow_zero: bool) -> int:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{field} deben ser un número entero.")
        if value < 0 or (value == 0 and not allow_zero):
            raise ValueError(f"{field} deben ser mayores que cero.")
        return value

    @staticmethod
    def _valid_money(value: Decimal, field: str) -> Decimal:
        try:
            amount = Decimal(str(value))
        except (InvalidOperation, ValueError):
            raise TypeError(f"{field} deben ser un número válido.") from None
        if not amount.is_finite() or amount < 0:
            raise ValueError(f"{field} deben ser un número finito no negativo.")
        if amount > Decimal("99999999.99"):
            raise ValueError(f"{field} no pueden superar 99999999.99.")
        try:
            if amount != amount.quantize(Decimal("0.01")):
                raise ValueError(f"{field} admiten como máximo dos decimales.")
        except InvalidOperation:
            raise ValueError(f"{field} admiten como máximo dos decimales.") from None
        return amount

    def _validate(self):
        self.package_id = self._package_id
        self.package_type = self._package_type
        self.name = self._name
        self._check_date(self._start_date, "La fecha de inicio")
        self._check_date(self._end_date, "La fecha de término")
        self.validate_dates()

        self._total_spots = self._positive_integer(
            self._total_spots, "El total de cupos", allow_zero=False
        )
        self._available_spots = self._positive_integer(
            self._available_spots, "Los cupos disponibles", allow_zero=True
        )
        if self._available_spots > self._total_spots:
            raise ValueError("Los cupos disponibles no pueden superar el total.")

        self.tax_pct = self._tax_pct
        self.additional_fees = self._additional_fees
        self.total_cost = self._total_cost

    def validate_dates(self):
        self._check_date(self.start_date, "La fecha de inicio")
        self._check_date(self.end_date, "La fecha de término")
        if self.start_date > self.end_date:
            raise ValueError("La fecha de inicio no puede ser posterior a la de término.")

    def validate_spots(self):
        if self.total_spots <= 0:
            raise ValueError("El paquete debe tener al menos un cupo.")
        if not 0 <= self.available_spots <= self.total_spots:
            raise ValueError("Los cupos disponibles deben estar entre cero y el total.")

    def add_destination(self, stop):
        from domain.destination import Destination

        if not isinstance(stop, Destination):
            raise TypeError("El destino debe ser una instancia de Destination.")
        if stop in self._destinations:
            raise ValueError("El destino ya está agregado al paquete.")
        self._destinations.append(stop)

    def calculate_total(self) -> Decimal:
        subtotal = Decimal("0")
        for destination in self._destinations:
            subtotal += Decimal(str(destination.base_price))
        subtotal += self.additional_fees
        total = subtotal * (Decimal("1") + self.tax_pct / Decimal("100"))
        self.total_cost = total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        return self.total_cost

    def reserve_spots(self, quantity: int):
        quantity = self._positive_integer(
            quantity, "La cantidad a reservar", allow_zero=False
        )
        if quantity > self.available_spots:
            raise ValueError("No hay suficientes cupos disponibles.")
        self.available_spots -= quantity

    def release_spots(self, quantity: int):
        quantity = self._positive_integer(
            quantity, "La cantidad a liberar", allow_zero=False
        )
        if self.available_spots + quantity > self.total_spots:
            raise ValueError("La cantidad liberada supera los cupos ocupados.")
        self.available_spots += quantity

    def __str__(self) -> str:
        return (
            f"Paquete {self.name} ({self.package_type}): "
            f"{self.start_date} a {self.end_date}, "
            f"{self.available_spots}/{self.total_spots} cupos disponibles, "
            f"costo total {self.total_cost}"
        )