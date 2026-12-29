# Nạp `argparse` để dùng trong tệp này.
import argparse
# Lấy `Counter` từ mô-đun `collections`.
from collections import Counter

# Lấy `BUSINESS_FILE`, `REVIEW_FILE` từ mô-đun `src.poi_recommender.config`.
from src.poi_recommender.config import BUSINESS_FILE, REVIEW_FILE
# Lấy `iter_jsonl` từ mô-đun `src.poi_recommender.data_loader`.
from src.poi_recommender.data_loader import iter_jsonl


# Đọc thống kê cơ bản để kiểm tra dữ liệu đầu vào.
def main() -> None:
    # Lưu kết quả của `ArgumentParser()` vào `parser` (bộ đọc tham số dòng lệnh).
    parser = argparse.ArgumentParser(description="Inspect a small Yelp JSONL sample.")
    # Khai báo một tùy chọn dòng lệnh trên `parser` với `'--max-records'`.
    parser.add_argument("--max-records", type=int, default=1000)
    # Lưu tham số đọc được từ dòng lệnh vào `args` (tham số dòng lệnh).
    args = parser.parse_args()

    # Duyệt `(('reviews', REVIEW_FILE), ('businesses', BUSINESS_FILE))` và nhận `label`, `path` (đường dẫn) ở mỗi lượt.
    for label, path in (("reviews", REVIEW_FILE), ("businesses", BUSINESS_FILE)):
        # Xử lý trường hợp kết quả của `exists()` rỗng hoặc có giá trị sai.
        if not path.exists():
            # Dừng nhánh hiện tại và báo lỗi `FileNotFoundError(f'Missing {label} file: {path}')`.
            raise FileNotFoundError(f"Missing {label} file: {path}")
        # Lưu bộ đếm vào `fields`.
        fields: Counter[str] = Counter()
        # Lưu `0` vào `count` (số lượng).
        count = 0
        # Duyệt kết quả của `iter_jsonl()` và nhận `record` ở mỗi lượt.
        for record in iter_jsonl(path, max_records=args.max_records):
            # Gọi `update()` để thực hiện thao tác tại đây.
            fields.update(record.keys())
            # Cộng thêm `1` vào `count` (số lượng).
            count += 1
        # In thông tin tiến độ hoặc kết quả với `f'{label}: sampled {count} records from {path.name}'`.
        print(f"{label}: sampled {count} records from {path.name}")
        # In thông tin tiến độ hoặc kết quả với `f"Fields: {', '.join(sorted(fields))}"`.
        print(f"Fields: {', '.join(sorted(fields))}")


# Chỉ chạy chương trình khi tệp được gọi trực tiếp.
if __name__ == "__main__":
    # Gọi hàm chính để bắt đầu chương trình.
    main()
