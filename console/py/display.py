import pandas as pd
import matplotlib.pyplot as plt

# =========================================================
# CONFIGURATION
# =========================================================

CSV_FILE = "./data/all.csv"

# =========================================================
# LOAD DATA
# =========================================================

def load_data(file_path: str) -> pd.DataFrame:

    df = pd.read_csv(file_path)

    numeric_cols = [
        "Width",
        "Height",
        "Threads",
        "Seed",
        "FillPercent",
        "TimeMs"
    ]

    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col])

    # Keep only AVG rows
    if "Run" in df.columns:
        df = df[df["Run"] == "AVG"].copy()

    # Average time
    df["TimeMs"] = df["TimeMs"] / 250.0

    # Grid labels
    df["SizeLabel"] = (
        df["Width"].astype(str)
        + "x"
        + df["Height"].astype(str)
    )

    df["TotalCells"] = (
        df["Width"] *
        df["Height"]
    )

    return df


# =========================================================
# SPLIT BY ALGORITHM
# =========================================================

def split_algorithms(df):

    datasets = {}

    for algo in df["Algorithm"].unique():

        datasets[algo] = (
            df[df["Algorithm"] == algo]
            .copy()
        )

    return datasets


# =========================================================
# CREATE MERGED DATA
# =========================================================

def create_merged_dataframe(
    sequential_df,
    parallel_df
):

    merged = pd.merge(
        parallel_df,
        sequential_df[[
            "Width",
            "Height",
            "Seed",
            "FillPercent",
            "TimeMs"
        ]],
        on=[
            "Width",
            "Height",
            "Seed",
            "FillPercent"
        ],
        suffixes=("_parallel", "_seq")
    )

    merged["Speedup"] = (
        merged["TimeMs_seq"] /
        merged["TimeMs_parallel"]
    )

    merged["Efficiency"] = (
        merged["Speedup"] /
        merged["Threads"]
    )

    return merged


# =========================================================
# PLOT TIME VS SIZE (PER ALGORITHM)
# =========================================================

def plot_time_vs_size_per_algorithm(df):

    algorithms = df["Algorithm"].unique()

    for algo in algorithms:

        subset = (
            df[df["Algorithm"] == algo]
            .sort_values("TotalCells")
        )

        plt.figure(figsize=(12, 7))

        # Sequential
        if algo == "Sequential":

            plt.plot(
                subset["TotalCells"],
                subset["TimeMs"],
                marker="o",
                linewidth=3,
                label="Sequential"
            )

        else:
            # Parallel versions by thread count
            for threads in sorted(subset["Threads"].unique()):

                thread_subset = (
                    subset[subset["Threads"] == threads]
                    .sort_values("TotalCells")
                )

                plt.plot(
                    thread_subset["TotalCells"],
                    thread_subset["TimeMs"],
                    marker="o",
                    linewidth=2,
                    label=f"{threads} Threads"
                )

        plt.xticks(
            ticks=subset["TotalCells"].unique(),
            labels=subset["SizeLabel"].unique(),
            rotation=45
        )

        plt.title(f"Execution Time vs Grid Size ({algo})")
        plt.xlabel("Grid Size")
        plt.ylabel("Average Time (ms)")

        plt.grid(True, linestyle="--", alpha=0.6)

        plt.legend()

        plt.tight_layout()

        plt.show()


# =========================================================
# SPEEDUP VS THREADS
# =========================================================

def plot_speedup_vs_threads(
    merged,
    algorithm_name
):

    plt.figure(figsize=(10, 6))

    for size in merged["SizeLabel"].unique():

        subset = (
            merged[merged["SizeLabel"] == size]
            .sort_values("Threads")
        )

        plt.plot(
            subset["Threads"],
            subset["Speedup"],
            marker="o",
            linewidth=2,
            label=size
        )

    max_threads = merged["Threads"].max()

    # Ideal line
    plt.plot(
        range(1, max_threads + 1),
        range(1, max_threads + 1),
        linestyle="--",
        label="Ideal Speedup"
    )

    plt.title(f"Speedup vs Threads ({algorithm_name})")
    plt.xlabel("Threads")
    plt.ylabel("Speedup")

    plt.grid(True, linestyle="--", alpha=0.6)

    plt.legend(title="Grid Size")

    plt.tight_layout()

    plt.show()


# =========================================================
# EFFICIENCY VS THREADS
# =========================================================

def plot_efficiency_vs_threads(
    merged,
    algorithm_name
):

    plt.figure(figsize=(10, 6))

    for size in merged["SizeLabel"].unique():

        subset = (
            merged[merged["SizeLabel"] == size]
            .sort_values("Threads")
        )

        plt.plot(
            subset["Threads"],
            subset["Efficiency"],
            marker="o",
            linewidth=2,
            label=size
        )

    plt.title(f"Efficiency vs Threads ({algorithm_name})")
    plt.xlabel("Threads")
    plt.ylabel("Efficiency")

    plt.grid(True, linestyle="--", alpha=0.6)

    plt.legend(title="Grid Size")

    plt.tight_layout()

    plt.show()


# =========================================================
# COMPARE TWO ALGORITHMS BY SPEEDUP
# =========================================================

def compare_algorithms_speedup(
    merged_a,
    merged_b,
    algo_a_name,
    algo_b_name
):

    plt.figure(figsize=(12, 7))

    common_sizes = sorted(
        set(merged_a["SizeLabel"].unique())
        &
        set(merged_b["SizeLabel"].unique())
    )

    for size in ["3000x3000"]:

        subset_a = (
            merged_a[merged_a["SizeLabel"] == size]
            .sort_values("Threads")
        )

        subset_b = (
            merged_b[merged_b["SizeLabel"] == size]
            .sort_values("Threads")
        )

        # Algorithm A
        plt.plot(
            subset_a["Threads"],
            subset_a["Speedup"],
            marker="o",
            linewidth=2,
            linestyle="-",
            label=f"{algo_a_name} - {size}"
        )

        # Algorithm B
        plt.plot(
            subset_b["Threads"],
            subset_b["Speedup"],
            marker="x",
            linewidth=2,
            linestyle="--",
            label=f"{algo_b_name} - {size}"
        )

    max_threads = max(
        merged_a["Threads"].max(),
        merged_b["Threads"].max()
    )

    # Ideal speedup
    plt.plot(
        range(1, max_threads + 1),
        range(1, max_threads + 1),
        linestyle=":",
        color="black",
        label="Ideal Speedup"
    )

    plt.title(
        f"Speedup Comparison: "
        f"{algo_a_name} vs {algo_b_name}"
    )

    plt.xlabel("Threads")
    plt.ylabel("Speedup")

    plt.grid(True, linestyle="--", alpha=0.6)

    plt.legend()

    plt.tight_layout()

    plt.show()


# =========================================================
# PRINT TABLES
# =========================================================

def print_speedup_table(
    merged,
    algorithm_name
):

    table = merged.pivot_table(
        index="SizeLabel",
        columns="Threads",
        values="Speedup"
    )

    size_order = (
        merged[["SizeLabel", "TotalCells"]]
        .drop_duplicates()
        .sort_values("TotalCells")
    )

    table = table.reindex(
        size_order["SizeLabel"]
    )

    table = table.round(2)

    print(
        f"\n===== SPEEDUP TABLE "
        f"({algorithm_name}) =====\n"
    )

    print(table.to_string())


def print_efficiency_table(
    merged,
    algorithm_name
):

    table = merged.pivot_table(
        index="SizeLabel",
        columns="Threads",
        values="Efficiency"
    )

    size_order = (
        merged[["SizeLabel", "TotalCells"]]
        .drop_duplicates()
        .sort_values("TotalCells")
    )

    table = table.reindex(
        size_order["SizeLabel"]
    )

    table = table.round(3)

    print(
        f"\n===== EFFICIENCY TABLE "
        f"({algorithm_name}) =====\n"
    )

    print(table.to_string())


# =========================================================
# MAIN
# =========================================================

def main():

    # Load
    df = load_data(CSV_FILE)

    # Split datasets
    datasets = split_algorithms(df)

    # Sequential
    sequential = datasets["Sequential"]

    # =====================================================
    # 1. EXECUTION TIME PLOTS (SEPARATE)
    # =====================================================

    if False:
        plot_time_vs_size_per_algorithm(df)

    # =====================================================
    # 2. CREATE MERGED DATASETS
    # =====================================================

    merged_results = {}

    for algo in datasets:

        if algo == "Sequential":
            continue

        merged_results[algo] = (
            create_merged_dataframe(
                sequential,
                datasets[algo]
            )
        )

    # =====================================================
    # 3. STANDARD PLOTS
    # =====================================================
    if False:

        for algo, merged in merged_results.items():

            plot_speedup_vs_threads(
                merged,
                algo
            )

            plot_efficiency_vs_threads(
                merged,
                algo
            )

            print_speedup_table(
                merged,
                algo
            )

            print_efficiency_table(
                merged,
                algo
            )

    # =====================================================
    # 4. COMPARISON PLOTS
    # =====================================================

    # OMPRows vs OMPColumns
    # if (
    #     "OMPRows" in merged_results
    #     and
    #     "OMPColumns" in merged_results
    # ):

    #     compare_algorithms_speedup(
    #         merged_results["OMPRows"],
    #         merged_results["OMPColumns"],
    #         "OMPRows",
    #         "OMPColumns"
    #     )

    # OMPRows vs Threads
    if (
        "OMPRows" in merged_results
        and
        "Threads" in merged_results
    ):

        compare_algorithms_speedup(
            merged_results["OMPRows"],
            merged_results["Threads"],
            "OMPRows",
            "Threads"
        )


# =========================================================
# ENTRY POINT
# =========================================================

if __name__ == "__main__":
    main()