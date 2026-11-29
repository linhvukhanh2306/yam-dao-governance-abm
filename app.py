from pathlib import Path
import json

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent

SNAPSHOT = ROOT / "data/real/snapshot/yam.eth"
HISTORY = SNAPSHOT / "history"
ONCHAIN = ROOT / "data/real/onchain/yam/history"
SIMULATED = ROOT / "data/simulated"
DEMO = ROOT / "outputs/final_demo"

st.set_page_config(
    page_title="DAO Governance Simulation",
    page_icon="🗳️",
    layout="wide",
)

@st.cache_data
def load_csv(path):
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path, encoding="utf-8-sig")

@st.cache_data
def load_json(path):
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8-sig"))

def section(title, description):
    st.subheader(title)
    st.caption(description)

st.title("DAO Governance Simulation")
st.caption(
    "Nghiên cứu sự thờ ơ cử tri, ủy quyền "
    "và động cơ liên minh trong quản trị DAO"
)

st.info(
    "Dữ liệu Yam DAO là quan sát thực tế. "
    "Các mô hình ABM, Liquid Delegation và "
    "Collusion Feedback là thực nghiệm giả định."
)

summary = load_json(DEMO / "demo_summary.json")
scenarios = summary.get("scenarios", [])
votes = load_csv(HISTORY / "all_votes.csv")
metrics = load_csv(HISTORY / "proposal_metrics.csv")
delegations = load_csv(ONCHAIN / "delegate_changed.csv")
robustness = load_csv(
    SIMULATED / "exhaustive_order_robustness.csv"
)

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Tổng quan",
    "🗳️ Dữ liệu Yam DAO",
    "🔄 Mô phỏng ABM",
    "📈 Phân tích độ nhạy",
    "📐 Mô hình tiến hóa",
])

with tab1:
    section(
        "Tổng quan nghiên cứu",
        "Tổng hợp dữ liệu và kết quả mô phỏng."
    )

    unique_voters = (
        votes["voter"].nunique()
        if "voter" in votes.columns else 0
    )

    a, b, c, d = st.columns(4)
    a.metric("Đề xuất lịch sử", len(metrics))
    b.metric("Ví bỏ phiếu", unique_voters)
    c.metric("Lượt bỏ phiếu", len(votes))
    d.metric("Sự kiện ủy quyền", len(delegations))

    st.subheader("Kết quả các kịch bản chính")

    if scenarios:
        overview = pd.DataFrame([
            {
                "Kịch bản": row["name"],
                "Chính sách": row["policy"],
                "Trọng số": row["weight"],
                "Turnout cuối (%)": round(
                    row["final_turnout"] * 100, 2
                ),
                "Hành vi": row["behavior"],
            }
            for row in scenarios
        ])

        st.dataframe(
            overview,
            hide_index=True,
            width="stretch",
        )

        st.bar_chart(
            overview.set_index("Kịch bản")[
                "Turnout cuối (%)"
            ],
            y_label="Turnout (%)",
        )
    else:
        st.warning(
            "Chưa tìm thấy demo_summary.json. "
            "Hãy chạy python -m src.final_demo."
        )

with tab2:
    section(
        "Dữ liệu quản trị Yam DAO",
        "Dữ liệu từ Snapshot và Ethereum."
    )

    st.subheader("Mức độ tập trung quyền biểu quyết")

    if not metrics.empty:
        available = [
            col for col in [
                "title", "voters", "total_vp",
                "gini", "hhi",
                "top1_share", "top5_share"
            ]
            if col in metrics.columns
        ]

        st.dataframe(
            metrics[available],
            hide_index=True,
            width="stretch",
        )

        if "hhi" in metrics.columns:
            chart = metrics[["hhi"]].copy()
            chart.index = range(1, len(chart) + 1)
            st.line_chart(
                chart,
                x_label="Đề xuất trong tập dữ liệu",
                y_label="HHI",
            )

    st.subheader("Sự kiện DelegateChanged")

    if not delegations.empty:
        col1, col2 = st.columns(2)

        col1.metric(
            "Sự kiện đã lưu",
            len(delegations),
        )
        col2.metric(
            "Ví thực hiện ủy quyền",
            delegations["delegator"].nunique()
            if "delegator" in delegations.columns
            else 0,
        )

        if "delegation_type" in delegations.columns:
            counts = (
                delegations["delegation_type"]
                .value_counts()
            )
            st.bar_chart(counts)

        st.dataframe(
            delegations,
            hide_index=True,
            width="stretch",
        )

    st.caption(
        "Lịch sử ủy quyền thu thập chưa được "
        "chứng minh đầy đủ cho toàn bộ Yam DAO."
    )

with tab3:
    section(
        "Mô phỏng hành vi Agent",
        "Ba kịch bản được tạo từ mô hình ABM."
    )

    if scenarios:
        names = [row["name"] for row in scenarios]

        selected = st.selectbox(
            "Chọn kịch bản mô phỏng",
            names,
        )

        scenario = next(
            row for row in scenarios
            if row["name"] == selected
        )

        x, y, z = st.columns(3)

        x.metric(
            "Turnout cuối",
            f"{scenario['final_turnout']:.2%}",
        )
        y.metric(
            "Sức mạnh liên minh cuối",
            f"{scenario['final_coalition_share']:.2%}",
        )
        z.metric(
            "Số vòng turnout bằng 0",
            scenario["zero_turnout_periods"],
        )

        st.write("**Chiến lược cuối cùng của Agent**")

        strategies = pd.DataFrame([
            {"Agent": name, "Chiến lược": strategy}
            for name, strategy in
            scenario["final_strategies"].items()
        ])

        st.dataframe(
            strategies,
            hide_index=True,
            width="stretch",
        )

        st.write(
            "Chế độ cập nhật:",
            scenario["mode"],
        )
        st.write(
            "Chính sách ủy quyền:",
            scenario["policy"],
        )
        st.write(
            "Hành vi mô hình:",
            scenario["behavior"],
        )

        history = load_csv(DEMO / "demo_history.csv")

        if not history.empty and "scenario" in history.columns:
            subset = history[
                history["scenario"] == selected
            ].copy()

            time_col = next(
                (
                    col for col in ["round", "sweep", "step"]
                    if col in subset.columns
                ),
                None,
            )

            turnout_col = next(
                (
                    col for col in [
                        "effective_turnout", "turnout"
                    ]
                    if col in subset.columns
                ),
                None,
            )

            if time_col and turnout_col and not subset.empty:
                subset[turnout_col] = pd.to_numeric(
                    subset[turnout_col],
                    errors="coerce",
                ) * 100

                st.subheader("Diễn biến Turnout")
                st.line_chart(
                    subset.set_index(time_col)[turnout_col],
                    y_label="Turnout (%)",
                )

            with st.expander("Dữ liệu từng vòng"):
                st.dataframe(
                    subset,
                    hide_index=True,
                    width="stretch",
                )
    else:
        st.warning("Chưa có dữ liệu kịch bản.")

with tab4:
    section(
        "Phân tích độ nhạy và độ ổn định",
        "So sánh các thứ tự cập nhật Agent."
    )

    if not robustness.empty:
        df = robustness.copy()

        df["weight"] = pd.to_numeric(
            df["weight"], errors="coerce"
        )
        df["final_turnout"] = pd.to_numeric(
            df["final_turnout"], errors="coerce"
        )
        df["zero_turnout"] = (
            df["zero_turnout"]
            .astype(str)
            .str.lower()
            .eq("true")
        )

        grouped = df.groupby("weight").agg(
            configurations=("zero_turnout", "size"),
            zero_cases=("zero_turnout", "sum"),
            avg_turnout=("final_turnout", "mean"),
        ).reset_index()

        grouped["zero_rate_percent"] = (
            grouped["zero_cases"]
            / grouped["configurations"]
            * 100
        )

        grouped["avg_turnout_percent"] = (
            grouped["avg_turnout"] * 100
        )

        st.dataframe(
            grouped,
            hide_index=True,
            width="stretch",
        )

        st.subheader("Tỷ lệ cấu hình turnout bằng 0")

        st.bar_chart(
            grouped.set_index("weight")[
                "zero_rate_percent"
            ],
            x_label="Collusion weight",
            y_label="Tỷ lệ (%)",
        )

        st.caption(
            "Các tỷ lệ phản ánh số thứ tự cập nhật "
            "trong mô hình 5 Agent, không phải "
            "xác suất xảy ra trên DAO thực tế."
        )
    else:
        st.warning(
            "Không tìm thấy dữ liệu "
            "exhaustive_order_robustness.csv."
        )


    # === ROBUSTNESS EXPLORER V1 ===
    if not robustness.empty:
        st.subheader('Ph\xe2n b\u1ed1 turnout cu\u1ed1i')
        st.caption(
            'M\xe0u \u0111\u1ecf bi\u1ec3u th\u1ecb turnout th\u1ea5p; m\xe0u xanh bi\u1ec3u th\u1ecb turnout cao. \u0110\xe2y l\xe0 d\u1eef li\u1ec7u m\xf4 ph\u1ecfng, kh\xf4ng ph\u1ea3i x\xe1c su\u1ea5t th\u1edd \u01a1 trong DAO th\u1ef1c t\u1ebf.')

        explorer = robustness.copy()
        explorer["weight"] = pd.to_numeric(
            explorer["weight"], errors="coerce"
        )
        explorer["final_turnout"] = pd.to_numeric(
            explorer["final_turnout"], errors="coerce"
        )

        matrix = explorer.pivot_table(
            index="update_order",
            columns="weight",
            values="final_turnout",
            aggfunc="first",
        ).sort_index()

        st.dataframe(
            (matrix * 100).style.format("{:.2f}")
                .background_gradient(
                    cmap="RdYlGn",
                    vmin=0,
                    vmax=100,
                ),
            width="stretch",
            height=400,
        )

        st.caption(
            'M\xe0u \u0111\u1ecf bi\u1ec3u th\u1ecb turnout th\u1ea5p; m\xe0u xanh bi\u1ec3u th\u1ecb turnout cao. \u0110\xe2y l\xe0 d\u1eef li\u1ec7u m\xf4 ph\u1ecfng, kh\xf4ng ph\u1ea3i x\xe1c su\u1ea5t th\u1edd \u01a1 trong DAO th\u1ef1c t\u1ebf.'
        )

        selected_weight = st.selectbox(
            'Ph\xe2n t\xedch chi ti\u1ebft collusion_weight',
            sorted(explorer["weight"].dropna().unique()),
            key="robustness_weight",
        )

        selected_rows = explorer[
            explorer["weight"] == selected_weight
        ].copy()

        selected_rows["zero_turnout"] = (
            selected_rows["zero_turnout"]
            .astype(str)
            .str.lower()
            .eq("true")
        )

        total = len(selected_rows)
        zero = int(selected_rows["zero_turnout"].sum())

        left, right = st.columns(2)
        left.metric('Th\u1ee9 t\u1ef1 \u0111\xe3 ki\u1ec3m tra', total)
        right.metric(
            'C\u1ea5u h\xecnh turnout b\u1eb1ng 0',
            f"{zero}/{total}",
        )

        st.subheader('Ph\xe2n b\u1ed1 turnout cu\u1ed1i')

        distribution = (
            selected_rows["final_turnout"]
            .mul(100)
            .round(2)
            .value_counts()
            .sort_index()
        )

        st.bar_chart(
            distribution,
            x_label='Turnout cu\u1ed1i (%)',
            y_label='S\u1ed1 c\u1ea5u h\xecnh',
        )

        with st.expander(
            'Xem chi ti\u1ebft t\u1eebng th\u1ee9 t\u1ef1 c\u1eadp nh\u1eadt'
        ):
            st.dataframe(
                selected_rows[
                    [
                        "update_order",
                        "final_turnout",
                        "zero_turnout",
                    ]
                ],
                hide_index=True,
                width="stretch",
            )



    # === YAM EMPIRICAL ROBUSTNESS V1 ===
    st.divider()
    st.subheader("Ph\u00e2n t\u00edch 30 m\u1eabu tham chi\u1ebfu Yam DAO")

    experiment_path = Path(
        "outputs/experiments/yam_multiseed_robustness.csv"
    )

    if experiment_path.exists():
        experiment_df = pd.read_csv(experiment_path)

        uniform_df = experiment_df[
            experiment_df["scenario"] == "UNIFORM"
        ].copy()

        yam_df = experiment_df[
            experiment_df["scenario"] == "YAM_REFERENCE"
        ].copy()

        numeric_fields = [
            "initial_gini",
            "turnout",
            "hhi",
            "top1",
        ]

        invalid_fields = []

        for field in numeric_fields:
            if field not in experiment_df.columns:
                invalid_fields.append(field)
                continue

            values = pd.to_numeric(
                experiment_df[field],
                errors="coerce",
            )

            if (
                values.isna().any()
                or not values.between(0, 1).all()
            ):
                invalid_fields.append(field)
            else:
                experiment_df[field] = values.astype(float)

        if uniform_df.empty or yam_df.empty:
            st.warning(
                "Missing comparison data."
            )
        elif invalid_fields:
            st.warning(
                "Invalid experiment data in: "
                + ", ".join(invalid_fields)
                + ". Check the CSV before analysis."
            )
        else:
            uniform_df = experiment_df[
                experiment_df["scenario"] == "UNIFORM"
            ].copy()

            yam_df = experiment_df[
                experiment_df["scenario"] == "YAM_REFERENCE"
            ].copy()

            baseline_hhi = float(uniform_df["hhi"].iloc[0])

            higher = int(
                (yam_df["hhi"] > baseline_hhi + 1e-9).sum()
            )
            lower = int(
                (yam_df["hhi"] < baseline_hhi - 1e-9).sum()
            )
            low_turnout = int(
                (yam_df["turnout"] < 0.999999).sum()
            )

            st.caption(
                "30 m\u1eabu m\u00f4 ph\u1ecfng, kh\u00f4ng ph\u1ea3i "
                "30 quan s\u00e1t DAO \u0111\u1ed9c l\u1eadp."
            )

            c1, c2, c3 = st.columns(3)
            c1.metric("HHI \u0111\u1ed1i ch\u1ee9ng", f"{baseline_hhi:.4f}")
            c2.metric(
                "HHI Yam trung b\u00ecnh",
                f"{yam_df['hhi'].mean():.4f}",
            )
            c3.metric(
                "M\u1eabu turnout gi\u1ea3m",
                f"{low_turnout}/{len(yam_df)}",
            )

            st.subheader("Ph\u00e2n b\u1ed1 HHI cu\u1ed1i")
            bins = [i / 10 for i in range(11)]
            labels = [
                f"{i / 10:.1f}-{(i + 1) / 10:.1f}"
                for i in range(10)
            ]

            groups = pd.cut(
                yam_df["hhi"],
                bins=bins,
                labels=labels,
                include_lowest=True,
            )

            counts = groups.value_counts(sort=False)

            distribution = pd.DataFrame({
                "HHI range": labels,
                "Samples": [
                    int(counts.get(label, 0))
                    for label in labels
                ],
            })

            assert distribution["Samples"].sum() == len(yam_df)

            st.bar_chart(
                distribution,
                x="HHI range",
                y="Samples",
                x_label="Kho\u1ea3ng HHI",
                y_label="S\u1ed1 m\u1eabu",
            )

            st.caption(
                "M\u1ed7i c\u1ed9t th\u1ec3 hi\u1ec7n "
                "s\u1ed1 m\u1eabu trong m\u1ed9t kho\u1ea3ng HHI."
            )

            st.subheader("Gini ban \u0111\u1ea7u v\u00e0 HHI cu\u1ed1i")
            st.scatter_chart(
                yam_df,
                x="initial_gini",
                y="hhi",
            )

            comparison = pd.DataFrame({
                "Nh\u00f3m": [
                    "HHI cao h\u01a1n",
                    "HHI th\u1ea5p h\u01a1n",
                ],
                "S\u1ed1 m\u1eabu": [higher, lower],
            })

            st.subheader("So s\u00e1nh v\u1edbi \u0111\u1ed1i ch\u1ee9ng")
            st.dataframe(
                comparison,
                hide_index=True,
                width="stretch",
            )

            st.caption(
                "Voting power tham chi\u1ebfu t\u1eeb YIP-210 "
                "v\u00e0 m\u1ea1ng \u1ee7y quy\u1ec1n gi\u1ea3 "
                "\u0111\u1ecbnh. K\u1ebft qu\u1ea3 kh\u00f4ng "
                "\u0111\u1ea1i di\u1ec7n cho to\u00e0n b\u1ed9 "
                "DAO th\u1ef1c t\u1ebf."
            )
    else:
        st.info("Ch\u01b0a c\u00f3 file th\u1ef1c nghi\u1ec7m Yam DAO.")


with tab5:
    st.header("Mô hình tiến hóa")

    st.info(
        "Kết quả thực nghiệm giả định, "
        "không phải kết quả quan sát trên blockchain."
    )

    evolution = load_csv(
        SIMULATED / "replicator_dynamics_results.csv"
    )

    ess = load_csv(
        SIMULATED / "ess_analysis_results.csv"
    )

    network = load_csv(
        SIMULATED / "network_1000_rounds.csv"
    )

    st.subheader("1. Replicator Dynamics")

    if not evolution.empty:
        scenario = st.selectbox(
            "Kịch bản",
            evolution["scenario"].unique(),
            key="evolution_scenario",
        )

        selected = evolution[
            evolution["scenario"] == scenario
        ].sort_values("time")

        st.line_chart(
            selected.set_index("time")[
                ["share_A", "share_D", "share_C"]
            ],
            x_label="Thời gian mô phỏng",
            y_label="Tỷ trọng chiến lược",
        )

        with st.expander("Dữ liệu mô phỏng"):
            st.dataframe(selected, hide_index=True)
    else:
        st.warning("Chưa có dữ liệu Replicator Dynamics.")

    st.divider()
    st.subheader("2. Kết quả phân tích ESS")

    if not ess.empty:
        st.metric("Số điểm cân bằng", len(ess))
        st.dataframe(ess, hide_index=True)
    else:
        st.warning("Chưa có dữ liệu ESS.")

    st.divider()
    st.subheader("3. Mô phỏng 1.000 vòng")

    st.caption("Mô hình mạng cố định gồm 5 Agent.")

    if not network.empty:
        st.metric(
            "Số vòng mô phỏng",
            int(network["round"].max()),
        )

        st.line_chart(
            network.set_index("round")[
                ["share_A", "share_D", "share_N"]
            ],
            x_label="Vòng mô phỏng",
            y_label="Tỷ trọng chiến lược",
        )

        with st.expander("Dữ liệu từng vòng"):
            st.dataframe(network, hide_index=True)
    else:
        st.warning("Chưa có dữ liệu mô phỏng.")



    st.divider()
    st.subheader("4. Mô phỏng mạng động NetworkX")

    st.caption(
        "Mạng tương tác giả lập Watts-Strogatz, "
        "không phải mạng ủy quyền thực tế."
    )

    dynamic = load_csv(
        SIMULATED / "dynamic_network_results.csv"
    )

    if not dynamic.empty:
        a, b, c, d = st.columns(4)

        a.metric("Số Agent", int(dynamic["agents"].iloc[0]))
        b.metric("Số vòng", int(dynamic["round"].max()))
        c.metric("Số liên kết", int(dynamic["edges"].iloc[-1]))
        d.metric(
            "Clustering cuối",
            f"{dynamic['clustering'].iloc[-1]:.4f}",
        )

        st.write("**Diễn biến chiến lược A/D/C**")

        st.line_chart(
            dynamic.set_index("round")[
                ["share_A", "share_D", "share_C"]
            ],
            x_label="Vòng mô phỏng",
            y_label="Tỷ trọng chiến lược",
        )

        st.write("**Sự thay đổi cấu trúc mạng lưới**")

        st.line_chart(
            dynamic.set_index("round")["clustering"],
            x_label="Vòng mô phỏng",
            y_label="Clustering coefficient",
        )

        with st.expander("Dữ liệu mạng động"):
            st.dataframe(dynamic, hide_index=True)
    else:
        st.warning("Chưa có dữ liệu NetworkX.")


    st.divider()
    st.subheader("5. Phân phối quyền biểu quyết")

    power_df = load_csv(
        SIMULATED / "integrated_network_power.csv"
    )

    if not power_df.empty:

        distribution = st.selectbox(
            "Phân phối ban đầu",
            power_df["distribution"].unique(),
            key="power_distribution",
        )

        selected_power = power_df[
            power_df["distribution"] == distribution
        ].sort_values("round")

        last = selected_power.iloc[-1]

        a, b, c, d = st.columns(4)

        a.metric("Voting Power", f"{last['total_power']:,.0f}")
        b.metric("Gini", f"{last['gini']:.4f}")
        c.metric("HHI", f"{last['hhi']:.4f}")
        d.metric("Top 1 Share", f"{last['top1_share']:.2%}")

        st.write("**Gini, HHI & Top 1 Share**")

        st.line_chart(
            selected_power.set_index("round")[
                ["gini", "hhi", "top1_share"]
            ]
        )

        st.write("**Voting Power A/D/C**")

        st.line_chart(
            selected_power.set_index("round")[
                ["power_A", "power_D", "power_C"]
            ]
        )

        st.write("**Delegation Links**")

        st.line_chart(
            selected_power.set_index("round")[
                "delegation_edges"
            ]
        )

        with st.expander("Dữ liệu chi tiết"):
            st.dataframe(
                selected_power,
                hide_index=True,
            )

        st.caption(
            "Synthetic agents and hypothetical delegation network."
        )

    else:
        st.warning("Missing integrated network power data.")

st.divider()
st.caption(
    "DAO Governance Simulation | "
    "Research prototype | "
    "Không phải hệ thống quản trị blockchain trực tiếp"
)
