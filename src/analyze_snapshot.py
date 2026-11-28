
from pathlib import Path
import json

import pandas as pd

from src.metrics import calculate_gini, calculate_hhi


DATA_DIR = Path("data/real/snapshot/yam.eth")


def main():
    votes_path = DATA_DIR / "votes.csv"
    metadata_path = DATA_DIR / "metadata.json"

    if not votes_path.exists():
        raise FileNotFoundError(votes_path)

    df = pd.read_csv(votes_path)

    print("\n=== 1. THONG TIN DU LIEU ===")
    print("So dong:", len(df))
    print("So vi khac nhau:", df["voter"].nunique())
    print("So dong trung ID:", df["id"].duplicated().sum())

    print("\n=== 2. KIEM TRA CHAT LUONG ===")
    print("Gia tri thieu:")
    print(df.isna().sum())

    df["vp"] = pd.to_numeric(
        df["vp"], errors="coerce"
    )

    invalid_vp = (
        df["vp"].isna()
        | ~df["vp"].apply(
            lambda x: pd.notna(x) and abs(x) != float("inf")
        )
        | (df["vp"] < 0)
    )

    print("VP khong hop le:", invalid_vp.sum())

    if df["id"].duplicated().any():
        raise ValueError("Phat hien trung vote ID")

    if invalid_vp.any():
        raise ValueError("Du lieu VP khong hop le")

    print("\n=== 3. PHAN BO QUYEN BIEU QUYET ===")

    # Tổng quyền biểu quyết theo từng địa chỉ trong
    # bộ dữ liệu của một proposal.
    wallet_power = (
        df.groupby("voter")["vp"]
        .sum()
        .sort_values(ascending=False)
    )

    total_vp = wallet_power.sum()

    print("Tong VP:", total_vp)
    print("Trung vi VP:", wallet_power.median())
    print("VP lon nhat:", wallet_power.max())

    if total_vp > 0:
        top1 = wallet_power.iloc[0] / total_vp
        top5 = wallet_power.head(5).sum() / total_vp

        print("Top 1 share:", f"{top1:.2%}")
        print("Top 5 share:", f"{top5:.2%}")

        gini = calculate_gini(wallet_power.values)
        hhi = calculate_hhi(wallet_power.values)

        print("Gini:", round(gini, 4))
        print("HHI:", round(hhi, 4))
    else:
        gini = 0.0
        hhi = None
        print("Khong co VP duong de tinh HHI")

    print("\n=== 4. THONG TIN NGUON ===")

    if metadata_path.exists():
        metadata = json.loads(
            metadata_path.read_text(encoding="utf-8")
        )
        print("Source:", metadata.get("source"))
        print(
            "Collected:",
            metadata.get("collected_at_utc")
        )
        print(
            "Proposal ID:",
            metadata.get("proposal_id")
        )

    print("\n=== 5. KET LUAN KY THUAT ===")
    print("Du lieu CSV da qua cac kiem tra co ban.")
    print(
        "CHUA suy ra voter apathy, collusion "
        "hoac mang uy quyen."
    )

    summary = {
        "rows": len(df),
        "unique_voters": int(df["voter"].nunique()),
        "total_vp": float(total_vp),
        "gini_voters": float(gini),
        "hhi_voters": hhi,
        "scope": "single_snapshot_proposal",
    }

    output = DATA_DIR / "analysis_summary.json"
    output.write_text(
        json.dumps(summary, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print("Da luu:", output)


if __name__ == "__main__":
    main()
