
import pandas as pd
import matplotlib.pyplot as plt
import os

LOG_FILE = "intrusion_logs.csv"


def show_visualization():
    print("\n===== VisionGuard AI - Event Visualization =====")

    if not os.path.exists(LOG_FILE):
        print("No intrusion logs found!")
        return

    data = pd.read_csv(LOG_FILE)

    if data.empty:
        print("No intrusion events recorded yet!")
        return

    # Convert Date column into date format
    data["Date"] = pd.to_datetime(data["Date"])

    # Count intrusion events for each day
    daily_events = data.groupby(
        data["Date"].dt.strftime("%Y-%m-%d")
    ).size()

    # Create bar chart
    plt.figure(figsize=(10, 5))

    bars = plt.bar(
        daily_events.index,
        daily_events.values
    )

    # Display event counts above bars
    for bar in bars:
        height = bar.get_height()
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            height,
            str(int(height)),
            ha="center",
            va="bottom"
        )

    plt.title("VisionGuard AI - Daily Intrusion Events")
    plt.xlabel("Date")
    plt.ylabel("Number of Intrusion Events")
    plt.xticks(rotation=45)
    plt.grid(axis="y", linestyle="--", alpha=0.5)

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    show_visualization()
