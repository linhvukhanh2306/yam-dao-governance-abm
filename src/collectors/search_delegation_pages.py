
import time
import requests
from web3 import Web3

CONTRACT = (
    "0x0aacfbec6a24756c20d41914f2caba817c0d8521"
)

URL = (
    "https://eth.blockscout.com/api/v2/"
    f"addresses/{CONTRACT}/logs"
)

EVENT = "DelegateChanged(address,address,address)"

TARGET_TOPIC = Web3.to_hex(
    Web3.keccak(text=EVENT)
).lower()

MAX_PAGES = 10
TARGET_BLOCK = 17102243


def normalize_topic(value):
    if isinstance(value, str):
        return value.lower()

    if isinstance(value, dict):
        return str(
            value.get("hex") or value.get("value") or ""
        ).lower()

    return ""


def main():
    session = requests.Session()
    params = {}

    total_logs = 0
    found = 0
    earliest_block = None
    completed_pages = 0
    seen_cursors = set()

    print("Searching DelegateChanged events...")
    print("Contract:", CONTRACT)

    for page in range(1, MAX_PAGES + 1):
        
        response = None

        for attempt in range(1, 5):
            try:
                response = session.get(
                    URL,
                    params=params,
                    timeout=30,
                )
                response.raise_for_status()
                break

            except requests.RequestException as exc:
                print(
                    f"Page {page}, attempt {attempt}/4: "
                    f"{exc}"
                )

                if attempt == 4:
                    raise RuntimeError(
                        f"Failed to retrieve page {page}"
                    ) from exc

                time.sleep(2 * attempt)


        data = response.json()
        items = data.get("items")
        next_page = data.get("next_page_params")

        if not isinstance(items, list):
            raise ValueError("Invalid API response")

        completed_pages += 1
        total_logs += len(items)

        for log in items:
            block = int(log["block_number"])

            if (
                earliest_block is None
                or block < earliest_block
            ):
                earliest_block = block

            topics = log.get("topics") or []

            if not topics:
                continue

            topic0 = normalize_topic(topics[0])

            if topic0 == TARGET_TOPIC:
                found += 1

                print("\nDELEGATE CHANGED FOUND")
                print("Block:", block)
                print("TX:", log.get("transaction_hash"))

                print("RAW LOG FIELDS:", list(log.keys()))

                print(
                    "RAW LOG:",
                    {key: value for key, value in log.items()
                    if key in (
                        "transaction_hash",
                        "tx_hash",
                        "index",
                        "block_number",
                        "topics"
                    )}
                )

                if len(topics) == 4:
                    names = [
                        "Delegator",
                        "From",
                        "To",
                    ]

                    for name, topic in zip(
                        names, topics[1:]
                    ):
                        raw = normalize_topic(topic)
                        address = Web3.to_checksum_address(
                            "0x" + raw[-40:]
                        )
                        print(name + ":", address)
                else:
                    print(
                        "Event matched, but topic "
                        "layout needs review."
                    )

        print(
            f"Page {page}: {len(items)} logs | "
            f"Earliest block: {earliest_block} | "
            f"Matches: {found}"
        )

        if earliest_block is not None:
            if earliest_block <= TARGET_BLOCK:
                print(
                    "\nReached YIP-210 block range."
                )
                break

        if next_page is None:
            print("\nNo more pages.")
            break

        if not isinstance(next_page, dict):
            raise ValueError("Invalid pagination cursor")

        cursor_key = tuple(
            sorted(next_page.items())
        )

        if cursor_key in seen_cursors:
            raise RuntimeError(
                "Repeated pagination cursor"
            )

        seen_cursors.add(cursor_key)
        params = next_page

        time.sleep(0.5)

    print("\n=== SUMMARY ===")
    print("Pages scanned:", completed_pages)
    print("Total logs:", total_logs)
    print("DelegateChanged found:", found)
    print("Earliest block:", earliest_block)

    if found == 0:
        print(
            "No matching event in scanned pages."
        )

    if earliest_block is not None:
        if earliest_block > TARGET_BLOCK:
            print(
                "YIP-210 historical block "
                "has NOT been reached."
            )

    print("EXPLORATORY SCAN COMPLETE")


if __name__ == "__main__":
    main()
