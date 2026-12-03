from datetime import date, datetime


class PackageDestination:
    def __init__(
        self,
        package_id: int,
        destination_id: int,
        place: str,
        visit_start_date: date,
        visit_end_date: date,
        status: str,
    ):
        self._package_id = package_id
        self._destination_id = destination_id
        self._place = place
        self._visit_start_date = visit_start_date
        self._visit_end_date = visit_end_date
        self._status = status
        self.package_id = package_id
        self.destination_id = destination_id
        self.place = place
        self.status = status
        self.validate_dates()

    @property
    def package_id(self) -> int:
        return self._package_id

    @package_id.setter
    def package_id(self, value: int):
        self._package_id = self._positive_integer(value, "El ID del paquete")

    @property
    def destination_id(self) -> int:
        return self._destination_id

    @destination_id.setter
    def destination_id(self, value: int):
        self._destination_id = self._positive_integer(value, "El ID del destino")

    @property
    def place(self) -> str:
        return self._place

    @place.setter
    def place(self, value: str):
        if not isinstance(value, str):
            raise TypeError("El lugar debe ser texto.")
        value = value.strip()
        if not value:
            raise ValueError("El lugar es obligatorio.")
        if len(value) > 100:
            raise ValueError("El lugar no puede superar 100 caracteres.")
        self._place = value

    @property
    def visit_start_date(self) -> date:
        return self._visit_start_date

    @visit_start_date.setter
    def visit_start_date(self, value: date):
        self._check_date(value, "La fecha de inicio de visita")
        if value > self.visit_end_date:
            raise ValueError(
                "La fecha de inicio de visita no puede ser posterior a la de término."
            )
        self._visit_start_date = value

    @property
    def visit_end_date(self) -> date:
        return self._visit_end_date

    @visit_end_date.setter
    def visit_end_date(self, value: date):
        self._check_date(value, "La fecha de término de visita")
        if self.visit_start_date > value:
            raise ValueError(
                "La fecha de inicio de visita no puede ser posterior a la de término."
            )
        self._visit_end_date = value

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str):
        if not isinstance(value, str):
            raise TypeError("El estado debe ser texto.")
        value = value.strip()
        if not value:
            raise ValueError("El estado es obligatorio.")
        value = value.lower()
        if value not in ("pending", "in_progress", "completed"):
            raise ValueError(
                "El estado debe ser pendiente, en curso o completado."
            )
        self._status = value

    @staticmethod
    def _positive_integer(value: int, field: str) -> int:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{field} debe ser un número entero.")
        if value <= 0:
            raise ValueError(f"{field} debe ser mayor que cero.")
        return value

    @staticmethod
    def _check_date(value: date, field: str):
        if not isinstance(value, date) or isinstance(value, datetime):
            raise TypeError(f"{field} debe ser una fecha válida.")

    def validate_dates(self):
        self._check_date(self.visit_start_date, "La fecha de inicio de visita")
        self._check_date(self.visit_end_date, "La fecha de término de visita")
        if self.visit_start_date > self.visit_end_date:
            raise ValueError(
                "La fecha de inicio de visita no puede ser posterior a la de término."
            )

    def change_status(self, status: str):
        self.status = status

    def __str__(self) -> str:
        return (
            f"Destino {self.destination_id} en el paquete {self.package_id}: "
            f"{self.place}, del {self.visit_start_date} al {self.visit_end_date}, "
            f"estado {self.status}"
        )