from typing import List, Dict, Tuple
from dataclasses import dataclass

@dataclass
class PrintJob:
    id: str
    volume: float
    priority: int   # 1 (найвищий), 2, 3
    print_time: int # хвилини

@dataclass
class PrinterConstraints:
    max_volume: float
    max_items: int

def _validate_jobs(jobs: List[PrintJob]) -> None:
    for j in jobs:
        if j.volume <= 0:
            raise ValueError(f"Завдання {j.id}: volume має бути > 0")
        if j.print_time <= 0:
            raise ValueError(f"Завдання {j.id}: print_time має бути > 0")
        if j.priority not in (1, 2, 3):
            raise ValueError(f"Завдання {j.id}: priority має бути 1, 2 або 3")

def optimize_printing(print_jobs: List[Dict], constraints: Dict) -> Dict:
    """
    Оптимізує чергу 3D-друку згідно з пріоритетами та обмеженнями принтера.
    Використовує жадібну стратегію:
      1) Беремо найвищий наявний пріоритет, стартуємо новий батч з першого завдання цього пріоритету.
      2) Додаємо у батч інші завдання у порядку зростання пріоритету (спочатку той самий, потім нижчі),
         не перевищуючи max_volume та max_items.
      3) Фіналізуємо батч, додаємо його час до загального (максимальний час серед завдань батчу).
    """
    # Перетворення у dataclass + валідація
    jobs = [PrintJob(**j) for j in print_jobs]
    _validate_jobs(jobs)

    cons = PrinterConstraints(**constraints)
    if cons.max_items <= 0:
        raise ValueError("max_items має бути додатнім")
    if cons.max_volume <= 0:
        raise ValueError("max_volume має бути додатнім")

    # Стабільне впорядкування: спочатку за пріоритетом (1 найвищий), потім за ID
    remaining: List[PrintJob] = sorted(jobs, key=lambda j: (j.priority, j.id))

    total_time = 0
    print_order: List[str] = []

    while remaining:
        # 1) старт нового батчу з найвищого наявного пріоритету
        # (він буде першим у списку remaining завдяки сортуванню)
        batch: List[PrintJob] = []
        batch_volume = 0.0
        batch_max_time = 0

        # беремо перший елемент
        current = remaining.pop(0)
        batch.append(current)
        batch_volume += current.volume
        batch_max_time = max(batch_max_time, current.print_time)
        current_priority = current.priority

        # 2) намагаємось добрати у батч інші завдання, не порушуючи обмежень
        #    дозволено брати той самий або нижчий пріоритет
        i = 0
        while i < len(remaining) and len(batch) < cons.max_items:
            candidate = remaining[i]
            # дозволяємо додавати лише такий самий або нижчий пріоритет
            if candidate.priority >= current_priority:
                # перевіряємо обмеження
                if batch_volume + candidate.volume <= cons.max_volume:
                    # додаємо у батч
                    batch.append(candidate)
                    batch_volume += candidate.volume
                    batch_max_time = max(batch_max_time, candidate.print_time)
                    remaining.pop(i)  # видаляємо з черги (не збільшуємо i)
                    continue
            # якщо не додали — рухаємось далі
            i += 1

        # 3) фіналізуємо батч
        total_time += batch_max_time
        print_order.extend([j.id for j in batch])

    return {
        "print_order": print_order,
        "total_time": total_time
    }

# --- Тестування (надані сценарії) ---
def test_printing_optimization():
    # Тест 1: Моделі однакового пріоритету
    test1_jobs = [
        {"id": "M1", "volume": 100, "priority": 1, "print_time": 120},
        {"id": "M2", "volume": 150, "priority": 1, "print_time": 90},
        {"id": "M3", "volume": 120, "priority": 1, "print_time": 150}
    ]

    # Тест 2: Моделі різних пріоритетів
    test2_jobs = [
        {"id": "M1", "volume": 100, "priority": 2, "print_time": 120},  # лабораторна
        {"id": "M2", "volume": 150, "priority": 1, "print_time": 90},   # дипломна
        {"id": "M3", "volume": 120, "priority": 3, "print_time": 150}   # особистий проєкт
    ]

    # Тест 3: Перевищення обмежень об'єму
    test3_jobs = [
        {"id": "M1", "volume": 250, "priority": 1, "print_time": 180},
        {"id": "M2", "volume": 200, "priority": 1, "print_time": 150},
        {"id": "M3", "volume": 180, "priority": 2, "print_time": 120}
    ]

    constraints = {
        "max_volume": 300,
        "max_items": 2
    }

    print("Тест 1 (однаковий пріоритет):")
    result1 = optimize_printing(test1_jobs, constraints)
    print(f"Порядок друку: {result1['print_order']}")
    print(f"Загальний час: {result1['total_time']} хвилин")

    print("\nТест 2 (різні пріоритети):")
    result2 = optimize_printing(test2_jobs, constraints)
    print(f"Порядок друку: {result2['print_order']}")
    print(f"Загальний час: {result2['total_time']} хвилин")

    print("\nТест 3 (перевищення обмежень):")
    result3 = optimize_printing(test3_jobs, constraints)
    print(f"Порядок друку: {result3['print_order']}")
    print(f"Загальний час: {result3['total_time']} хвилин")

if __name__ == "__main__":
    test_printing_optimization()
