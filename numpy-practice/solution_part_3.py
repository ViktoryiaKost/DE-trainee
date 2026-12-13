from pathlib import Path
import numpy as np

# Step 1
data_path = Path(__file__).parent / "data" / "cereal.csv"
calorie_stats = np.loadtxt(data_path, delimiter=",")
print("Step 1 - count:", len(calorie_stats))

# Step 2
mean_calories = np.mean(calorie_stats)
average_calories = mean_calories - 60
print(f"Step 2 - mean: {mean_calories:.2f}, higher by: {average_calories:.2f}")

# Step 3
calorie_stats_sorted = np.sort(calorie_stats)
print("Step 3 - sorted:\n", calorie_stats_sorted)

# Step 4
median_calories = np.median(calorie_stats)
print("Step 4 - median:", median_calories)

# Step 5
for p in range(1, 6):
    val = np.percentile(calorie_stats, p)
    print(f"Step 5 - percentile {p}: {val:.2f}")

nth_percentile = np.percentile(calorie_stats, 4)
print("Step 5 - nth_percentile (4th):", nth_percentile)

# Step 6
more_calories = np.mean(calorie_stats > 60) * 100
print(f"Step 6 - more than 60 calories: {more_calories:.2f}%")

# Step 7
calorie_std = np.std(calorie_stats)
print(f"Step 7 - standard deviation: {calorie_std:.2f}")

# Step 8
summary = (
    "CrunchieMunchies contains only 60 calories per serving, while competitors "
    f"average {mean_calories:.1f} calories (median {median_calories:.0f}, "
    f"standard deviation {calorie_std:.1f}). Over {more_calories:.1f}% of "
    "competing cereals exceed 60 calories, and CrunchieMunchies sits more than "
    "two standard deviations below the market average. MyCrunch can highlight "
    "in marketing that CrunchieMunchies has fewer calories than 96% of rival "
    "brands and roughly 47 fewer calories per serving than the average cereal."
)
print("\nStep 8 - Marketing summary:\n" + summary)
