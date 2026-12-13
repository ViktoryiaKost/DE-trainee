import numpy as np

# Exercise 1
rng = np.random.default_rng(seed=42)
arr = rng.integers(0, 11, size=10)
print("Before:", arr)

mask = (arr > 3) & (arr < 8)
arr[mask] *= -1
print("After: ", arr)


# Exercise 2
arr2 = rng.integers(0, 100, size=10)
print("\nExercise 2 before:", arr2)

max_idx = arr2.argmax()
arr2[max_idx] = 0
print("Exercise 2 after: ", arr2)


# Exercise 3
arr3 = np.array([
    [1, 2, 3],
    [4, 5, 6],
])
grids = np.meshgrid(*arr3, indexing="ij")
cartesian = np.stack(grids, axis=-1).reshape(-1, arr3.shape[0])
print("\nExercise 3:\n", cartesian)


# Exercise 4
A = rng.integers(0, 5, size=(8, 3))
B = rng.integers(0, 5, size=(2, 2))
print("\nExercise 4:")
print("A:\n", A)
print("B:\n", B)

matches = A[:, :, None, None] == B
row_mask = matches.any(axis=(1, 3)).all(axis=1)
row_indices = np.where(row_mask)[0]
print("Matching row indices:", row_indices)
print("Matching rows:\n", A[row_mask])


# Exercise 5
M = rng.integers(0, 3, size=(10, 3))
print("\nExercise 5 before:\n", M)

unequal_mask = np.any(M != M[:, :1], axis=1)
result5 = M[unequal_mask]
print("Exercise 5 after:\n", result5)


# Exercise 6
arr6 = np.array([
    [1, 2, 3],
    [4, 5, 6],
    [1, 2, 3],
    [7, 8, 9],
    [4, 5, 6],
])
print("\nExercise 6 before:\n", arr6)

unique_rows = np.unique(arr6, axis=0)
print("Exercise 6 after:\n", unique_rows)
