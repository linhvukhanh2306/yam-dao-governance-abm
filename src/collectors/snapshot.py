
import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path

import requests

API_URL = "https://hub.snapshot.org/graphql"


def graphql(query, variables):
    response = requests.post(
        API_URL,
        json={"query": query, "variables": variables},
        timeout=30,
    )
    response.raise_for_status()

    payload = response.json()

    if payload.get("errors"):
        raise RuntimeError(
            json.dumps(payload["errors"], ensure_ascii=False)
        )

    return payload["data"]


def get_proposals(space, limit=5):
    query = """
    query Proposals($space: String!, $limit: Int!) {
      proposals(
        first: $limit
        skip: 0
        where: {space: $space}
        orderBy: "created"
        orderDirection: desc
      ) {
        id
        title
        created
        start
        end
        snapshot
        state
        votes
      }
    }
    """
    data = graphql(
        query, {"space": space, "limit": limit}
    )
    return data["proposals"]


def get_votes(proposal_id):
    query = """
    query Votes($proposal: String!, $skip: Int!) {
      votes(
        first: 1000
        skip: $skip
        where: {proposal: $proposal}
        orderBy: "created"
        orderDirection: asc
      ) {
        id
        voter
        vp
        created
        choice
      }
    }
    """

    votes = []
    skip = 0

    while True:
        data = graphql(
            query,
            {"proposal": proposal_id, "skip": skip},
        )

        batch = data["votes"]
        votes.extend(batch)

        if len(batch) < 1000:
            break

        skip += len(batch)

    return votes


def write_csv(path, records, fields):
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--space", default="yam.eth"
    )
    args = parser.parse_args()

    output = Path("data/real/snapshot") / args.space
    output.mkdir(parents=True, exist_ok=True)

    proposals = get_proposals(args.space)

    write_csv(
        output / "proposals.csv",
        proposals,
        [
            "id", "title", "created", "start",
            "end", "snapshot", "state", "votes",
        ],
    )

    if not proposals:
        print("Không tìm thấy đề xuất ở space này.")
        return

    proposal = proposals[0]
    votes = get_votes(proposal["id"])

    write_csv(
        output / "votes.csv",
        votes,
        ["id", "voter", "vp", "created", "choice"],
    )

    metadata = {
        "source": API_URL,
        "space": args.space,
        "proposal_id": proposal["id"],
        "collected_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "proposal_snapshot": proposal["snapshot"],
        "votes_downloaded": len(votes),
        "data_class": "observed",
        "note": (
            "Votes của một proposal. Chưa có "
            "mạng ủy quyền hoặc danh sách toàn bộ "
            "người đủ điều kiện biểu quyết."
        ),
    }

    (output / "metadata.json").write_text(
        json.dumps(
            metadata, indent=2, ensure_ascii=False
        ),
        encoding="utf-8",
    )

    print("THU THAP THANH CONG")
    print("DAO:", args.space)
    print("Proposal:", proposal["title"])
    print("Votes downloaded:", len(votes))
    print("Output:", output)


if __name__ == "__main__":
    main()
