
import csv
import time
from decimal import Decimal
from pathlib import Path

from web3 import Web3

RPC = "https://rpc.mevblocker.io"

AGGREGATOR = (
    "0xc32f9b0292965c5dd4a0ea1abfcc1f5a36d66986"
)

SNAPSHOT_BLOCK = 17102243
DECIMALS = 24
TOLERANCE = Decimal("0.000001")

INPUT_FILE = Path(
    "data/real/snapshot/yam.eth/votes.csv"
)

OUTPUT_FILE = Path(
    "data/real/snapshot/yam.eth/"
    "voting_power_verification.csv"
)

ABI = [{
    "inputs": [{"name": "account", "type": "address"}],
    "name": "getCurrentVotes",
    "outputs": [{"name": "", "type": "uint256"}],
    "stateMutability": "view",
    "type": "function"
}]


def main():
    w3 = Web3(
        Web3.HTTPProvider(
            RPC,
            request_kwargs={"timeout": 30}
        )
    )

    if not w3.is_connected():
        raise RuntimeError("Cannot connect to Ethereum RPC")

    if w3.eth.chain_id != 1:
        raise RuntimeError("Not Ethereum Mainnet")

    contract = w3.eth.contract(
        address=Web3.to_checksum_address(AGGREGATOR),
        abi=ABI
    )

    with INPUT_FILE.open(
        "r", encoding="utf-8-sig", newline=""
    ) as f:
        votes = list(csv.DictReader(f))

    # Loại trùng địa chỉ, không phân biệt chữ hoa/chữ thường.
    unique = {}
    for vote in votes:
        address = vote["voter"].lower()
        if address in unique:
            raise ValueError(
                f"Duplicate voter in single-proposal file: {address}"
            )
        unique[address] = vote

    print("=== SNAPSHOT VP VERIFICATION ===")
    print("Block:", SNAPSHOT_BLOCK)
    print("Unique voters:", len(unique))

    results = []
    divisor = Decimal(10) ** DECIMALS

    for i, vote in enumerate(unique.values(), start=1):
        voter = vote["voter"]
        snapshot_vp = Decimal(vote["vp"])

        try:
            # Thử lại nếu RPC bị lỗi tạm thời.
            raw = None
            for attempt in range(3):
                try:
                    raw = contract.functions.getCurrentVotes(
                        Web3.to_checksum_address(voter)
                    ).call(
                        block_identifier=SNAPSHOT_BLOCK
                    )
                    break
                except Exception:
                    if attempt == 2:
                        raise
                    time.sleep(2)

            ethereum_vp = Decimal(raw) / divisor
            difference = abs(ethereum_vp - snapshot_vp)

            status = (
                "PASS"
                if difference <= TOLERANCE
                else "MISMATCH"
            )

            row = {
                "voter": voter,
                "snapshot_vp": str(snapshot_vp),
                "ethereum_vp": str(ethereum_vp),
                "ethereum_raw": str(raw),
                "difference": str(difference),
                "status": status,
                "error": ""
            }

        except Exception as e:
            status = "ERROR"

            row = {
                "voter": voter,
                "snapshot_vp": str(snapshot_vp),
                "ethereum_vp": "",
                "ethereum_raw": "",
                "difference": "",
                "status": status,
                "error": str(e)
            }

        results.append(row)

        print(
            f"[{i}/{len(unique)}] "
            f"{voter[:10]}... {status}"
        )

        time.sleep(0.2)

    OUTPUT_FILE.parent.mkdir(
        parents=True, exist_ok=True
    )

    with OUTPUT_FILE.open(
        "w", encoding="utf-8-sig", newline=""
    ) as f:
        writer = csv.DictWriter(
            f, fieldnames=list(results[0].keys())
        )
        writer.writeheader()
        writer.writerows(results)

    passed = sum(
        r["status"] == "PASS" for r in results
    )
    mismatched = sum(
        r["status"] == "MISMATCH" for r in results
    )
    errors = sum(
        r["status"] == "ERROR" for r in results
    )

    print("\n=== VERIFICATION SUMMARY ===")
    print("Total voters:", len(results))
    print("PASS:", passed)
    print("MISMATCH:", mismatched)
    print("ERROR:", errors)
    print("Saved:", OUTPUT_FILE)

    if passed == len(results):
        print("ALL VOTERS VERIFIED")
    else:
        print("REVIEW REQUIRED")


if __name__ == "__main__":
    main()
