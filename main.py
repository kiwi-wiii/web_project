class Master:
    def __init__(self, master_id: int, name: str):
        self.master_id = master_id
        self.name = name


class Service:
    def __init__(self, service_id: int, title: str, price: int):
        self.service_id = service_id
        self.title = title
        self.price = price


class Appointment:
    def __init__(
        self,
        appointment_id: int,
        client_name: str,
        master_id: int,
        service_id: int,
        time: str,
    ):
        self.id = appointment_id
        self.client_name = client_name
        self.master_id = master_id
        self.service_id = service_id
        self.time = time


masters = [
    Master(1, "Алексей"),
    Master(2, "Дмитрий"),
]

services = [
    Service(1, "Мужская стрижка", 1500),
    Service(2, "Оформление бороды", 900),
]

appointments: list[Appointment] = []


def get_master(master_id: int) -> Master | None:
    for master in masters:
        if master.master_id == master_id:
            return master
    return None


def get_service(service_id: int) -> Service | None:
    for service in services:
        if service.service_id == service_id:
            return service
    return None


def is_working_hours(time_str: str) -> bool:
    try:
        hours, minutes = map(int, time_str.split(":"))
        if not (0 <= hours <= 23 and 0 <= minutes <= 59):
            return False
        total_minutes = hours * 60 + minutes
        # Рабочие часы салона: с 08:00 (480 мин) до 20:00 (1200 мин)
        return 8 * 60 <= total_minutes <= 20 * 60
    except (ValueError, AttributeError):
        return False


def create_appointment(
    client_name: str,
    master_id: int,
    service_id: int,
    time: str,
) -> Appointment | None:
    # Проверка 1: заполнены ли все поля (не пустые строки и не None)
    if (
        not client_name
        or not client_name.strip()
        or master_id is None
        or service_id is None
        or not time
        or not time.strip()
    ):
        return None

    # Проверка 2: попадает ли время в часы работы салона (08:00 - 20:00)
    if not is_working_hours(time.strip()):
        return None

    master = get_master(master_id)
    service = get_service(service_id)

    if master is None or service is None:
        return None

    # Проверка 3: свободен ли выбранный мастер в это время
    for existing in appointments:
        if existing.master_id == master.master_id and existing.time == time.strip():
            return None

    appointment = Appointment(
        appointment_id=len(appointments) + 1,
        client_name=client_name.strip(),
        master_id=master.master_id,
        service_id=service.service_id,
        time=time.strip(),
    )
    appointments.append(appointment)
    return appointment


if __name__ == "__main__":
    # Тест 1: Корректные записи
    first_appointment = create_appointment("Иванова А.А.", 1, 1, "10:00")
    second_appointment = create_appointment("Петрова А.А.", 1, 1, "11:00")
    print("Список записей:")
    for appointment in appointments:
        print(appointment.client_name, appointment.time)

    # Очищаем список для проверки некорректных сценариев (как в примере задания)
    appointments.clear()

    # Тест 2: Частично не заполнены поля
    no_correct_appointment = create_appointment("", 1, 1, "12:00")
    print("После пустого имени:", len(appointments))

    # Тест 3: Некорректное время (нерабочие часы 00:00)
    no_correct_time = create_appointment("Сидорова А.А.", 1, 1, "00:00")
    print("После времени 00:00:", len(appointments))
