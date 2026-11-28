
from pathlib import Path
import pandas as pd

DATA_DIR = Path("data/real/snapshot/yam.eth/history")


def main():
    votes = pd.read_csv(DATA_DIR / "all_votes.csv")
    proposals = pd.read_csv(
        DATA_DIR / "proposal_metrics.csv"
    )

    votes["voter"] = votes["voter"].str.lower()
    votes["vp"] = pd.to_numeric(
        votes["vp"], errors="raise"
    )

    # Kiểm tra tính hợp lệ
    if votes["vp"].isna().any():
        raise ValueError("Missing voting power")

    if (votes["vp"] < 0).any():
        raise ValueError("Negative voting power")

    if not votes["vp"].map(
        lambda x: float("-inf") < x < float("inf")
    ).all():
        raise ValueError("Non-finite voting power")

    if votes.duplicated(
        ["proposal_id", "voter"]
    ).any():
        raise ValueError(
            "Repeated voter within proposal"
        )

    print("\n=== 1. TONG QUAN ===")
    print("Tong ban ghi phieu:", len(votes))
    print("So vi duy nhat:", votes["voter"].nunique())
    print(
        "So proposal:",
        votes["proposal_id"].nunique()
    )

    # Tổng quyền biểu quyết của mỗi proposal
    totals = (
        votes.groupby("proposal_id")["vp"]
        .sum()
        .rename("proposal_total_vp")
    )

    votes = votes.join(
        totals, on="proposal_id"
    )

    # Tỷ trọng VP trong chính proposal đó
    votes["share"] = (
        votes["vp"] / votes["proposal_total_vp"]
    )

    # Đề xuất không có tổng VP dương
    votes.loc[
        votes["proposal_total_vp"] <= 0, "share"
    ] = 0.0

    print("\n=== 2. VI LON NHAT MOI PROPOSAL ===")

    # Chỉ lấy các proposal có tổng VP dương
    valid_votes = votes[
        votes["proposal_total_vp"] > 0
    ].copy()

    top = (
        valid_votes.sort_values(
            ["proposal_id", "share"],
            ascending=[True, False]
        )
        .drop_duplicates("proposal_id")
        .copy()
    )

    titles = proposals[
        ["proposal_id", "title"]
    ].drop_duplicates("proposal_id")

    top = top.merge(
        titles, on="proposal_id", how="left"
    )

    print(
        top[["title", "voter", "share"]]
        .to_string(index=False)
    )

    print("\n=== 3. VI XUAT HIEN NHIEU NHAT ===")

    wallet_summary = (
        votes.groupby("voter")
        .agg(
            proposals_voted=(
                "proposal_id", "nunique"
            ),
            average_share=("share", "mean"),
            max_share=("share", "max"),
        )
        .reset_index()
    )

    wallet_summary = wallet_summary.sort_values(
        ["proposals_voted", "average_share"],
        ascending=[False, False]
    )

    print(wallet_summary.head(10).to_string(index=False))

    print("\n=== 4. VI DUNG DAU NHIEU LAN NHAT ===")

    leaders = (
        top.groupby("voter")
        .agg(
            times_top1=("proposal_id", "nunique"),
            average_top_share=("share", "mean")
        )
        .reset_index()
        .sort_values(
            "times_top1", ascending=False
        )
    )

    print(leaders.head(10).to_string(index=False))

    # Xuất bảng phục vụ báo cáo
    top.to_csv(
        DATA_DIR / "top_voter_each_proposal.csv",
        index=False,
        encoding="utf-8-sig",
    )

    wallet_summary.to_csv(
        DATA_DIR / "wallet_history_summary.csv",
        index=False,
        encoding="utf-8-sig",
    )

    leaders.to_csv(
        DATA_DIR / "dominant_wallets.csv",
        index=False,
        encoding="utf-8-sig",
    )

    print("\nANALYSIS COMPLETE")


if __name__ == "__main__":
    main()
