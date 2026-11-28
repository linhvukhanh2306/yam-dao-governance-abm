
import requests
from web3 import Web3

API = "https://eth.blockscout.com/api/eth-rpc"

CONTRACT = "0x0aacfbec6a24756c20d41914f2caba817c0d8521"

SIGNATURE = "DelegateChanged(address,address,address)"
TOPIC = Web3.to_hex(Web3.keccak(text=SIGNATURE))


def decode_address(topic):
    return Web3.to_checksum_address(topic[-40:])


def main():
    # Chỉ tìm sự kiện trước hoặc tại block YIP-210
    query = {
        "address": CONTRACT,
        "fromBlock": "0x0",
        "toBlock": hex(17102243),
        "topics": [TOPIC],
    }

    payload = {
        "jsonrpc": "2.0",
        "method": "eth_getLogs",
        "params": [query],
        "id": 1,
    }

    print("Searching historical DelegateChanged events...")

    response = requests.post(
        API,
        json=payload,
        timeout=60,
    )
    response.raise_for_status()

    result = response.json()

    if "error" in result:
        raise RuntimeError(result["error"])

    logs = result.get("result")

    if not isinstance(logs, list):
        raise ValueError(
            f"Unexpected API response: {result}"
        )

    print("Events returned:", len(logs))

    # Blockscout có giới hạn số log mỗi trang.
    # Không coi kết quả này là toàn bộ lịch sử.
    print("This is a discovery query, not a full scan.")

    print("\nFIRST EVENTS:")

    for log in logs[:10]:
        topics = log["topics"]

        if len(topics) != 4:
            print("Unexpected event format, skipped")
            continue

        print("----------------------")
        print("Block:", int(log["blockNumber"], 16))
        print("Transaction:", log["transactionHash"])
        print("Delegator:", decode_address(topics[1]))
        print("From:", decode_address(topics[2]))
        print("To:", decode_address(topics[3]))


if __name__ == "__main__":
    main()
