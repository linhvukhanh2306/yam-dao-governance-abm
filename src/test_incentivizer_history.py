
from web3 import Web3

RPC = "https://rpc.mevblocker.io"

INCENTIVIZER = "0xD67c05523D8ec1c60760Fd017Ef006b9F6e496D0"

ACCOUNT = "0xbdac5657eDd13F47C3DD924eAa36Cf1Ec49672cc"

SNAPSHOT_BLOCK = 17102243

w3 = Web3(
    Web3.HTTPProvider(
        RPC,
        request_kwargs={"timeout": 30}
    )
)

abi = [
    {
        "inputs": [],
        "name": "totalSupply",
        "outputs": [{"type": "uint256", "name": ""}],
        "stateMutability": "view",
        "type": "function",
    },
    {
        "inputs": [
            {"type": "address", "name": "account"}
        ],
        "name": "getCurrentVotes",
        "outputs": [{"type": "uint256", "name": ""}],
        "stateMutability": "view",
        "type": "function",
    }
]

contract = w3.eth.contract(
    address=Web3.to_checksum_address(INCENTIVIZER),
    abi=abi
)

print("=== INCENTIVIZER HISTORICAL VOTING POWER ===")

if not w3.is_connected():
    raise RuntimeError("Cannot connect to Ethereum RPC")

print("Chain ID:", w3.eth.chain_id)
print("Block:", SNAPSHOT_BLOCK)
print("Account:", ACCOUNT)

try:
    supply = contract.functions.totalSupply().call(
        block_identifier=SNAPSHOT_BLOCK
    )

    votes = contract.functions.getCurrentVotes(
        Web3.to_checksum_address(ACCOUNT)
    ).call(
        block_identifier=SNAPSHOT_BLOCK
    )

    print("Total LP staked (raw):", supply)
    print("Incentivizer Voting Power (raw):", votes)
    print("HISTORICAL VP READ PASS")

except Exception as e:
    print("HISTORICAL VP READ FAILED")
    print("Error type:", type(e).__name__)
    print("Error:", str(e))

print("\n=== VOTING ACTIVATION CHECK ===")

activation_abi = [
    {
        "inputs": [],
        "name": "minBlockSet",
        "outputs": [{"name": "", "type": "bool"}],
        "stateMutability": "view",
        "type": "function",
    },
    {
        "inputs": [],
        "name": "minBlockBeforeVoting",
        "outputs": [{"name": "", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function",
    },
]

activation_contract = w3.eth.contract(
    address=Web3.to_checksum_address(INCENTIVIZER),
    abi=activation_abi,
)

for name in ["minBlockSet", "minBlockBeforeVoting"]:
    try:
        value = getattr(
            activation_contract.functions, name
        )().call(block_identifier=SNAPSHOT_BLOCK)

        print(f"{name}: {value}")

    except Exception as e:
        print(f"{name}: READ FAILED")
        print("Error:", str(e))

print("\n=== LP POOL VOTING POWER CHECK ===")

YAM = "0x0aacfbec6a24756c20d41914f2caba817c0d8521"
SLP = "0x0F82E57804D0B1F6FAb2370A43dcFAd3c7cB239c"

yam_abi = [
    {
        "inputs": [
            {"name": "account", "type": "address"}
        ],
        "name": "getCurrentVotes",
        "outputs": [
            {"name": "", "type": "uint256"}
        ],
        "stateMutability": "view",
        "type": "function",
    }
]

yam_contract = w3.eth.contract(
    address=Web3.to_checksum_address(YAM),
    abi=yam_abi,
)

try:
    pool_votes = yam_contract.functions.getCurrentVotes(
        Web3.to_checksum_address(SLP)
    ).call(block_identifier=SNAPSHOT_BLOCK)

    print("LP Pool address:", SLP)
    print("LP Pool Voting Power (raw):", pool_votes)
    print("POOL VP READ PASS")

except Exception as e:
    print("POOL VP READ FAILED")
    print("Error type:", type(e).__name__)
    print("Error:", str(e))

print("\n=== LP STAKING CHECKPOINT CHECK ===")

checkpoint_abi = [
    {
        "inputs": [
            {"name": "account", "type": "address"}
        ],
        "name": "numCheckpoints",
        "outputs": [
            {"name": "", "type": "uint32"}
        ],
        "stateMutability": "view",
        "type": "function",
    }
]

checkpoint_contract = w3.eth.contract(
    address=Web3.to_checksum_address(INCENTIVIZER),
    abi=checkpoint_abi
)

try:
    count = checkpoint_contract.functions.numCheckpoints(
        Web3.to_checksum_address(ACCOUNT)
    ).call(block_identifier=SNAPSHOT_BLOCK)

    print("Account:", ACCOUNT)
    print("Number of staking checkpoints:", count)
    print("CHECKPOINT READ PASS")

except Exception as e:
    print("CHECKPOINT READ FAILED")
    print("Error type:", type(e).__name__)
    print("Error:", str(e))

print("\n=== LAST STAKING CHECKPOINT ===")

# ABI tạm thời để thử đọc checkpoint.
# Cần kiểm tra đúng cấu trúc struct trong mã Solidity.
checkpoint_detail_abi = [
    {
        "inputs": [
            {"name": "account", "type": "address"},
            {"name": "index", "type": "uint32"}
        ],
        "name": "checkpoints",
        "outputs": [
            {"name": "fromBlock", "type": "uint32"},
            {"name": "lpStake", "type": "uint256"}
        ],
        "stateMutability": "view",
        "type": "function"
    }
]

detail_contract = w3.eth.contract(
    address=Web3.to_checksum_address(INCENTIVIZER),
    abi=checkpoint_detail_abi
)

try:
    if count == 0:
        print("No staking checkpoints.")
    else:
        last_index = count - 1

        result = detail_contract.functions.checkpoints(
            Web3.to_checksum_address(ACCOUNT),
            last_index
        ).call(block_identifier=SNAPSHOT_BLOCK)

        print("Last checkpoint index:", last_index)
        print("Checkpoint data:", result)
        print("LAST CHECKPOINT READ PASS")

except Exception as e:
    print("LAST CHECKPOINT READ FAILED")
    print("Error type:", type(e).__name__)
    print("Error:", str(e))

print("\n=== TOTAL VOTING POWER VERIFICATION ===")

AGGREGATOR = "0xc32f9b0292965c5dd4a0ea1abfcc1f5a36d66986"

vp_abi = [
    {
        "inputs": [{"name": "account", "type": "address"}],
        "name": "getCurrentVotes",
        "outputs": [{"name": "", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function",
    }
]

aggregator = w3.eth.contract(
    address=Web3.to_checksum_address(AGGREGATOR),
    abi=vp_abi
)

account = Web3.to_checksum_address(ACCOUNT)

try:
    yam_votes = yam_contract.functions.getCurrentVotes(
        account
    ).call(block_identifier=SNAPSHOT_BLOCK)

    incentive_votes = contract.functions.getCurrentVotes(
        account
    ).call(block_identifier=SNAPSHOT_BLOCK)

    total_votes = aggregator.functions.getCurrentVotes(
        account
    ).call(block_identifier=SNAPSHOT_BLOCK)

    expected = yam_votes + incentive_votes

    print("YAM Voting Power (raw):", yam_votes)
    print("Incentivizer Voting Power (raw):", incentive_votes)
    print("Expected total (raw):", expected)
    print("Aggregator total (raw):", total_votes)

    if expected == total_votes:
        print("VOTING POWER VERIFICATION PASS")
    else:
        print("VOTING POWER MISMATCH")
        print("Check incentivizer list at historical block.")

except Exception as e:
    print("VOTING POWER VERIFICATION FAILED")
    print("Error type:", type(e).__name__)
    print("Error:", str(e))
