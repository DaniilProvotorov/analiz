import json
from math import ceil, isclose

try:
    with open("pumps.json", "r") as f:
        pumps = json.load(f)
    print("Pumps info loaded successfully")
except (OSError, ValueError):
    print("ERROR: pumps info did not loaded")
    raise SystemExit

# Расход вводится в тех же единицах, что и в полиномах каталога.
ro = float(input("Плотность нефти, кг/м³: "))
H = float(input("Требуемый напор НПС, м: "))
Q = float(input("Объёмный расход, м³/с: "))
if min(ro, H, Q) <= 0:
    raise SystemExit("Плотность, требуемый напор и расход должны быть положительными.")

# True: можно дросселировать.
# False: нельзя дросселировать.
allow_throttling = True
best_name = None
best_power = float("inf")

for name in pumps:
    # При последовательном соединении через каждый насос проходит весь Q.
    a, b, c, d = pumps[name]["H_inds"]
    head = a * Q**3 + b * Q**2 + c * Q + d

    # КПД задан в долях единицы, например 0.80 соответствует 80 %.
    e, f, g, h = pumps[name]["eff_inds"]
    et = e * Q**3 + f * Q**2 + g * Q + h
    if head <= 0 or not 0 < et <= 1:
        continue

    # Напоры складываются. Берём минимальное достаточное число насосов.
    ratio = H / head
    nearest = round(ratio)
    if nearest >= 1 and isclose(ratio, nearest, rel_tol=1e-12):
        n = nearest  # Защита от округления, например 3.0000000000000004.
    else:
        n = ceil(ratio)
    if not allow_throttling and not isclose(n * head, H, rel_tol=1e-12):
        continue

    # Суммарная мощность на валах, кВт. Учитываем весь созданный напор.
    power = n * ro * 9.81 * Q * head / (et * 1000)
    if power < best_power:
        best_name = name
        best_n = n
        best_power = power

if best_name is None:
    print("В каталоге нет подходящего варианта для заданного режима.")
else:
    print("Марка насосов:", best_name)
    print("Количество рабочих насосов:", best_n)
    print(f"Суммарная мощность: {best_power:.2f} кВт")
