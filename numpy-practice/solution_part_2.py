import numpy as np
import time
from scipy.spatial.distance import cdist

# Task 1
def diag_nonzero_prod_py(matrix):
    prod = 1
    for i in range(min(len(matrix), len(matrix[0]))):
        if matrix[i][i] != 0:
            prod *= matrix[i][i]
    return prod


def diag_nonzero_prod_np(matrix):
    diag = np.diag(matrix)
    return np.prod(diag[diag != 0])


X_list = [[1, 0, 1], [2, 0, 2], [3, 0, 3], [4, 4, 4]]
X_np = np.array(X_list)
print("\nTask 1 (py):", diag_nonzero_prod_py(X_list))
print("Task 1 (np):", diag_nonzero_prod_np(X_np))


# Task 2
def same_multiset_py(x, y):
    return sorted(x) == sorted(y)


def same_multiset_np(x, y):
    return np.array_equal(np.sort(x), np.sort(y))


x_list = [1, 2, 2, 4]
y_list = [4, 2, 1, 2]
print("\nTask 2 (py):", same_multiset_py(x_list, y_list))
print("Task 2 (np):", same_multiset_np(np.array(x_list), np.array(y_list)))


# Task 3
def max_after_zero_py(x):
    return max(x[i] for i in range(1, len(x)) if x[i - 1] == 0)


def max_after_zero_np(x):
    after_zero_mask = x[:-1] == 0
    return x[1:][after_zero_mask].max()


x3_list = [6, 2, 0, 3, 0, 0, 5, 7, 0]
print("\nTask 3 (py):", max_after_zero_py(x3_list))
print("Task 3 (np):", max_after_zero_np(np.array(x3_list)))


# Task 4
def rle_py(x):
    values = [x[0]]
    counts = [1]
    for elem in x[1:]:
        if elem == values[-1]:
            counts[-1] += 1
        else:
            values.append(elem)
            counts.append(1)
    return values, counts


def rle_np(x):
    change_idx = np.where(x[1:] != x[:-1])[0] + 1
    starts = np.concatenate(([0], change_idx))
    ends = np.concatenate((change_idx, [len(x)]))
    return x[starts], ends - starts


x4_list = [2, 2, 2, 3, 3, 3, 5]
print("\nTask 4 (py):", rle_py(x4_list))
print("Task 4 (np):", rle_np(np.array(x4_list)))


# Task 5
def euclidean_dist_py(X, Y):
    result = []
    for row_x in X:
        row_dists = []
        for row_y in Y:
            sq_sum = sum((a - b) ** 2 for a, b in zip(row_x, row_y))
            row_dists.append(sq_sum ** 0.5)
        result.append(row_dists)
    return result


def euclidean_dist_np(X, Y):
    diff = X[:, None, :] - Y[None, :, :]
    return np.sqrt(np.sum(diff ** 2, axis=2))


rng = np.random.default_rng(seed=42)
X5_np = rng.random((200, 50))
Y5_np = rng.random((300, 50))
X5_list = X5_np.tolist()
Y5_list = Y5_np.tolist()

t0 = time.perf_counter()
dist_py = euclidean_dist_py(X5_list, Y5_list)
t_py = time.perf_counter() - t0

t0 = time.perf_counter()
dist_np = euclidean_dist_np(X5_np, Y5_np)
t_np = time.perf_counter() - t0

t0 = time.perf_counter()
dist_scipy = cdist(X5_np, Y5_np, metric="euclidean")
t_scipy = time.perf_counter() - t0

print("\nTask 5:")
print("Matches scipy (py):", np.allclose(dist_py, dist_scipy))
print("Matches scipy (np):", np.allclose(dist_np, dist_scipy))
print(f"Pure Python: {t_py * 1000:.2f} ms")
print(f"NumPy:       {t_np * 1000:.2f} ms")
print(f"SciPy cdist: {t_scipy * 1000:.2f} ms")
