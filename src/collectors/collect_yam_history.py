
import argparse
import csv
import json
import time
from pathlib import Path

import requests
from web3 import Web3

CONTRACT = "0x0aacfbec6a24756c20d41914f2caba817c0d8521"
URL = f"https://eth.blockscout.com/api/v2/addresses/{CONTRACT}/logs"
TOPIC = Web3.to_hex(
    Web3.keccak(text="DelegateChanged(address,address,address)")
).lower()

TARGET_BLOCK = 17102243
OUT = Path("data/real/onchain/yam/history")
FIELDS = [
    "block_number", "log_index", "transaction_hash",
    "delegator", "from_delegate", "to_delegate",
    "delegation_type"
]


def decode_address(value):
    if isinstance(value, dict):
        value = value.get("hex") or value.get("value")
    if not isinstance(value, str):
        raise ValueError("Invalid address topic")
    return Web3.to_checksum_address("0x" + value[-40:])


def get_page(session, cursor):
    for attempt in range(4):
        try:
            response = session.get(
                URL, params=cursor, timeout=30
            )
            response.raise_for_status()
            data = response.json()

            if not isinstance(data.get("items"), list):
                raise ValueError("Invalid API items")

            return data

        except requests.RequestException:
            if attempt == 3:
                raise
            time.sleep(2 * (attempt + 1))


def load_json(path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path, data):
    temp = path.with_suffix(".tmp")
    temp.write_text(
        json.dumps(data, indent=2), encoding="utf-8"
    )
    temp.replace(path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pages", type=int, default=10)
    args = parser.parse_args()

    if args.pages <= 0:
        parser.error("--pages must be positive")

    OUT.mkdir(parents=True, exist_ok=True)
    csv_path = OUT / "delegate_changed.csv"
    state_path = OUT / "checkpoint.json"

    state = load_json(state_path, {
        "cursor": {},
        "pages_completed": 0,
        "earliest_block": None,
        "reached_target": False,
        "finished": False
    })

    if state["finished"]:
        print("History collection already finished.")
        print("Reached target:", state["reached_target"])
        return

    # Đọc các bản ghi đã lưu để tránh trùng.
    saved = {}
    if csv_path.exists():
        with csv_path.open(
            newline="", encoding="utf-8-sig"
        ) as f:
            for row in csv.DictReader(f):
                key = (
                    int(row["block_number"]),
                    int(row["log_index"])
                )
                saved[key] = row

    session = requests.Session()
    cursor = state["cursor"] or {}

    for _ in range(args.pages):
        data = get_page(session, cursor)
        items = data["items"]
        next_cursor = data.get("next_page_params")

        page_blocks = []
        new_events = 0

        for log in items:
            block = int(log["block_number"])
            page_blocks.append(block)

            # Chỉ lưu sự kiện đến đúng block nghiên cứu.
            if block > TARGET_BLOCK:
                continue

            topics = log.get("topics") or []
            if len(topics) != 4:
                continue

            topic0 = str(topics[0]).lower()
            if topic0 != TOPIC:
                continue

            delegator = decode_address(topics[1])
            old = decode_address(topics[2])
            new = decode_address(topics[3])

            zero = "0x0000000000000000000000000000000000000000"

            if new.lower() == zero.lower():
                event_type = "clear_delegate"
            elif delegator.lower() == new.lower():
                event_type = "self_delegation"
            else:
                event_type = "external_delegation"

            row = {
                "block_number": block,
                "log_index": int(log["index"]),
                "transaction_hash": (
                    log.get("transaction_hash") or ""
                ),
                "delegator": delegator,
                "from_delegate": old,
                "to_delegate": new,
                "delegation_type": event_type,
            }

            key = (block, int(log["index"]))
            if key not in saved:
                saved[key] = row
                new_events += 1

        # Ghi toàn bộ bản ghi đã tích lũy trước khi
        # cập nhật vị trí phân trang.
        with csv_path.open(
            "w", newline="", encoding="utf-8-sig"
        ) as f:
            writer = csv.DictWriter(
                f, fieldnames=FIELDS
            )
            writer.writeheader()
            writer.writerows(
                saved[k] for k in sorted(saved)
            )

        if page_blocks:
            page_min = min(page_blocks)
            previous = state["earliest_block"]
            state["earliest_block"] = (
                page_min if previous is None
                else min(previous, page_min)
            )

            if page_min <= TARGET_BLOCK:
                state["reached_target"] = True

        state["pages_completed"] += 1

        if next_cursor is None:
            state["finished"] = True
        else:
            if next_cursor == cursor:
                raise RuntimeError("Repeated cursor")

            state["cursor"] = next_cursor
            cursor = next_cursor

        save_json(state_path, state)

        print(
            f"Page {state['pages_completed']} | "
            f"new events={new_events} | "
            f"earliest={state['earliest_block']}"
        )

        if state["finished"]:
            break

        time.sleep(0.5)

    types = {}
    for row in saved.values():
        kind = row["delegation_type"]
        types[kind] = types.get(kind, 0) + 1

    print("\n=== SUMMARY ===")
    print("Pages completed:", state["pages_completed"])
    print("Earliest block:", state["earliest_block"])
    print("Events saved:", len(saved))
    print("Types:", types)
    print("Reached target:", state["reached_target"])
    print("CSV:", csv_path)
    print("Checkpoint:", state_path)

    if not state["reached_target"]:
        print("Run again to continue older pages.")
    else:
        print(
            "Target block reached in page history. "
            "Complete delegation state NOT yet proven."
        )


if __name__ == "__main__":
    main()
