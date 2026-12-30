
import pandas as pd
import os

LOG_FILE = "intrusion_logs.csv"


def show_analytics():
    print("\n===== VisionGuard AI - Event Analytics =====")

    if not os.path.exists(LOG_FILE):
        print("No intrusion logs found!")
        return

    data = pd.read_csv(LOG_FILE)

    if data.empty:
        print("No intrusion events recorded yet!")
        return

    total_events = len(data)
    unique_ids = data["Tracking_ID"].nunique()

    daily_events = data.groupby("Date").size()

    # Find the busiest intrusion day
    max_events = daily_events.max()
    busiest_days = daily_events[daily_events == max_events].index.tolist()

    print("\n--- Summary ---")
    print("Total Intrusion Events:", total_events)
    print("Unique Tracking IDs:", unique_ids)

    print("\n--- Daily Intrusion Statistics ---")
    print(daily_events.to_string())

    print("\n--- Busiest Intrusion Day ---")
    for day in busiest_days:
        print(f"{day}: {max_events} intrusion event(s)")

    print("\n--- Event History ---")
    print(data.to_string(index=False))


if __name__ == "__main__":
    show_analytics()
