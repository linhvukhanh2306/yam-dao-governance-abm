// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract LiquidGovernance {
    address public immutable owner;
    uint256 public constant MAX_VOTERS = 20;

    bool public governanceStarted;

    mapping(address => bool) public registered;
    mapping(address => uint256) public votingWeight;
    mapping(address => address) public delegatedTo;

    address[] private voters;

    struct Proposal {
        string description;
        uint256 yesVotes;
        uint256 noVotes;
    }

    Proposal[] private proposals;

    mapping(uint256 => mapping(address => bool))
        public hasVoted;

    event VoterRegistered(
        address indexed voter,
        uint256 weight
    );

    event Delegated(
        address indexed from,
        address indexed to
    );

    event ProposalCreated(
        uint256 indexed proposalId,
        string description
    );

    event Voted(
        uint256 indexed proposalId,
        address indexed voter,
        bool support,
        uint256 effectivePower
    );

    modifier onlyOwner() {
        require(msg.sender == owner, "Not owner");
        _;
    }

    modifier beforeGovernance() {
        require(
            !governanceStarted,
            "Governance already started"
        );
        _;
    }

    constructor() {
        owner = msg.sender;
    }

    function registerVoter(
        address voter,
        uint256 weight
    )
        external
        onlyOwner
        beforeGovernance
    {
        require(voter != address(0), "Invalid address");
        require(!registered[voter], "Already registered");
        require(weight > 0, "Weight must be positive");
        require(voters.length < MAX_VOTERS, "Voter limit");

        registered[voter] = true;
        votingWeight[voter] = weight;
        voters.push(voter);

        emit VoterRegistered(voter, weight);
    }

    function delegate(address to)
        external
        beforeGovernance
    {
        require(registered[msg.sender], "Not registered");
        require(registered[to], "Target not registered");
        require(to != msg.sender, "Self delegation");

        address current = to;

        while (current != address(0)) {
            require(
                current != msg.sender,
                "Delegation cycle"
            );

            current = delegatedTo[current];
        }

        delegatedTo[msg.sender] = to;
        emit Delegated(msg.sender, to);
    }

    function getFinalDelegate(address voter)
        public
        view
        returns (address)
    {
        require(registered[voter], "Not registered");

        address current = voter;

        while (delegatedTo[current] != address(0)) {
            current = delegatedTo[current];
        }

        return current;
    }

    function getEffectivePower(address voter)
        public
        view
        returns (uint256 power)
    {
        require(registered[voter], "Not registered");

        if (delegatedTo[voter] != address(0)) {
            return 0;
        }

        for (uint256 i = 0; i < voters.length; i++) {
            if (getFinalDelegate(voters[i]) == voter) {
                power += votingWeight[voters[i]];
            }
        }
    }

    function createProposal(
        string calldata description
    )
        external
        onlyOwner
        returns (uint256 proposalId)
    {
        require(
            bytes(description).length > 0,
            "Empty description"
        );

        governanceStarted = true;

        proposalId = proposals.length;
        proposals.push();

        proposals[proposalId].description = description;

        emit ProposalCreated(proposalId, description);
    }

    function vote(
        uint256 proposalId,
        bool support
    )
        external
    {
        require(registered[msg.sender], "Not registered");
        require(proposalId < proposals.length, "Invalid proposal");
        require(
            delegatedTo[msg.sender] == address(0),
            "Voting delegated"
        );
        require(
            !hasVoted[proposalId][msg.sender],
            "Already voted"
        );

        uint256 power = getEffectivePower(msg.sender);

        hasVoted[proposalId][msg.sender] = true;

        if (support) {
            proposals[proposalId].yesVotes += power;
        } else {
            proposals[proposalId].noVotes += power;
        }

        emit Voted(
            proposalId,
            msg.sender,
            support,
            power
        );
    }

    function getProposal(uint256 proposalId)
        external
        view
        returns (
            string memory description,
            uint256 yesVotes,
            uint256 noVotes
        )
    {
        require(proposalId < proposals.length, "Invalid proposal");

        Proposal storage p = proposals[proposalId];

        return (
            p.description,
            p.yesVotes,
            p.noVotes
        );
    }

    function getVoterCount()
        external
        view
        returns (uint256)
    {
        return voters.length;
    }

    function getProposalCount()
        external
        view
        returns (uint256)
    {
        return proposals.length;
    }
}
