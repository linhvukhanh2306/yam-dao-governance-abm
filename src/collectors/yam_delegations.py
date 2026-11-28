
import argparse
import csv
import json
import time
from datetime import datetime, timezone
from pathlib import Path

from web3 import Web3


RPC_URL = "https://rpc.mevblocker.io"

YAM_CONTRACT = Web3.to_checksum_address(
    "0x0aacfbec6a24756c20d41914f2caba817c0d8521"
)

EVENT_SIGNATURE = (
    "DelegateChanged(address,address,address)"
)

EVENT_TOPIC = Web3.to_hex(
    Web3.keccak(text=EVENT_SIGNATURE)
)


def topic_to_address(topic):
    """
    Địa chỉ Ethereum nằm trong 20 byte cuối
    của indexed topic.
    """
    raw = bytes(topic)
    return Web3.to_checksum_address(raw[-20:])


def collect_logs(w3, start_block, end_block, chunk_size):
    """
    Quét lần lượt từng khoảng block.
    Nếu một khoảng lỗi, dừng để tránh
    báo cáo dữ liệu thiếu là dữ liệu đầy đủ.
    """
    events = []

    for start in range(
        start_block, end_block + 1, chunk_size
    ):
        end = min(start + chunk_size - 1, end_block)

        print(f"Scanning blocks {start} -> {end}")

        last_error = None

        for attempt in range(3):
            try:
                logs = w3.eth.get_logs({
                    "fromBlock": start,
                    "toBlock": end,
                    "address": YAM_CONTRACT,
                    "topics": [EVENT_TOPIC],
                })

                last_error = None
                break

            except Exception as exc:
                last_error = exc
                print(
                    f"  Attempt {attempt + 1} failed:",
                    str(exc)[:180]
                )
                if attempt < 2:
                    time.sleep(2 * (attempt + 1))

        if last_error is not None:
            raise RuntimeError(
                f"Cannot scan blocks {start}-{end}: "
                f"{last_error}"
            )

        print(f"  Found {len(logs)} events")

        for log in logs:
            if len(log["topics"]) != 4:
                raise ValueError("Unexpected event format")

            events.append({
                "block_number": log["blockNumber"],
                "transaction_hash": Web3.to_hex(
                    log["transactionHash"]
                ),
                "log_index": log["logIndex"],
                "delegator": topic_to_address(
                    log["topics"][1]
                ),
                "from_delegate": topic_to_address(
                    log["topics"][2]
                ),
                "to_delegate": topic_to_address(
                    log["topics"][3]
                ),
            })

    return sorted(
        events,
        key=lambda e: (
            e["block_number"],
            e["log_index"],
        ),
    )


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--from-block", type=int, default=17100000
    )
    parser.add_argument(
        "--to-block", type=int, default=17102243
    )
    parser.add_argument(
        "--chunk-size", type=int, default=500
    )

    args = parser.parse_args()

    if (
        args.from_block < 0
        or args.to_block < args.from_block
        or args.chunk_size <= 0
    ):
        parser.error("Invalid block range or chunk size")

    w3 = Web3(
        Web3.HTTPProvider(
            RPC_URL, request_kwargs={"timeout": 30}
        )
    )

    if not w3.is_connected():
        raise ConnectionError("Ethereum RPC unavailable")

    if w3.eth.chain_id != 1:
        raise RuntimeError("Not Ethereum Mainnet")

    print("CONNECTED:", w3.is_connected())
    print("CHAIN ID:", w3.eth.chain_id)
    print("CONTRACT:", YAM_CONTRACT)
    print("EVENT:", EVENT_SIGNATURE)

    events = collect_logs(
        w3,
        args.from_block,
        args.to_block,
        args.chunk_size,
    )

    output = Path("data/real/onchain/yam")
    output.mkdir(parents=True, exist_ok=True)

    filename = (
        f"delegations_"
        f"{args.from_block}_{args.to_block}.csv"
    )

    csv_path = output / filename

    fields = [
        "block_number",
        "transaction_hash",
        "log_index",
        "delegator",
        "from_delegate",
        "to_delegate",
    ]

    with csv_path.open(
        "w", newline="", encoding="utf-8-sig"
    ) as f:
        writer = csv.DictWriter(
            f, fieldnames=fields
        )
        writer.writeheader()
        writer.writerows(events)

    metadata = {
        "source": "Ethereum Mainnet",
        "rpc": RPC_URL,
        "contract": YAM_CONTRACT,
        "event_signature": EVENT_SIGNATURE,
        "topic0": EVENT_TOPIC,
        "from_block": args.from_block,
        "to_block": args.to_block,
        "events_collected": len(events),
        "scan_complete": True,
        "collected_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "data_class": "observed_onchain",
        "note": (
            "Only events in the specified block range. "
            "Not a complete delegation state."
        ),
    }

    metadata_path = csv_path.with_suffix(".json")

    metadata_path.write_text(
        json.dumps(
            metadata,
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    print("\n=== RESULTS ===")
    print("DelegateChanged events:", len(events))
    print("Unique delegators:", len({
        e["delegator"] for e in events
    }))
    print("CSV:", csv_path)
    print("Metadata:", metadata_path)
    print("SCAN COMPLETE")

    if not events:
        print(
            "No matching events in this range. "
            "This does NOT mean no delegation exists."
        )
    else:
        print("\nFirst 5 events:")
        for event in events[:5]:
            print(
                event["block_number"],
                event["delegator"],
                "->",
                event["to_delegate"],
            )


if __name__ == "__main__":
    main()
