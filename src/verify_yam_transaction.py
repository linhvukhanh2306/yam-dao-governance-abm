
from web3 import Web3

RPC = "https://rpc.mevblocker.io"

TX_HASH = (
    "0x599c3a85c6c1e783a07f079154dec01226deed4"
    "aeeb789d978bba81c1ae5a510"
)

CONTRACT = Web3.to_checksum_address(
    "0x0aacfbec6a24756c20d41914f2caba817c0d8521"
)

EVENT_TOPIC = Web3.keccak(
    text="DelegateChanged(address,address,address)"
)


def decode_address(topic):
    return Web3.to_checksum_address(bytes(topic)[-20:])


def main():
    w3 = Web3(
        Web3.HTTPProvider(
            RPC, request_kwargs={"timeout": 30}
        )
    )

    if w3.eth.chain_id != 1:
        raise RuntimeError("Wrong blockchain")

    receipt = w3.eth.get_transaction_receipt(TX_HASH)

    print("Transaction:", TX_HASH)
    print("Block:", receipt["blockNumber"])
    print("Status:", receipt["status"])

    assert receipt["blockNumber"] == 25903411
    assert receipt["status"] == 1

    matched = []

    for log in receipt["logs"]:
        if (
            log["address"].lower() == CONTRACT.lower()
            and len(log["topics"]) == 4
            and log["topics"][0] == EVENT_TOPIC
        ):
            matched.append(log)

    print("Matching DelegateChanged logs:", len(matched))

    for log in matched:
        delegator = decode_address(log["topics"][1])
        previous = decode_address(log["topics"][2])
        new = decode_address(log["topics"][3])

        print("Log index:", log["logIndex"])
        print("Delegator:", delegator)
        print("Previous delegate:", previous)
        print("New delegate:", new)

        if log["logIndex"] == 444:
            assert delegator.lower() == (
                "0xfBc5345B4B3fB34fe87f88Dc065b978C8a3cD1ec"
            ).lower()
            assert previous == "0x0000000000000000000000000000000000000000"
            assert new.lower() == delegator.lower()
            print("VERIFICATION PASS")


if __name__ == "__main__":
    main()
