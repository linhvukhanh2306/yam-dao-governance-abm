
from pathlib import Path
import pandas as pd
import networkx as nx

PATH = Path(
    "data/real/onchain/yam/history/delegate_changed.csv"
)

TARGET_BLOCK = 17102243
ZERO = "0x0000000000000000000000000000000000000000"


def main():
    df = pd.read_csv(PATH)

    if df.empty:
        print("No delegation events available.")
        return

    # Chỉ giữ sự kiện không muộn hơn block nghiên cứu.
    df = df[df["block_number"] <= TARGET_BLOCK].copy()

    if df.empty:
        print("No events before target block.")
        return

    # Chuẩn hóa địa chỉ ví.
    for column in [
        "delegator", "from_delegate", "to_delegate"
    ]:
        df[column] = df[column].str.lower()

    # Bảo đảm sự kiện được xử lý đúng thứ tự.
    df = df.sort_values(
        ["block_number", "log_index"]
    )

    if df.duplicated(
        ["block_number", "log_index"]
    ).any():
        raise ValueError("Duplicate log positions")

    # Mỗi delegator chỉ giữ chỉ định mới nhất đã quan sát.
    latest = df.drop_duplicates(
        "delegator", keep="last"
    )

    graph = nx.DiGraph()

    self_count = 0
    clear_count = 0

    for _, row in latest.iterrows():
        source = row["delegator"]
        target = row["to_delegate"]

        if target == ZERO:
            clear_count += 1

        elif source == target:
            self_count += 1

        else:
            graph.add_edge(source, target)

    print("\n=== OBSERVED DELEGATION STATE ===")
    print("Events processed:", len(df))
    print("Unique delegators:", len(latest))
    print("Self-delegation:", self_count)
    print("Cleared delegation:", clear_count)
    print("External edges:", graph.number_of_edges())

    print("\n=== EXTERNAL EDGES ===")
    for source, target in graph.edges():
        print(source, "->", target)

    print("\n=== IMPORTANT LIMITATION ===")
    print("PARTIAL HISTORY ONLY")
    print("Not a validated full snapshot network.")
    print("No voting power weights available yet.")


if __name__ == "__main__":
    main()
