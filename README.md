
# YAM DAO Governance Simulation

## 1. Giới thiệu

Dự án nghiên cứu hành vi biểu quyết, sự thờ ơ của cử tri,
cơ chế ủy quyền và sự tập trung quyền lực trong quản trị DAO.

Hệ thống kết hợp dữ liệu thực tế từ YAM DAO,
Agent-Based Modeling, Game Theory, Replicator Dynamics,
ESS và mô phỏng mạng lưới NetworkX.

## 2. Công nghệ sử dụng

- Python 3.11.9
- NumPy, Pandas, SciPy
- NetworkX
- Web3.py
- Streamlit
- Solidity
- Ethereum Sepolia Testnet
- Pytest

## 3. Cấu trúc dự án

- src/: Mã nguồn xử lý dữ liệu và mô phỏng.
- data/: Dữ liệu thực tế và dữ liệu thực nghiệm.
- contracts/: Mã nguồn Smart Contract.
- deployments/: Thông tin triển khai Blockchain.
- tests/: Các bài kiểm thử tự động.
- experiments/: Các thực nghiệm nghiên cứu.
- reports/: Tài liệu và kết quả phân tích.
- app.py: Giao diện Streamlit.
- requirements.txt: Danh sách thư viện.
- start_dao_demo.bat: Khởi động Demo tự động.

## 4. Hướng dẫn cài đặt trên Windows

Yêu cầu Python 3.11.9 và Git.

Mở PowerShell tại thư mục dự án:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## 5. Khởi động chương trình

```powershell
.\start_dao_demo.bat
```

Chương trình tự động kiểm thử, chạy các mô hình,
tái tạo dữ liệu kết quả và khởi động Streamlit.

Truy cập Local URL được hiển thị trong terminal.

## 6. Kết quả kiểm thử

- 209 Unit Tests PASS.
- 10/10 bước khởi động Demo thành công.
- 30 seed và 60 bản ghi thực nghiệm được tái lập.
- 13 điểm cân bằng được phân tích.
- Mô phỏng NetworkX với 100 Agent trong 1.000 vòng.
- Phân tích Gini, HHI và Top 1 Share.
- Phân tích quyền biểu quyết theo chiến lược A/D/C.

## 7. Triển khai Blockchain

Smart Contract: LiquidGovernance.sol

Mạng triển khai: Ethereum Sepolia Testnet.

Contract Address:

0x8eb38cd7ed7f863d16154ec535d74cd589459222

Smart Contract minh họa cơ chế quản trị và ủy quyền.
Các mô hình tính toán và mô phỏng được thực hiện off-chain.

## 8. Giới hạn nghiên cứu

- Dữ liệu YAM DAO là dữ liệu quan sát thực tế.
- 100 Agent trong mô hình là các tác nhân giả lập.
- Mạng tương tác và mạng ủy quyền là mạng giả định.
- Các tham số Payoff mang tính thực nghiệm mô hình.
- Voting Power chưa phản hồi ngược vào Payoff.
- Kết quả mô phỏng không phải giao dịch thực tế trên Ethereum.

## 9. GitHub

https://github.com/linhvukhanh2306/yam-dao-governance-abm
