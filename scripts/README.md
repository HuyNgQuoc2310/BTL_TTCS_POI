# Scripts: lệnh nào cần dùng?

Chạy các lệnh từ thư mục gốc dự án, ví dụ:

```powershell
python run.py
```

## Luồng chính để demo

`run.py` → `scripts/demo_app.py` → `src/poi_recommender/full_demo.py`

- `run.py`: cách ngắn nhất để khởi động ứng dụng.
- `demo_app.py`: chọn hồ sơ và in lịch sử cùng kết quả so sánh trong terminal.
- `src/poi_recommender/full_demo.py`: đọc SQLite + checkpoint và tính gợi ý cho user được chọn.
Nhấn Enter để xem hồ sơ mẫu, hoặc nhập tên/ID để tìm. Dùng `python run.py --help` để xem các tùy chọn.

## Chuẩn bị dữ liệu full (chỉ khi thiếu hoặc cần dựng lại)

```powershell
python -m scripts.prepare_full
```

Script này đọc Yelp JSON, tạo SQLite và huấn luyện checkpoint trên mọi review hợp lệ. Để chạy demo với checkpoint đã có, dùng `python run.py`.

## Đánh giá và tạo tài liệu báo cáo

```powershell
python -m scripts.evaluate_full
python -m scripts.build_report
```

`evaluate_full.py` chạy thực nghiệm chia theo thời gian và ghi kết quả vào `results/full_evaluation/`. Lệnh này huấn luyện lại cho thực nghiệm và có thể lâu. `build_report.py` tạo tài liệu từ kết quả đánh giá đã lưu.

## Công cụ phụ

- `inspect_dataset.py`: xem nhanh thống kê dữ liệu.
- `run_report.py`, `run_experiments.py`, `serve_demo.py`: pipeline thí nghiệm mẫu và map cũ. Giữ để đối chiếu/tái lập phiên bản cũ; không thuộc đường chạy demo mặc định hiện tại.

Các file cũ vẫn được giữ vì chúng được các tài liệu, kiểm tra hoặc artifact lịch sử tham chiếu. Chỉ cân nhắc chuyển/xóa khi đã xác nhận không cần tái lập kết quả cũ.
