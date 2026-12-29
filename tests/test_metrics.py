# Nạp `unittest` để dùng trong tệp này.
import unittest

# Lấy `ranking_metrics` từ mô-đun `src.poi_recommender.metrics`.
from src.poi_recommender.metrics import ranking_metrics


# Định nghĩa lớp `RankingMetricsTests` cho bước xử lý bên dưới.
class RankingMetricsTests(unittest.TestCase):
    # Kiểm thử trường hợp `relevant_item_at_rank_one` qua các điều kiện kiểm tra trong hàm.
    def test_relevant_item_at_rank_one(self) -> None:
        # Lưu kết quả của `ranking_metrics()` vào `result`.
        result = ranking_metrics(["place-a", "place-b"], {"place-a"}, 2)
        # Gọi `assertEqual()` để thực hiện thao tác tại đây.
        self.assertEqual(result["precision_at_2"], 0.5)
        # Gọi `assertEqual()` để thực hiện thao tác tại đây.
        self.assertEqual(result["recall_at_2"], 1.0)
        # Gọi `assertEqual()` để thực hiện thao tác tại đây.
        self.assertEqual(result["ndcg_at_2"], 1.0)

    # Kiểm thử trường hợp `empty_relevant_set_has_zero_metrics` qua các điều kiện kiểm tra trong hàm.
    def test_empty_relevant_set_has_zero_metrics(self) -> None:
        # Lưu kết quả của `ranking_metrics()` vào `result`.
        result = ranking_metrics(["place-a"], set(), 5)
        # Gọi `assertEqual()` để thực hiện thao tác tại đây.
        self.assertEqual(result["precision_at_5"], 0.0)
        # Gọi `assertEqual()` để thực hiện thao tác tại đây.
        self.assertEqual(result["recall_at_5"], 0.0)
        # Gọi `assertEqual()` để thực hiện thao tác tại đây.
        self.assertEqual(result["ndcg_at_5"], 0.0)

    # Kiểm thử trường hợp `zero_k_is_rejected` qua các điều kiện kiểm tra trong hàm.
    def test_zero_k_is_rejected(self) -> None:
        # Dùng `self.assertRaises(ValueError)` trong khối rồi tự động kết thúc ngữ cảnh.
        with self.assertRaises(ValueError):
            # Gọi `ranking_metrics()` để thực hiện thao tác tại đây.
            ranking_metrics(["place-a"], {"place-a"}, 0)


# Chỉ chạy chương trình khi tệp được gọi trực tiếp.
if __name__ == "__main__":
    # Gọi hàm chính để bắt đầu chương trình.
    unittest.main()
