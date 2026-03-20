from itertools import product

# ФУНКЦІЯ ДЛЯ ОБЧИСЛЕННЯ ЗВЕДЕНОГО ЧИСТОГО ДОХОДУ D_j
def calculate_discounted_income(Q, payments, times, r):
    """
    Обчислює зведений чистий дохід кредитного запиту:
    D_j = sum( V_i / (1 + r)^T_i ) - Q
    Q        - сума кредиту
    payments - список майбутніх платежів
    times    - список моментів часу надходження платежів
    r        - ставка дисконту
    """
    discounted_sum = 0.0
    for payment, t in zip(payments, times):
        discounted_sum += payment / ((1 + r) ** t)
    return discounted_sum - Q

# ВИХІДНІ ДАНІ
clients = [
    "ТОВ Альфа",
    "ТОВ Бета",
    "ФОП Іваненко",
    "ПП Лотос",
    "ТОВ Сігма",
    "ФОП Петренко",
    "ТОВ Меркурій",
    "ПП Гарант",
    "ТОВ Орбіта",
    "ФОП Савчук"
]

# Суми кредитів Q_j
Q = [120, 80, 150, 90, 200, 110, 140, 70, 160, 100]

# Для кожної заявки задаємо потоки платежів та моменти часу
loan_data = [
    {"payments": [50, 55, 60], "times": [1, 2, 3]},
    {"payments": [30, 35, 38], "times": [1, 2, 3]},
    {"payments": [60, 65, 75], "times": [1, 2, 3]},
    {"payments": [35, 40, 42], "times": [1, 2, 3]},
    {"payments": [80, 90, 95], "times": [1, 2, 3]},
    {"payments": [40, 45, 50], "times": [1, 2, 3]},
    {"payments": [50, 55, 65], "times": [1, 2, 3]},
    {"payments": [25, 30, 32], "times": [1, 2, 3]},
    {"payments": [65, 70, 78], "times": [1, 2, 3]},
    {"payments": [35, 42, 46], "times": [1, 2, 3]},
]

# Нормативна ставка дисконту
r = 0.10

# Доступний ресурс банку
R = 600

# ОБЧИСЛЕННЯ D_j ДЛЯ КОЖНОЇ ЗАЯВКИ
D = []
for j in range(len(Q)):
    Dj = calculate_discounted_income(
        Q=Q[j],
        payments=loan_data[j]["payments"],
        times=loan_data[j]["times"],
        r=r
    )
    D.append(Dj)

# ПОШУК ОПТИМАЛЬНОГО КРЕДИТНОГО ПОРТФЕЛЯ
n = len(Q)

best_income = float("-inf")
best_portfolio = None
best_credit_sum = 0

for x in product([0, 1], repeat=n):
    total_credit = sum(Q[j] * x[j] for j in range(n))
    total_income = sum(D[j] * x[j] for j in range(n))

    if total_credit <= R and total_income > best_income:
        best_income = total_income
        best_portfolio = x
        best_credit_sum = total_credit

# ВИВЕДЕННЯ РЕЗУЛЬТАТІВ
print("Зведений чистий дохід за заявками:\n")
for j in range(n):
    print(f"{j+1}. {clients[j]} | Q = {Q[j]} тис. грн | D = {D[j]:.2f} тис. грн")

print("\nОптимальний кредитний портфель:\n")
for j in range(n):
    if best_portfolio[j] == 1:
        print(f"{j+1}. {clients[j]} | Кредит: {Q[j]} тис. грн | Дохід: {D[j]:.2f} тис. грн")

print(f"\nСумарний обсяг кредитів: {best_credit_sum} тис. грн")
print(f"Сумарний зведений чистий дохід: {best_income:.2f} тис. грн")

#==================================================================================================
# ОПТ. ЗАДАЧА
print("\nЦільова функція:")
print("max Z = ", end="")
for j in range(n):
    if j < n - 1:
        print(f"{D[j]:.2f}*x{j+1} + ", end="")
    else:
        print(f"{D[j]:.2f}*x{j+1}")

print("\nОбмеження:")
print(" ", end="")
for j in range(n):
    if j < n - 1:
        print(f"{Q[j]}*x{j+1} + ", end="")
    else:
        print(f"{Q[j]}*x{j+1} <= {R}")

print("xj ∈ {0, 1},  j = 1, ...,", n)

# ТАБЛИЦЯ РІШЕННЯ
print("\nТаблиця опт. рішень:")
header = f"{'№':<3} {'Клієнт':<20} {'Q, тис. грн':<12} {'D, тис. грн':<12} {'xj':<5} {'Рішення':<5}"
print(header)
print("-" * len(header))

for j in range(n):
    decision = "+" if best_portfolio[j] == 1 else "-"
    print(f"{j+1:<3} {clients[j]:<20} {Q[j]:<12} {D[j]:<12.2f} {best_portfolio[j]:<5} {decision}")
