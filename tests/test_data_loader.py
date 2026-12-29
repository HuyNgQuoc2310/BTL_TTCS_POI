# Nạp `json` để dùng trong tệp này.
import json
# Nạp `tempfile` để dùng trong tệp này.
import tempfile
# Nạp `unittest` để dùng trong tệp này.
import unittest
# Lấy `Path` từ mô-đun `pathlib`.
from pathlib import Path

# Lấy `load_reviews` từ mô-đun `src.poi_recommender.data_loader`.
from src.poi_recommender.data_loader import load_reviews


# Định nghĩa lớp `ReviewSamplingTests` cho bước xử lý bên dưới.
class ReviewSamplingTests(unittest.TestCase):
    # Kiểm thử trường hợp `reservoir_sample_is_repeatable_and_not_first_n` qua các điều kiện kiểm tra trong hàm.
    def test_reservoir_sample_is_repeatable_and_not_first_n(self) -> None:
        # Lưu danh sách tạo bằng cách duyệt nguồn dữ liệu vào `records` (bản ghi).
        records = [
            {
                # Ghi trường `user_id` vào bảng dữ liệu.
                "user_id": f"user-{index % 8}",
                # Ghi trường `business_id` vào bảng dữ liệu.
                "business_id": f"place-{index % 12}",
                # Ghi trường `stars` vào bảng dữ liệu.
                "stars": 4,
                # Ghi trường `date` vào bảng dữ liệu.
                "date": f"2024-01-{index % 28 + 1:02d}",
            }
            # Duyệt nguồn để tạo các phần tử của biểu thức trên.
            for index in range(100)
        ]
        # Dùng `tempfile.TemporaryDirectory()` trong khối rồi tự động kết thúc ngữ cảnh.
        with tempfile.TemporaryDirectory() as temp_dir:
            # Lưu `Path(temp_dir) / 'reviews.json'` vào `path` (đường dẫn).
            path = Path(temp_dir) / "reviews.json"
            # Ghi nội dung văn bản trên `path` với `''.join((json.dumps(row) + '\n' for row in records))`.
            path.write_text(
                "".join(json.dumps(row) + "\n" for row in records),
                # Khai báo hoặc truyền giá trị cho `encoding` trong biểu thức nhiều dòng.
                encoding="utf-8",
            )
            # Lưu kết quả của `load_reviews()` vào `first`.
            first = load_reviews(path, 10, sampling="reservoir", random_seed=7)
            # Lưu kết quả của `load_reviews()` vào `second`.
            second = load_reviews(path, 10, sampling="reservoir", random_seed=7)

        # Gọi `assertEqual()` để thực hiện thao tác tại đây.
        self.assertEqual(first, second)
        # Gọi `assertEqual()` để thực hiện thao tác tại đây.
        self.assertEqual(len(first), 10)
        # Gọi `assertNotEqual()` để thực hiện thao tác tại đây.
        self.assertNotEqual(first, records[:10])


# Chỉ chạy chương trình khi tệp được gọi trực tiếp.
if __name__ == "__main__":
    # Gọi hàm chính để bắt đầu chương trình.
    unittest.main()
