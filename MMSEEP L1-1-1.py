import numpy as np
from scipy.optimize import linprog

# ВИХІДНІ ДАНІ
k = 14
n = 14
m = 14

# p_j - ціна продажу одиниці j-ї продукції
p = np.array([120, 150, 180, 160, 130, 140, 200, 220, 170, 100, 190, 240, 150, 210], dtype=float)

# c_j - собівартість одиниці j-ї продукції
c = np.array([70, 90, 110, 95, 75, 80, 130, 145, 100, 55, 120, 155, 85, 135], dtype=float)

# q_buy[i] - умовна вартість використання / закупівлі одиниці i-го ресурсу
q_buy = np.array([1.2, 1.0, 1.8, 1.4, 1.6, 0.8, 0.6, 0.9, 1.1, 1.5, 0.7, 1.3, 1.0, 1.2], dtype=float)

# q_sell[i] - ціна продажу одиниці i-го ресурсу
q_sell = np.array([0.3, 0.3, 0.5, 0.4, 0.4, 0.2, 0.2, 0.2, 0.3, 0.4, 0.2, 0.3, 0.2, 0.3], dtype=float)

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

# b_i - наявні запаси ресурсів
b = np.array([900, 500, 450, 700, 550, 1200, 800, 950, 600, 1000, 650, 500, 550, 700], dtype=float)

# ЗМІННІ
# T = (x1..xn, y1..ym, v1..vm, w1..wm)
# Розмірність: n + 3m

ix_x_start = 0
ix_y_start = n
ix_v_start = n + m
ix_w_start = n + 2 * m

# ЦІЛЬОВА ФУНКЦІЯ
# max z = sum((p_j - c_j) * x_j) - sum(q_buy_i * y_i)
#         - sum(q_buy_i * v_i) + sum(q_sell_i * w_i)

profit_prod = p - c

# linprog мінімізує, тому беремо мінус від max-функції
c_obj = np.concatenate([
    -profit_prod,   # x
    q_buy,          # y
    q_buy,          # v
    -q_sell         # w
])

# СИСТЕМА ОБМЕЖЕНЬ
# 1) A*x - y = 0
# 2) y - v + w = b

I = np.eye(m)
Z_m_m = np.zeros((m, m))
Z_m_n = np.zeros((m, n))

Aeq_1 = np.hstack([A, -I, Z_m_m, Z_m_m])
Aeq_2 = np.hstack([Z_m_n, I, -I, I])

A_eq = np.vstack([Aeq_1, Aeq_2])
b_eq = np.concatenate([np.zeros(m), b])

# МЕЖІ ЗМІННИХ
x_bounds = [(0, 80)] * n
y_bounds = [(0, None)] * m
v_bounds = [(0, None)] * m
w_bounds = [(0, None)] * m

bounds = x_bounds + y_bounds + v_bounds + w_bounds

# РОЗВ'ЯЗАННЯ
result = linprog(
    c=c_obj,
    A_eq=A_eq,
    b_eq=b_eq,
    bounds=bounds,
    method="highs"
)

# ВИВЕДЕННЯ РЕЗУЛЬТАТІВ
if result.success:
    T = result.x

    x = T[ix_x_start:ix_y_start]
    y = T[ix_y_start:ix_v_start]
    v = T[ix_v_start:ix_w_start]
    w = T[ix_w_start:]

    max_profit = -result.fun

    print("ОПТИМАЛЬНА ВИРОБНИЧА ПРОГРАМА\n")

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

    print(f"\nМаксимальне значення цільової функції: {max_profit:.2f}")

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