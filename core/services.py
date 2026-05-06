from datetime import time
import re
from zoneinfo import ZoneInfo

ECUADOR_TZ = ZoneInfo("America/Guayaquil")

RESTRICTIONS: dict[int, list[int]] = {
    0: [1, 2],
    1: [3, 4],
    2: [5, 6],
    3: [7, 8],
    4: [9, 0],
}

TIME_RANGES: list[tuple[time, time]] = [
    (time(7, 0), time(9, 30)),
    (time(16, 0), time(19, 30)),
]

DAY_NAMES: list[str] = ["lunes", "martes", "miércoles", "jueves", "viernes"]


def normalize_plate(plate: str) -> str:
    return re.sub(r"[\s\-]", "", plate).upper()


def get_last_digit(plate: str) -> int | None:
    digits = re.findall(r"\d", plate)
    return int(digits[-1]) if digits else None


def is_in_restricted_time(t: time) -> bool:
    for start, end in TIME_RANGES:
        if start <= t < end:
            return True
    return False


def check_circulation(plate: str, date_obj, time_obj) -> dict:
    plate_normalized = normalize_plate(plate)
    last_digit = get_last_digit(plate_normalized)

    if last_digit is None:
        return {
            "can_circulate": None,
            "reason": "Formato de placa inválido: no se encontró dígito numérico.",
            "plate_normalized": plate_normalized,
        }

    weekday = date_obj.weekday()

    if weekday not in RESTRICTIONS:
        return {
            "can_circulate": True,
            "reason": "Fin de semana: sin restricción.",
            "plate_normalized": plate_normalized,
        }

    if not is_in_restricted_time(time_obj):
        return {
            "can_circulate": True,
            "reason": "Fuera del horario de restricción.",
            "plate_normalized": plate_normalized,
        }

    restricted_digits = RESTRICTIONS[weekday]
    if last_digit not in restricted_digits:
        return {
            "can_circulate": True,
            "reason": f"El dígito {last_digit} no está restringido este día.",
            "plate_normalized": plate_normalized,
        }


    return {
        "can_circulate": False,
        "reason": (
            f"Dígito {last_digit} está restringido los {DAY_NAMES[weekday]} "
            f"en el horario {time_obj.strftime('%H:%M')}."
        ),
        "plate_normalized": plate_normalized,
    }
