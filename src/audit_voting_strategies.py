
import json
import time
from pathlib import Path

import pandas as pd

from src.collectors.snapshot import graphql


DATA_DIR = Path("data/real/snapshot/yam.eth/history")


QUERY = """
query ProposalAudit($id: String!) {
  proposal(id: $id) {
    id
    title
    snapshot
    network
    strategies {
      name
      network
      params
    }
  }
}
"""


def main():
    df = pd.read_csv(DATA_DIR / "proposal_metrics.csv")
    results = []
    errors = []

    for i, row in df.iterrows():
        proposal_id = row["proposal_id"]

        print(f"[{i + 1}/{len(df)}] Checking {proposal_id}")

        try:
            data = graphql(QUERY, {"id": proposal_id})
            proposal = data["proposal"]

            if proposal is None:
                raise ValueError("Proposal not found")

            results.append(proposal)

            strategy_names = [
                s["name"]
                for s in proposal["strategies"]
            ]

            print("  Strategies:", strategy_names)
            print("  Snapshot block:", proposal["snapshot"])

        except Exception as exc:
            print("  ERROR:", exc)
            errors.append({
                "proposal_id": proposal_id,
                "error": str(exc)
            })

        time.sleep(1.1)

    output = {
        "source": "https://hub.snapshot.org/graphql",
        "proposals": results,
        "errors": errors
    }

    path = DATA_DIR / "strategy_audit.json"

    path.write_text(
        json.dumps(
            output,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    print("\n=== AUDIT SUMMARY ===")
    print("Successful:", len(results))
    print("Failed:", len(errors))
    print("Saved:", path)


if __name__ == "__main__":
    main()
