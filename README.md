# Khuyến nghị địa điểm (POI) trên Yelp

BTL gợi ý Top-K địa điểm người dùng chưa đánh giá trong khu vực hoạt động chính. Dự án so sánh Popularity, User-Based Collaborative Filtering, Matrix Factorization và GeoHybrid. GeoHybrid bổ sung tín hiệu khoảng cách vào điểm dự đoán của Matrix Factorization.

## Cài đặt và chạy demo

Chạy các lệnh từ thư mục gốc của repo bằng Python 3.10 trở lên.

```powershell
python -m pip install -r requirements.txt
```

Tải Yelp Open Dataset từ [trang dữ liệu Yelp](https://www.kaggle.com/datasets/yelp-dataset/yelp-dataset/data). Tạo thư mục `data/raw/` nếu chưa có và đặt ba tệp sau vào đó, giữ nguyên tên:

- `yelp_academic_dataset_business.json`
- `yelp_academic_dataset_review.json`
- `yelp_academic_dataset_user.json`

Repo không kèm dữ liệu Yelp, SQLite hay checkpoint. Chạy lệnh đầu để tạo SQLite và huấn luyện checkpoint từ dữ liệu gốc. Bước này có thể mất thời gian vì xử lý toàn bộ review. Khi đã có checkpoint, chạy demo trực tiếp bằng lệnh thứ hai.

```powershell
python -m scripts.prepare_full
python run.py
```

Trong demo, nhấn Enter để xem hồ sơ mẫu hoặc nhập tên/ID để tìm. Chọn một hồ sơ để xem lịch sử và kết quả Top 5. Dùng `python run.py --help` để xem cách chọn mô hình và đổi Top-K.

## Kiểm thử và đánh giá

```powershell
python -m unittest discover -s tests -v
```

Sau khi chuẩn bị SQLite, có thể chạy lại thí nghiệm chia theo thời gian bằng `python -m scripts.evaluate_full`.

- [Đề tài và mục tiêu](detai.md)
- [Kết quả đánh giá bốn mô hình trên nguồn Yelp đầy đủ](results/full_evaluation/ket_qua.md)
- [Kết quả thí nghiệm trên mẫu tối đa 300.000 review](results/experiment_report.md) (gồm Popularity, UserCF và Matrix Factorization)
