"""Import and train on ALL valid reviews from the local Yelp source files."""
# Nạp `argparse` để dùng trong tệp này.
import argparse
# Lấy `Path` từ mô-đun `pathlib`.
from pathlib import Path
# Lấy `FULL_DIR`, `build_database` từ mô-đun `src.poi_recommender.full_data`.
from src.poi_recommender.full_data import FULL_DIR, build_database
# Lấy `train_full` từ mô-đun `src.poi_recommender.models.full_mf`.
from src.poi_recommender.models.full_mf import train_full


# Chuẩn bị SQLite và huấn luyện mô hình trên toàn bộ dữ liệu.
def main():
    # Lưu kết quả của `ArgumentParser()` vào `parser` (bộ đọc tham số dòng lệnh).
    parser = argparse.ArgumentParser(description=__doc__)
    # Khai báo một tùy chọn dòng lệnh trên `parser` với `'--output'`.
    parser.add_argument('--output', type=Path, default=FULL_DIR)
    # Khai báo một tùy chọn dòng lệnh trên `parser` với `'--epochs'`.
    parser.add_argument('--epochs', type=int, default=15)
    # Khai báo một tùy chọn dòng lệnh trên `parser` với `'--factors'`.
    parser.add_argument('--factors', type=int, default=10)
    # Lưu tham số đọc được từ dòng lệnh vào `args` (tham số dòng lệnh).
    args = parser.parse_args()
    # Xét trường hợp `args.epochs < 1 or args.factors < 1` trước khi chạy nhánh này.
    if args.epochs < 1 or args.factors < 1:
        # Gọi `error()` để thực hiện thao tác tại đây.
        parser.error('epochs and factors must be positive')
    # Lưu kết quả của `build_database()` vào `manifest` (thông tin tổng hợp của dữ liệu).
    manifest = build_database(destination=args.output / 'yelp.sqlite')
    # Gọi `train_full()` để thực hiện thao tác tại đây.
    train_full(args.output / 'yelp.sqlite', manifest, args.epochs, args.factors)
    # In thông tin tiến độ hoặc kết quả với `'All-review model ready. Launch: python run.py'`.
    print('All-review model ready. Launch: python run.py', flush=True)


# Chỉ chạy chương trình khi tệp được gọi trực tiếp.
if __name__ == '__main__':
    # Gọi hàm chính để bắt đầu chương trình.
    main()
