import random
import time

def find_min_max(arr):
    # Базовий випадок: якщо масив з одного елемента
    if len(arr) == 1:
        return arr[0], arr[0]

    # Якщо масив має два елементи — порівнюємо напряму
    if len(arr) == 2:
        return (arr[0], arr[1]) if arr[0] < arr[1] else (arr[1], arr[0])

    # Розділяємо масив навпіл
    mid = len(arr) // 2
    left_min, left_max = find_min_max(arr[:mid])
    right_min, right_max = find_min_max(arr[mid:])

    # Об’єднуємо результати
    overall_min = left_min if left_min < right_min else right_min
    overall_max = left_max if left_max > right_max else right_max

    return overall_min, overall_max


# Використання і заміри продуктивності 
sizes = [10, 100, 1_000, 10_000, 100_000]
for n in sizes:
    arr = [random.randint(0, 10**6) for _ in range(n)]
    start_time = time.time()
    result = find_min_max(arr)
    duration = time.time() - start_time

    print(f"Мінімум: {result[0]}, Максимум: {result[1]}")
    print(f"n={n:>7} → час виконання: {duration:.6f} сек.")