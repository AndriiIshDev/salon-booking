from datetime import datetime, timedelta


def free_slots(
    work_start: datetime,
    work_end: datetime,
    busy: list[tuple[datetime, datetime]],
    duration: timedelta,
    step: timedelta = timedelta(minutes=30),
) -> list[datetime]:
    slots = []
    current = work_start
    while current + duration <= work_end:
        end = current + duration
        if all(end <= start or current >= finish for start, finish in busy):
            slots.append(current)
        current += step
    return slots