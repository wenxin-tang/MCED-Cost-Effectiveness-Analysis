# Author: AI
# Reviewer: Wenxin

from pathlib import Path
import matplotlib.pyplot as plt


def plot_usual_care(
    uc_results: list[dict],
    uc_totals: dict
) -> None:
    """Generate figures for the usual care model."""

    output_dir = Path(__file__).resolve().parent / "docs" / "figures"
    output_dir.mkdir(parents=True, exist_ok=True)

    ages = [row["age"] for row in uc_results]
    populations = [row["population"] for row in uc_results]
    diagnoses = [row["total_cases"] for row in uc_results]
    deaths = [row["deaths"] for row in uc_results]

    # Figure 1: Undiagnosed population
    plt.figure(figsize=(8, 5))

    plt.plot(ages, populations, linewidth=2)

    plt.xlabel("Age")
    plt.ylabel("Undiagnosed population")
    plt.title("Undiagnosed Population by Age")

    plt.grid(alpha=0.2)
    plt.tight_layout()
    plt.savefig(output_dir / "uc_population.png", dpi=300)
    plt.close()

    # Figure 2: Annual diagnoses and deaths
    plt.figure(figsize=(8, 5))

    plt.plot(ages, diagnoses, linewidth=2,
             label="Cancer diagnoses")

    plt.plot(ages, deaths, linewidth=2,
             label="Background deaths")

    plt.xlabel("Age")
    plt.ylabel("Expected number of individuals")
    plt.title("Annual Cancer Diagnoses and Background Deaths")

    plt.legend()
    plt.grid(alpha=0.2)
    plt.tight_layout()
    plt.savefig(output_dir / "uc_incidence.png", dpi=300)
    plt.close()

    # Figure 3: Lifetime cancer stage distribution
    stages = ["I", "II", "III", "IV"]
    cases = [uc_totals[stage] for stage in range(1, 5)]
    total = sum(cases)

    colors = ["#91B8B0", "#799EB9", "#D3AD78", "#BE827C"]

    plt.figure(figsize=(8, 5))

    bars = plt.bar(stages, cases, color=colors, width=0.6)

    for bar, count in zip(bars, cases):

        percentage = count / total * 100

        plt.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + total * 0.005,
            f"{count:,.0f}\n({percentage:.1f}%)",
            ha="center",
            va="bottom"
        )

    plt.xlabel("Cancer stage")
    plt.ylabel("Lifetime cancer diagnoses")
    plt.title("Cumulative Cancer Diagnoses by Stage")

    plt.ylim(0, max(cases) * 1.2)
    plt.grid(axis="y", alpha=0.2)
    plt.gca().set_axisbelow(True)

    plt.tight_layout()
    plt.savefig(output_dir / "uc_stage_distribution.png", dpi=300)
    plt.close()
    
    
def plot_mced(
    uc_results: list[dict],
    mced_population: list[dict],
    uc_totals: dict,
    mced_totals: dict,
    stage_shift: dict,
    distributions: dict
) -> None:
    """Generate figures for the MCED screening model."""

    output_dir = Path(__file__).resolve().parent / "docs" / "figures"
    output_dir.mkdir(parents=True, exist_ok=True)

    stages = ["I", "II", "III", "IV"]

    ages = [row["age"] for row in uc_results]

    uc_color = "#799EB9"
    mced_color = "#91B8B0"

    # Figure 4: Stage-shift matrix
    matrix = [
        [
            stage_shift[("lung", uc_stage, mced_stage)]
            for uc_stage in range(1, 5)
        ]
        for mced_stage in range(1, 5)
    ]

    plt.figure(figsize=(6, 5))

    plt.imshow(matrix, cmap="Blues", vmin=0, vmax=1)

    for i in range(4):
        for j in range(4):
            value = matrix[i][j]

            plt.text(
                j, i,
                f"{value:.2f}",
                ha="center",
                va="center",
                color="white" if value > 0.5 else "black"
            )

    plt.xticks(range(4), stages)
    plt.yticks(range(4), stages)

    plt.xlabel("Original UC stage")
    plt.ylabel("MCED stage")
    plt.title("Lung Cancer Stage-shift Matrix")

    plt.colorbar(label="Probability")
    plt.tight_layout()
    plt.savefig(output_dir / "mced_stage_shift.png", dpi=300)
    plt.close()

    # Figure 5: Time-shift distributions
    plt.figure(figsize=(8, 5))

    for target_stage in [1, 2, 3]:

        distribution = distributions[
            ("lung", 4, target_stage)
        ]

        years = sorted(distribution)

        probabilities = [
            distribution[year] for year in years
        ]

        plt.plot(
            years,
            probabilities,
            marker="o",
            label=f"Stage IV to {stages[target_stage - 1]}"
        )

    plt.xlabel("Years of earlier diagnosis")
    plt.ylabel("Probability")
    plt.title("Time-shift Distributions for Lung Cancer")

    plt.legend()
    plt.grid(alpha=0.2)
    plt.tight_layout()
    plt.savefig(output_dir / "mced_time_shift.png", dpi=300)
    plt.close()

    # Figure 6: Annual cancer diagnoses
    uc_diagnoses = [
        row["total_cases"] for row in uc_results
    ]

    mced_diagnoses = [
        row["diagnoses"] for row in mced_population
    ]

    plt.figure(figsize=(8, 5))

    plt.plot(
        ages, uc_diagnoses,
        color=uc_color,
        linewidth=2,
        label="Usual Care"
    )

    plt.plot(
        ages, mced_diagnoses,
        color=mced_color,
        linewidth=2,
        label="MCED + UC"
    )

    plt.xlabel("Age")
    plt.ylabel("Expected cancer diagnoses")
    plt.title("Annual Cancer Diagnoses by Strategy")

    plt.legend()
    plt.grid(alpha=0.2)
    plt.tight_layout()
    plt.savefig(output_dir / "mced_annual_diagnoses.png", dpi=300)
    plt.close()

    # Figure 7: Cancer stage distribution
    uc_cases = [
        uc_totals[stage] for stage in range(1, 5)
    ]

    mced_cases = [
        mced_totals[stage] for stage in range(1, 5)
    ]

    x = list(range(4))
    width = 0.35

    plt.figure(figsize=(8, 5))

    uc_bars = plt.bar(
        [i - width / 2 for i in x],
        uc_cases,
        width,
        color=uc_color,
        label="Usual Care"
    )

    mced_bars = plt.bar(
        [i + width / 2 for i in x],
        mced_cases,
        width,
        color=mced_color,
        label="MCED + UC"
    )

    plt.bar_label(uc_bars, fmt="%.0f", padding=3)
    plt.bar_label(mced_bars, fmt="%.0f", padding=3)

    plt.xticks(x, stages)
    plt.xlabel("Cancer stage")
    plt.ylabel("Cumulative cancer diagnoses")
    plt.title("Cancer Stage Distribution by Strategy")

    plt.ylim(0, max(uc_cases + mced_cases) * 1.2)
    plt.legend()
    plt.grid(axis="y", alpha=0.2)
    plt.gca().set_axisbelow(True)

    plt.tight_layout()
    plt.savefig(output_dir / "mced_stage_distribution.png", dpi=300)
    plt.close()

    # Figure 8: Undiagnosed population
    uc_pop = [
        row["population"] for row in uc_results
    ]

    mced_pop = [
        row["population"] for row in mced_population
    ]

    difference = [
        mced - uc
        for uc, mced in zip(uc_pop, mced_pop)
    ]

    fig, axes = plt.subplots(
        2, 1,
        figsize=(8, 7),
        sharex=True,
        gridspec_kw={"height_ratios": [2, 1]}
    )

    # Population trajectories
    axes[0].plot(
        ages, uc_pop,
        color=uc_color,
        linewidth=2,
        label="Usual Care"
    )

    axes[0].plot(
        ages, mced_pop,
        color=mced_color,
        linewidth=2,
        label="MCED + UC"
    )

    axes[0].set_ylabel("Undiagnosed population")
    axes[0].set_title("Undiagnosed Population by Strategy")
    axes[0].legend()
    axes[0].grid(alpha=0.2)

    # Population difference
    axes[1].plot(
        ages, difference,
        color=mced_color,
        linewidth=2
    )

    axes[1].axhline(0, color="gray", linestyle="--")

    axes[1].fill_between(
        ages, difference, 0,
        color=mced_color,
        alpha=0.2
    )

    axes[1].set_xlabel("Age")
    axes[1].set_ylabel("MCED − UC")
    axes[1].grid(alpha=0.2)

    plt.tight_layout()
    plt.savefig(output_dir / "mced_population.png", dpi=300)
    plt.close()
        
        
def plot_economic(
    uc_cost: dict,
    mced_cost: dict,
    uc_workup: dict,
    mced_workup: dict,
    uc_treatment: dict,
    mced_treatment: dict,
    true_positives: dict,
    cohort_size: float
) -> None:
    """Generate figures for economic evaluation."""

    output_dir = Path(__file__).resolve().parent / "docs" / "figures"
    output_dir.mkdir(parents=True, exist_ok=True)

    uc_color = "#799EB9"
    mced_color = "#91B8B0"

    # Figure 9: Diagnostic events
    fig, axes = plt.subplots(
        1, 2,
        figsize=(11, 5)
    )

    # Conventional screening events
    bars = axes[0].bar(
        ["Usual Care", "MCED + UC"],
        [uc_workup["uc_fp"], mced_workup["uc_fp"]],
        color=[uc_color, mced_color],
        width=0.5
    )

    axes[0].bar_label(
        bars, fmt="%.0f", padding=4
    )

    axes[0].set_title("Conventional Screening")
    axes[0].set_ylabel("Expected number of events")
    axes[0].set_ylim(0, uc_workup["uc_fp"] * 1.2)

    # MCED screening events
    labels = [
        "False positives",
        "True positives",
        "Incorrect CSO"
    ]

    values = [
        mced_workup["mced_fp"],
        sum(true_positives.values()),
        mced_workup["incorrect_cso"]
    ]

    bars = axes[1].bar(
        labels, values,
        color=mced_color,
        width=0.5
    )

    axes[1].bar_label(
        bars, fmt="%.0f", padding=4
    )

    axes[1].set_title("MCED Screening")
    axes[1].set_ylabel("Expected number of events")
    axes[1].set_ylim(0, max(values) * 1.2)

    for ax in axes:
        ax.grid(axis="y", alpha=0.2)
        ax.set_axisbelow(True)

    fig.suptitle("Diagnostic Events by Strategy")

    plt.tight_layout()
    plt.savefig(output_dir / "diagnostic_events.png", dpi=300)
    plt.close()

    width = 0.35


    # Figure 10: Screening and workup costs
    labels = [
        "UC screening",
        "MCED screening",
        "UC FP",
        "MCED FP",
        "Incorrect CSO"
    ]

    uc_values = [
        uc_cost["uc_cost"],
        uc_cost["mced_cost"],
        uc_workup["uc_fp_cost"],
        uc_workup["mced_fp_cost"],
        uc_workup["cso_cost"]
    ]

    mced_values = [
        mced_cost["uc_cost"],
        mced_cost["mced_cost"],
        mced_workup["uc_fp_cost"],
        mced_workup["mced_fp_cost"],
        mced_workup["cso_cost"]
    ]

    x = list(range(len(labels)))

    plt.figure(figsize=(10, 5))

    uc_bars = plt.bar(
        [i - width / 2 for i in x],
        [v / cohort_size for v in uc_values],
        width,
        color=uc_color,
        label="Usual Care"
    )

    mced_bars = plt.bar(
        [i + width / 2 for i in x],
        [v / cohort_size for v in mced_values],
        width,
        color=mced_color,
        label="MCED + UC"
    )

    # Add value labels
    for bars in [uc_bars, mced_bars]:
        plt.bar_label(
            bars,
            labels=[
                f"${bar.get_height():,.0f}"
                if bar.get_height() > 0 else ""
                for bar in bars
            ],
            padding=4,
            fontsize=9
        )

    plt.xticks(x, labels, rotation=15)
    plt.ylabel("Discounted cost per person ($)")
    plt.title("Screening and Diagnostic Workup Costs")

    plt.ylim(
        0,
        max(uc_values + mced_values) / cohort_size * 1.2
    )

    plt.legend()
    plt.grid(axis="y", alpha=0.2)
    plt.gca().set_axisbelow(True)

    plt.tight_layout()
    plt.savefig(output_dir / "screening_workup_costs.png", dpi=300)
    plt.close()

    # Figure 11: Treatment costs by stage
    stages = ["I", "II", "III", "IV"]

    uc_stage = [
        uc_treatment["stage_costs"][s] / cohort_size
        for s in range(1, 5)
    ]

    mced_stage = [
        mced_treatment["stage_costs"][s] / cohort_size
        for s in range(1, 5)
    ]

    x = list(range(4))

    plt.figure(figsize=(8, 5))

    uc_bars = plt.bar(
        [i - width / 2 for i in x],
        uc_stage, width,
        color=uc_color,
        label="Usual Care"
    )

    mced_bars = plt.bar(
        [i + width / 2 for i in x],
        mced_stage, width,
        color=mced_color,
        label="MCED + UC"
    )

    plt.bar_label(uc_bars, fmt="%.0f", padding=3)
    plt.bar_label(mced_bars, fmt="%.0f", padding=3)

    plt.xticks(x, stages)
    plt.xlabel("Cancer stage")
    plt.ylabel("Discounted cost per person ($)")
    plt.title("Cancer Treatment Costs by Stage")
    plt.ylim(0, max(uc_stage + mced_stage) * 1.2)
    plt.legend()
    plt.grid(axis="y", alpha=0.2)
    plt.tight_layout()
    plt.savefig(output_dir / "treatment_costs_by_stage.png", dpi=300)
    plt.close()

    # Figure 12: Total healthcare costs
    uc_components = [
        uc_cost["total_cost"] / cohort_size,
        uc_workup["total_cost"] / cohort_size,
        uc_treatment["total_cost"] / cohort_size
    ]

    mced_components = [
        mced_cost["total_cost"] / cohort_size,
        mced_workup["total_cost"] / cohort_size,
        mced_treatment["total_cost"] / cohort_size
    ]

    components = ["Screening", "Workup", "Treatment"]
    colors = ["#799EB9", "#D3AD78", "#91B8B0"]

    strategies = ["Usual Care", "MCED + UC"]
    bottom = [0.0, 0.0]

    plt.figure(figsize=(7, 6))

    for i, component in enumerate(components):

        values = [
            uc_components[i],
            mced_components[i]
        ]

        bars = plt.bar(
            strategies, values,
            bottom=bottom,
            color=colors[i],
            width=0.5,
            label=component
        )

        plt.bar_label(
            bars,
            labels=[f"${v:,.0f}" for v in values],
            label_type="center"
        )

        bottom = [
            b + v for b, v in zip(bottom, values)
        ]

    for i, total in enumerate(bottom):
        plt.text(
            i, total + 1500,
            f"${total:,.0f}",
            ha="center"
        )

    plt.ylabel("Discounted cost per person ($)")
    plt.title("Total Healthcare Costs by Strategy")
    plt.ylim(0, max(bottom) * 1.15)
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_dir / "total_healthcare_costs.png", dpi=300)
    plt.close()

    # Figure 13: Incremental cost breakdown
    differences = [
        m - u
        for u, m in zip(uc_components, mced_components)
    ]

    differences.append(sum(differences))

    labels = [
        "Screening", "Workup", "Treatment", "Net cost"
    ]

    colors = [
        "#799EB9" if v >= 0 else "#91B8B0"
        for v in differences
    ]

    colors[-1] = "#526E90"

    plt.figure(figsize=(8, 5))

    bars = plt.bar(
        labels, differences,
        color=colors, width=0.6
    )

    plt.bar_label(
        bars,
        labels=[f"+${v:,.0f}" if v >= 0 else f"-${abs(v):,.0f}" for v in differences],
        padding=5
    )

    plt.axhline(0, color="gray", linewidth=1)
    plt.ylabel("Incremental cost per person ($)")
    plt.title("Incremental Cost Breakdown")
    plt.ylim(
        min(differences) * 1.3,
        max(differences) * 1.2
    )
    plt.grid(axis="y", alpha=0.2)
    plt.tight_layout()
    plt.savefig(output_dir / "incremental_costs.png", dpi=300)
    plt.close()
    
    
def plot_health(
    uc_ly: dict,
    mced_ly: dict,
    uc_qaly: dict,
    mced_qaly: dict,
    cohort_size: float
) -> None:
    """Generate health outcome figures."""

    output_dir = Path(__file__).resolve().parent / "docs" / "figures"
    output_dir.mkdir(parents=True, exist_ok=True)

    strategies = ["Usual Care", "MCED + UC"]
    colors = ["#799EB9", "#91B8B0"]

    # Figure 14: Life years
    pre_ly = [
        uc_ly["pre_diagnosis_ly"] / cohort_size,
        mced_ly["pre_diagnosis_ly"] / cohort_size
    ]

    post_ly = [
        uc_ly["post_diagnosis_ly"] / cohort_size,
        mced_ly["post_diagnosis_ly"] / cohort_size
    ]

    plt.figure(figsize=(7, 6))

    pre_bars = plt.bar(
        strategies, pre_ly,
        color=colors[0], width=0.5,
        label="Pre-diagnosis LY"
    )

    post_bars = plt.bar(
        strategies, post_ly,
        bottom=pre_ly,
        color=colors[1], width=0.5,
        label="Post-diagnosis LY"
    )

    for bars in [pre_bars, post_bars]:
        plt.bar_label(
            bars, fmt="%.2f",
            label_type="center"
        )

    totals = [
        uc_ly["ly_per_person"],
        mced_ly["ly_per_person"]
    ]

    for i, total in enumerate(totals):
        plt.text(i, total + 0.3, f"{total:.2f}", ha="center")

    plt.ylabel("Discounted life years per person")
    plt.title("Life Years by Strategy")
    plt.ylim(0, max(totals) * 1.2)
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_dir / "life_years.png", dpi=300)
    plt.close()

    # Figure 15: Quality-adjusted life years
    uc_values = [
        uc_qaly["pre_diagnosis_qaly"] / cohort_size,
        uc_qaly["post_diagnosis_qaly"] / cohort_size,
        uc_qaly["qaly_per_person"]
    ]

    mced_values = [
        mced_qaly["pre_diagnosis_qaly"] / cohort_size,
        mced_qaly["post_diagnosis_qaly"] / cohort_size,
        mced_qaly["qaly_per_person"]
    ]

    labels = [
        "Pre-diagnosis",
        "Post-diagnosis",
        "Total QALY"
    ]

    x = list(range(len(labels)))
    width = 0.35

    plt.figure(figsize=(8, 5))

    uc_bars = plt.bar(
        [i - width / 2 for i in x],
        uc_values, width,
        color=colors[0],
        label="Usual Care"
    )

    mced_bars = plt.bar(
        [i + width / 2 for i in x],
        mced_values, width,
        color=colors[1],
        label="MCED + UC"
    )

    plt.bar_label(uc_bars, fmt="%.2f", padding=4)
    plt.bar_label(mced_bars, fmt="%.2f", padding=4)

    plt.xticks(x, labels)
    plt.ylabel("Discounted QALYs per person")
    plt.title("Quality-adjusted Life Years by Strategy")
    plt.ylim(0, max(uc_values + mced_values) * 1.2)
    plt.legend()
    plt.grid(axis="y", alpha=0.2)
    plt.tight_layout()
    plt.savefig(output_dir / "qalys.png", dpi=300)
    plt.close()

    # Figure 16: Incremental health outcomes
    differences = [
        mced_ly["ly_per_person"] - uc_ly["ly_per_person"],
        mced_qaly["qaly_per_person"] - uc_qaly["qaly_per_person"]
    ]

    plt.figure(figsize=(6, 5))

    bars = plt.bar(
        ["LY gained", "QALY gained"],
        differences,
        color=colors,
        width=0.5
    )

    plt.bar_label(bars, fmt="%.4f", padding=4)

    plt.axhline(0, color="gray", linewidth=1)
    plt.ylabel("Incremental outcome per person")
    plt.title("Incremental Health Outcomes")
    plt.margins(y=0.2)
    plt.grid(axis="y", alpha=0.2)
    plt.tight_layout()
    plt.savefig(output_dir / "incremental_health.png", dpi=300)
    plt.close()
    
    
def plot_cost_effectiveness(
    cea_results: dict
) -> None:
    """Generate the cost-effectiveness plane."""

    output_dir = Path(__file__).resolve().parent / "docs" / "figures"
    output_dir.mkdir(parents=True, exist_ok=True)

    incremental_cost = cea_results["incremental_cost"]
    incremental_qaly = cea_results["incremental_qaly"]
    icer = cea_results["icer"]

    x_max = max(abs(incremental_qaly) * 1.8, 0.1)
    y_max = max(abs(incremental_cost) * 1.5, 100000 * x_max)

    x = [-x_max, x_max]

    plt.figure(figsize=(8, 6))

    # Willingness-to-pay thresholds
    for wtp in [50000, 100000]:

        plt.plot(
            x,
            [wtp * q for q in x],
            linestyle="--",
            label=f"${wtp:,.0f}/QALY"
        )

    plt.axhline(0, color="gray", linewidth=1)
    plt.axvline(0, color="gray", linewidth=1)

    plt.scatter(
        incremental_qaly,
        incremental_cost,
        color="#526E90",
        s=80,
        zorder=5,
        label="MCED + UC"
    )

    label = "MCED + UC"

    if icer is not None:
        label += f"\nICER = ${icer:,.0f}/QALY"

    plt.annotate(
        label,
        (incremental_qaly, incremental_cost),
        xytext=(10, 10),
        textcoords="offset points"
    )

    plt.xlim(-x_max, x_max)
    plt.ylim(-y_max, y_max)

    plt.xlabel("Incremental QALY per person")
    plt.ylabel("Incremental cost per person ($)")
    plt.title("Cost-effectiveness Plane")

    plt.legend()
    plt.grid(alpha=0.2)
    plt.tight_layout()
    plt.savefig(output_dir / "cost_effectiveness_plane.png", dpi=300)
    plt.close()
    
    
    
def plot_risk_analysis(results: list[dict]) -> None:
    """Generate baseline cancer risk analysis figures."""

    output_dir = Path(__file__).resolve().parent / "docs" / "figures"
    output_dir.mkdir(parents=True, exist_ok=True)

    risks = [row["risk_multiplier"] for row in results]

    uc_color = "#799EB9"
    mced_color = "#91B8B0"

    # Figures 18–21
    plot_settings = [
        (
            "Cancer Diagnoses and Stage Shifts by Baseline Risk",
            "Expected number of cases",
            "risk_cancer_diagnoses.png",
            [
                ("uc_diagnoses", "Ordinary cancer diagnoses (UC)", uc_color),
                ("stage_shifted_cases", "Stage-shifted cases", mced_color)
            ]
        ),
        (
            "Late-stage Diagnoses by Baseline Risk",
            "Expected Stage III–IV diagnoses",
            "risk_late_stage.png",
            [
                ("uc_late_stage", "Usual Care", uc_color),
                ("mced_late_stage", "MCED + UC", mced_color)
            ]
        ),
        (
            "Incremental Costs by Baseline Risk",
            "Discounted incremental cost per person ($)",
            "risk_incremental_costs.png",
            [
                (
                    "incremental_screening_cost",
                    "Screening",
                    uc_color
                ),
                (
                    "incremental_workup_cost",
                    "Diagnostic workup",
                    "#D3AD78"
                ),
                (
                    "incremental_treatment_cost",
                    "Treatment",
                    mced_color
                ),
                (
                    "incremental_cost",
                    "Total",
                    "#526E90"
                )
            ]
        ),
        (
            "Incremental QALYs by Baseline Risk",
            "Discounted incremental QALYs per person",
            "risk_incremental_qalys.png",
            [
                (
                    "incremental_qaly",
                    "QALYs gained",
                    mced_color
                )
            ]
        )
    ]

    for title, ylabel, filename, series in plot_settings:

        plt.figure(figsize=(8, 5))

        for key, label, color in series:

            values = [row[key] for row in results]

            plt.plot(
                risks,
                values,
                marker="o",
                color=color,
                label=label,
                linewidth=2
            )

        plt.axvline(
            1.0,
            color="gray",
            linestyle="--",
            alpha=0.6,
            label="Base case"
        )

        plt.axhline(0, color="gray", linewidth=0.8)

        plt.xlabel("Baseline cancer risk multiplier")
        plt.ylabel(ylabel)
        plt.title(title)
        plt.xticks(risks)
        plt.legend()
        plt.grid(alpha=0.2)
        plt.tight_layout()

        plt.savefig(output_dir / filename, dpi=300)
        plt.close()

     # Figure 22: ICER by baseline cancer risk
    plt.figure(figsize=(9, 6))

    icers = [row["icer"] for row in results]

    plt.plot(
        risks,
        icers,
        marker="o",
        color=uc_color,
        linewidth=2,
        label="ICER"
    )

    # Base-case reference line
    plt.axvline(
        1.0,
        color="gray",
        linestyle=":"
    )

    # Cost-saving boundary
    plt.axhline(
        0,
        color="gray",
        linewidth=1
    )

    plt.xlabel("Baseline cancer risk multiplier")
    plt.ylabel("ICER ($/QALY)")
    plt.title("ICER by Baseline Cancer Risk")

    plt.xticks(risks)
    plt.grid(alpha=0.2)
    plt.tight_layout()

    plt.savefig(
        output_dir / "risk_icer.png",
        dpi=300
    )

    plt.close()
    
        # Figure 23: Cost-effectiveness plane
    incremental_costs = [
        row["incremental_cost"] for row in results
    ]

    incremental_qalys = [
        row["incremental_qaly"] for row in results
    ]

    plt.figure(figsize=(9, 6))

    x_max = max(incremental_qalys) * 1.2

    x = [0, x_max]

    for wtp in [50_000, 100_000]:

        plt.plot(
            x,
            [wtp * q for q in x],
            linestyle="--",
            label=f"WTP ${wtp:,.0f}/QALY"
        )

    plt.axhline(0, color="gray", linewidth=1)
    plt.axvline(0, color="gray", linewidth=1)

    plt.plot(
        incremental_qalys,
        incremental_costs,
        color=uc_color,
        linewidth=1.5,
        alpha=0.7
    )

    for row in results:

        qaly = row["incremental_qaly"]
        cost = row["incremental_cost"]
        risk = row["risk_multiplier"]

        is_dominant = cost < 0 and qaly > 0

        plt.scatter(
            qaly,
            cost,
            color=mced_color if is_dominant else uc_color,
            s=65,
            zorder=5
        )

        plt.annotate(
            f"{risk:g}x",
            (qaly, cost),
            xytext=(7, 7),
            textcoords="offset points"
        )

    plt.xlabel("Incremental QALY per person")
    plt.ylabel("Incremental cost per person ($)")
    plt.title("Cost-effectiveness Plane by Risk Scenario")

    plt.xlim(0, x_max)
    plt.ylim(
        min(incremental_costs) * 1.3,
        max(incremental_costs) * 1.3
    )

    plt.legend()
    plt.grid(alpha=0.2)
    plt.tight_layout()

    plt.savefig(
        output_dir / "risk_ce_plane.png",
        dpi=300
    )

    plt.close()