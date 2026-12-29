# Nạp `tempfile` để dùng trong tệp này.
import tempfile
# Nạp `unittest` để dùng trong tệp này.
import unittest
# Lấy `Path` từ mô-đun `pathlib`.
from pathlib import Path

# Lấy `write_recommendation_map` từ mô-đun `src.poi_recommender.export`.
from src.poi_recommender.export import write_recommendation_map


# Định nghĩa lớp `RecommendationMapTests` cho bước xử lý bên dưới.
class RecommendationMapTests(unittest.TestCase):
    # Kiểm thử trường hợp `writes_map_markers_and_escapes_popup_text` qua các điều kiện kiểm tra trong hàm.
    def test_writes_map_markers_and_escapes_popup_text(self) -> None:
        # Lưu bảng tra cứu theo các khóa liệt kê bên dưới vào `row` (bản ghi).
        row = {
            # Ghi trường `user_id` vào bảng dữ liệu.
            "user_id": "user-1",
            # Ghi trường `model` (mô hình) vào bảng dữ liệu.
            "model": "Popularity",
            # Ghi trường `rank` (thứ hạng) vào bảng dữ liệu.
            "rank": 1,
            # Ghi trường `business_id` vào bảng dữ liệu.
            "business_id": "place-1",
            # Ghi trường `name` vào bảng dữ liệu.
            "name": "<Cafe>",
            # Ghi trường `city` (thành phố) vào bảng dữ liệu.
            "city": "Philadelphia",
            # Ghi trường `state` (bang) vào bảng dữ liệu.
            "state": "PA",
            # Ghi trường `categories` vào bảng dữ liệu.
            "categories": "Coffee",
            # Ghi trường `score` (điểm) vào bảng dữ liệu.
            "score": 4.5,
            # Ghi trường `latitude` (vĩ độ) vào bảng dữ liệu.
            "latitude": 39.95,
            # Ghi trường `longitude` (kinh độ) vào bảng dữ liệu.
            "longitude": -75.15,
        }
        # Dùng `tempfile.TemporaryDirectory()` trong khối rồi tự động kết thúc ngữ cảnh.
        with tempfile.TemporaryDirectory() as temp_dir:
            # Lưu `Path(temp_dir) / 'map.html'` vào `output` (đầu ra).
            output = Path(temp_dir) / "map.html"
            # Lưu kết quả của `write_recommendation_map()` vào `marker_count`.
            marker_count = write_recommendation_map([row], output)
            # Lưu kết quả của `read_text()` vào `html_content`.
            html_content = output.read_text(encoding="utf-8")

        # Gọi `assertEqual()` để thực hiện thao tác tại đây.
        self.assertEqual(marker_count, 1)
        # Gọi `assertIn()` để thực hiện thao tác tại đây.
        self.assertIn("39.95", html_content)
        # Gọi `assertIn()` để thực hiện thao tác tại đây.
        self.assertIn("&lt;Cafe&gt;", html_content)
        # Gọi `assertNotIn()` để thực hiện thao tác tại đây.
        self.assertNotIn("<Cafe>", html_content)


# Chỉ chạy chương trình khi tệp được gọi trực tiếp.
if __name__ == "__main__":
    # Gọi hàm chính để bắt đầu chương trình.
    unittest.main()
