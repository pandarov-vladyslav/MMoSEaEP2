import numpy as np
from scipy.optimize import minimize

# ВИХІДНІ ДАНІ
k = 14
n = 14
m = 14

# СЕРЕДНІ значення цін продукції
p_mean = np.array([119, 159, 180, 160, 130, 140, 198, 220, 170, 100, 190, 239, 150, 210], dtype=float)

# собівартість
c = np.array([70, 90, 110, 95, 75, 80, 130, 145, 100, 55, 120, 155, 85, 135], dtype=float)

# СЕРЕДНІ значення вартості ресурсів
q_buy_mean = np.array([1.2, 1.0, 1.7, 1.4, 1.6, 0.8, 0.6, 0.8, 1.0, 1.5, 0.7, 1.3, 1.0, 1.2], dtype=float)
q_sell_mean = np.array([1.2, 1.0, 1.7, 1.4, 1.6, 0.8, 0.6, 0.8, 1.0, 1.5, 0.7, 1.3, 1.0, 1.2], dtype=float)

# СТАНДАРТНІ ВІДХИЛЕННЯ випадкових параметрів
sigma_p = np.array([8, 10, 12, 11, 7, 8, 13, 15, 10, 6, 9, 14, 8, 12], dtype=float)
sigma_q_buy = np.array([1.2, 1.0, 1.8, 1.4, 1.6, 0.8, 0.6, 0.9, 1.1, 1.5, 0.7, 1.3, 1.0, 1.2], dtype=float)
sigma_q_sell = np.array([0.03, 0.03, 0.05, 0.04, 0.04, 0.02, 0.02, 0.02, 0.03, 0.04, 0.02, 0.03, 0.02, 0.03], dtype=float)

# a_ij - норми витрат ресурсів
A = np.array([
    [4,0,1,0,3,3,2,1,2,0,0,0,1,0],
    [1,1,1,2,0,0,3,1,2,0,1,1,2,0],
    [0,4,0,0,0,0,1,2,0,0,1,2,1,0],
    [0,1,3,1,0,0,0,2,1,0,0,0,2,4],
    [0,0,1,4,0,0,1,0,2,1,1,1,2,1],
    [1,2,1,3,1,1,1,2,1,4,2,1,2,1],
    [1,1,2,2,1,1,2,2,2,1,1,1,2,2],
    [2,2,3,2,1,2,3,3,2,1,2,2,2,3],
    [1,1,2,1,1,1,1,2,1,1,1,1,1,2],
    [2,2,3,2,2,2,3,4,2,1,2,2,2,3],
    [1,1,1,1,1,1,1,2,1,1,1,1,1,2],
    [0,2,1,1,0,0,1,3,0,0,0,0,1,4],
    [1,1,2,2,1,1,1,2,2,1,1,1,2,2],
    [1,1,1,1,1,1,2,2,1,1,1,1,1,2]
], dtype=float)

# запаси ресурсів
b = np.array([900, 500, 450, 700, 550, 1200, 800, 950, 600, 1000, 650, 500, 550, 700], dtype=float)

# межі випуску
x_bounds = [(0, 80)] * n
y_bounds = [(0, None)] * m
v_bounds = [(0, None)] * m
w_bounds = [(0, None)] * m
bounds = x_bounds + y_bounds + v_bounds + w_bounds

# коефіцієнт несхильності до ризику
lam = 0.000002

# ІНДЕКСИ
ix_x_start = 0
ix_y_start = n
ix_v_start = n + m
ix_w_start = n + 2 * m

# ЦІЛЬОВА ФУНКЦІЯ
def objective(T):
    x = T[ix_x_start:ix_y_start]
    y = T[ix_y_start:ix_v_start]
    v = T[ix_v_start:ix_w_start]
    w = T[ix_w_start:]
    expected_profit = (
        np.sum((p_mean - c) * x)
        - np.sum(q_buy_mean * y)
        - np.sum(q_buy_mean * v)
        + np.sum(q_sell_mean * w)
    )
    risk = (
        np.sum((sigma_p ** 2) * (x ** 2))
        + np.sum((sigma_q_buy ** 2) * (y ** 2))
        + np.sum((sigma_q_buy ** 2) * (v ** 2))
        + np.sum((sigma_q_sell ** 2) * (w ** 2))
    )
    return -(expected_profit - lam * risk)

# ОБМЕЖЕННЯ
# 1) A*x - y = 0
# 2) y - v + w = b

constraints = []

for i in range(m):
    constraints.append({
        'type': 'eq',
        'fun': lambda T, i=i: np.dot(A[i], T[ix_x_start:ix_y_start]) - T[ix_y_start + i]
    })

for i in range(m):
    constraints.append({
        'type': 'eq',
        'fun': lambda T, i=i: T[ix_y_start + i] - T[ix_v_start + i] + T[ix_w_start + i] - b[i]
    })

# ПОЧАТКОВЕ НАБЛИЖЕННЯ
# беремо допустиму початкову точку:
# x = 0, y = 0, v = 0, w = b

x0 = np.zeros(n + 3 * m)
x0[ix_w_start:] = b

# РОЗВ'ЯЗАННЯ
result = minimize(
    objective,
    x0,
    method="SLSQP",
    bounds=bounds,
    constraints=constraints,
    options={"maxiter": 1000, "ftol": 1e-9, "disp": False}
)

# ВИВЕДЕННЯ
if result.success:
    T = result.x

    x = T[ix_x_start:ix_y_start]
    y = T[ix_y_start:ix_v_start]
    v = T[ix_v_start:ix_w_start]
    w = T[ix_w_start:]

    expected_profit = (
        np.sum((p_mean - c) * x)
        - np.sum(q_buy_mean * y)
        - np.sum(q_buy_mean * v)
        + np.sum(q_sell_mean * w)
    )

    risk = (
        np.sum((sigma_p ** 2) * (x ** 2))
        + np.sum((sigma_q_buy ** 2) * (y ** 2))
        + np.sum((sigma_q_buy ** 2) * (v ** 2))
        + np.sum((sigma_q_sell ** 2) * (w ** 2))
    )

    objective_value = expected_profit - lam * risk

    print("ОПТИМАЛЬНА ВИРОБНИЧА ПРОГРАМА (НЕДЕТЕРМІНОВАНИЙ ВИПАДОК)\n")

    print("Обсяги випуску продукції x_j:")
    for j in range(n):
        print(f"x{j+1:02d} = {x[j]:8.2f}")

    print("\nВикористання ресурсів y_i:")
    for i in range(m):
        print(f"y{i+1:02d} = {y[i]:8.2f}")

    print("\nЗакупівля додаткових ресурсів v_i:")
    for i in range(m):
        print(f"v{i+1:02d} = {v[i]:8.2f}")

    print("\nПродаж надлишкових ресурсів w_i:")
    for i in range(m):
        print(f"w{i+1:02d} = {w[i]:8.2f}")

    print(f"\nОчікуваний прибуток: {expected_profit:.2f}")
    print(f"Показник ризику: {risk:.2f}")
    print(f"Значення згортки критеріїв: {objective_value:.2f}")

    print("\nПеревірка обмежень:")
    print("A*x - y =")
    print(np.round(A @ x - y, 6))

    print("\ny - v + w =")
    print(np.round(y - v + w, 6))

    print("\nb =")
    print(b)

else:
    print("Оптимальний розв'язок не знайдено.")
    print(result.message)