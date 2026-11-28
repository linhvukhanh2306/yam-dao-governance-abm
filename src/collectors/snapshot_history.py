
import csv
import json
from datetime import datetime, timezone
from pathlib import Path

from src.collectors.snapshot import (
    get_proposals,
    get_votes,
)
from src.metrics import calculate_gini, calculate_hhi


SPACE = "yam.eth"
OUTPUT = Path("data/real/snapshot/yam.eth/history")
OUTPUT.mkdir(parents=True, exist_ok=True)


def main():
    proposals = get_proposals(SPACE, limit=20)

    rows = []
    all_votes = []
    failed = []

    for index, proposal in enumerate(proposals, 1):
        proposal_id = proposal["id"]
        title = proposal["title"]

        print(f"[{index}/{len(proposals)}] {title}")

        try:
            votes = get_votes(proposal_id)

            # Kiểm tra chất lượng ở cấp đề xuất.
            vote_ids = [v["id"] for v in votes]

            if len(vote_ids) != len(set(vote_ids)):
                raise ValueError("Duplicate vote IDs")

            voters = [v["voter"] for v in votes]

            # Không tự cộng các phiếu trùng ví:
            # trường hợp này cần kiểm tra quy tắc vote
            # và bản ghi cuối cùng có hiệu lực.
            if len(voters) != len(set(voters)):
                raise ValueError(
                    "Repeated voter addresses: manual review required"
                )

            power = [float(v["vp"]) for v in votes]

            if any(
                not (0 <= p < float("inf"))
                for p in power
            ):
                raise ValueError("Invalid voting power")

            total = sum(power)
            ranked = sorted(power, reverse=True)

            gini = calculate_gini(power) if power else None
            hhi = calculate_hhi(power) if power else None

            row = {
                "proposal_id": proposal_id,
                "title": title,
                "state": proposal["state"],
                "created": proposal["created"],
                "voters": len(voters),
                "total_vp": total,
                "gini": gini,
                "hhi": hhi,
                "top1_share": (
                    ranked[0] / total if total > 0 else None
                ),
                "top5_share": (
                    sum(ranked[:5]) / total
                    if total > 0 else None
                ),
            }

            rows.append(row)

            for vote in votes:
                all_votes.append({
                    "proposal_id": proposal_id,
                    **vote,
                })

            print(
                f"  Votes={len(votes)}, "
                f"Gini={gini}, HHI={hhi}"
            )

        except Exception as exc:
            failed.append({
                "proposal_id": proposal_id,
                "error": str(exc),
            })
            print("  FAILED:", exc)

    if rows:
        with (OUTPUT / "proposal_metrics.csv").open(
            "w", newline="", encoding="utf-8-sig"
        ) as f:
            writer = csv.DictWriter(
                f, fieldnames=list(rows[0].keys())
            )
            writer.writeheader()
            writer.writerows(rows)

    if all_votes:
        with (OUTPUT / "all_votes.csv").open(
            "w", newline="", encoding="utf-8-sig"
        ) as f:
            fields = [
                "proposal_id", "id", "voter",
                "vp", "created", "choice",
            ]
            writer = csv.DictWriter(
                f, fieldnames=fields
            )
            writer.writeheader()
            writer.writerows(all_votes)

    metadata = {
        "space": SPACE,
        "source": "https://hub.snapshot.org/graphql",
        "collected_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "proposals_requested": len(proposals),
        "proposals_analyzed": len(rows),
        "failed": failed,
        "data_class": "observed",
    }

    (OUTPUT / "metadata.json").write_text(
        json.dumps(
            metadata, ensure_ascii=False, indent=2
        ),
        encoding="utf-8",
    )

    print("\n=== KET QUA ===")
    print("Proposals analyzed:", len(rows))
    print("Failed:", len(failed))
    print("Total vote records:", len(all_votes))
    print("Saved to:", OUTPUT)


if __name__ == "__main__":
    main()
