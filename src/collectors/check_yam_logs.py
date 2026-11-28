
import requests
from web3 import Web3

CONTRACT = "0x0aacfbec6a24756c20d41914f2caba817c0d8521"

URL = (
    "https://eth.blockscout.com/api/v2/"
    f"addresses/{CONTRACT}/logs"
)

SIGNATURE = "DelegateChanged(address,address,address)"
TARGET_TOPIC = Web3.to_hex(
    Web3.keccak(text=SIGNATURE)
).lower()


def main():
    print("Checking Blockscout V2 API...")
    print("Contract:", CONTRACT)
    print("Target event:", SIGNATURE)

    response = requests.get(URL, timeout=30)
    response.raise_for_status()

    data = response.json()

    items = data.get("items", [])
    next_page = data.get("next_page_params")

    print("\n=== API RESULT ===")
    print("Logs on this page:", len(items))
    print("Has next page:", next_page is not None)

    if items:
        blocks = [
            int(log["block_number"])
            for log in items
        ]
        print("Highest block on page:", max(blocks))
        print("Lowest block on page:", min(blocks))

    print("\n=== FIRST 10 LOGS ===")

    for log in items[:10]:
        first_topic = (log.get("topics") or [""])[0]

        # API version may return topic as a string
        # or another structured representation.
        if isinstance(first_topic, dict):
            first_topic = first_topic.get("hex", "")

        is_target = (
            str(first_topic).lower() == TARGET_TOPIC
        )

        print(
            "Block:", log.get("block_number"),
            "| DelegateChanged:", is_target
        )

    print("\n=== RESULT ===")
    print("API CHECK COMPLETE")
    print(
        "One page is not the entire event history."
    )


if __name__ == "__main__":
    main()
