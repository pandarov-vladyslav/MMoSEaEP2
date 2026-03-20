from itertools import product
import math

# ФУНКЦІЯ ДЛЯ ОБЧИСЛЕННЯ ЗВЕДЕНОГО ЧИСТОГО ДОХОДУ D_j
def calculate_discounted_income(Q, payments, times, r):
    """
    Обчислює зведений чистий дохід кредитного запиту:
    D_j = sum(V_i / (1 + r)^T_i) - Q

    Q        - сума кредиту
    payments - список майбутніх платежів
    times    - список моментів часу надходження платежів
    r        - ставка дисконту
    """
    discounted_sum = 0.0
    for payment, t in zip(payments, times):
        discounted_sum += payment / ((1 + r) ** t)

    return discounted_sum - Q

# ФУНКЦІЯ ДЛЯ ОБЧИСЛЕННЯ ОЧІКУВАНОГО ДОХОДУ ТА РИЗИКУ
def calculate_risk_metrics(D, Q, p):
    """
    Обчислює:
    D_expected - очікуваний зведений чистий дохід
    sigma      - стандартне відхилення

    D - зведений чистий дохід
    Q - сума кредиту
    p - ймовірність неплатоспроможності
    """
    D_expected = D - p * D - 2 * Q * p
    sigma = D * math.sqrt(p * (1 - p))
    return D_expected, sigma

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

# Суми кредитів
Q = [120, 80, 150, 90, 200, 110, 140, 70, 160, 100]

# Графіки платежів по кожній заявці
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

# Ймовірності неплатоспроможності позичальників
p_default = [0.04, 0.03, 0.08, 0.05, 0.10, 0.06, 0.07, 0.03, 0.09, 0.05]

# Нормативна ставка дисконту
r = 0.10

# Доступний ресурс банку
R = 600

# Коефіцієнт несхильності до ризику
lam = 0.02

# ОБЧИСЛЕННЯ D_j, D_expected_j, sigma_j
D = []
D_expected = []
sigma = []

for j in range(len(Q)):
    Dj = calculate_discounted_income(
        Q=Q[j],
        payments=loan_data[j]["payments"],
        times=loan_data[j]["times"],
        r=r
    )
    D.append(Dj)

    Dj_expected, sigma_j = calculate_risk_metrics(
        D=Dj,
        Q=Q[j],
        p=p_default[j]
    )
    D_expected.append(Dj_expected)
    sigma.append(sigma_j)

# ПОШУК ОПТИМАЛЬНОГО ПОРТФЕЛЯ
# ЦІЛЬ: max sum(D_expected_j * x_j) - lam * sum(sigma_j^2 * x_j)
n = len(Q)

best_value = float("-inf")
best_portfolio = None
best_credit_sum = 0
best_expected_income = 0
best_risk = 0

for x in product([0, 1], repeat=n):
    total_credit = sum(Q[j] * x[j] for j in range(n))
    total_expected_income = sum(D_expected[j] * x[j] for j in range(n))
    total_risk = sum((sigma[j] ** 2) * x[j] for j in range(n))

    objective_value = total_expected_income - lam * total_risk

    if total_credit <= R and objective_value > best_value:
        best_value = objective_value
        best_portfolio = x
        best_credit_sum = total_credit
        best_expected_income = total_expected_income
        best_risk = total_risk

# ВИВЕДЕННЯ РЕЗУЛЬТАТІВ
print("Показники кредитних заявок:\n")
for j in range(n):
    print(
        f"{j+1}. {clients[j]} | "
        f"Q = {Q[j]} тис. грн | "
        f"D = {D[j]:.2f} тис. грн | "
        f"E(D) = {D_expected[j]:.2f} тис. грн | "
        f"sigma = {sigma[j]:.2f}"
    )

print("\nОптимальний кредитний портфель з урахуванням ризику:\n")
for j in range(n):
    if best_portfolio[j] == 1:
        print(
            f"{j+1}. {clients[j]} | "
            f"Кредит: {Q[j]} тис. грн | "
            f"D = {D[j]:.2f} | "
            f"E(D) = {D_expected[j]:.2f} | "
            f"sigma = {sigma[j]:.2f}"
        )

print(f"\nСумарний обсяг кредитів: {best_credit_sum} тис. грн")
print(f"Сумарний очікуваний дохід: {best_expected_income:.2f} тис. грн")
print(f"Сумарний ризик: {best_risk:.2f}")
print(f"Значення цільової функції: {best_value:.2f}")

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