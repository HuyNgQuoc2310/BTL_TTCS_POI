# Nạp `unittest` để dùng trong tệp này.
import unittest

# Lấy `MatrixFactorizationRecommender` từ mô-đun `src.poi_recommender.models.matrix_factorization`.
from src.poi_recommender.models.matrix_factorization import (
    MatrixFactorizationRecommender,
)
# Lấy `PopularityRecommender` từ mô-đun `src.poi_recommender.models.popularity`.
from src.poi_recommender.models.popularity import PopularityRecommender
# Lấy `UserBasedCFRecommender` từ mô-đun `src.poi_recommender.models.user_cf`.
from src.poi_recommender.models.user_cf import UserBasedCFRecommender


# Lưu giá trị tính từ biểu thức bên dưới vào `TRAIN`.
TRAIN = [
    {"user_id": "u1", "business_id": "a", "stars": 5.0},
    {"user_id": "u1", "business_id": "b", "stars": 4.0},
    {"user_id": "u2", "business_id": "a", "stars": 5.0},
    {"user_id": "u2", "business_id": "b", "stars": 4.0},
    {"user_id": "u2", "business_id": "c", "stars": 5.0},
    {"user_id": "u3", "business_id": "a", "stars": 1.0},
    {"user_id": "u3", "business_id": "b", "stars": 2.0},
    {"user_id": "u3", "business_id": "d", "stars": 5.0},
]


# Định nghĩa lớp `RecommendationModelTests` cho bước xử lý bên dưới.
class RecommendationModelTests(unittest.TestCase):
    # Kiểm thử trường hợp `models_do_not_recommend_items_already_seen_by_user` qua các điều kiện kiểm tra trong hàm.
    def test_models_do_not_recommend_items_already_seen_by_user(self) -> None:
        # Lưu giá trị tính từ biểu thức bên dưới vào `models` (mô hình).
        models = [
            PopularityRecommender(TRAIN),
            UserBasedCFRecommender(TRAIN),
            MatrixFactorizationRecommender(TRAIN, factors=3, epochs=2),
        ]
        # Duyệt `models` (mô hình) và nhận `model` (mô hình) ở mỗi lượt.
        for model in models:
            # Dùng `self.subTest(model=type(model).__name__)` trong khối rồi tự động kết thúc ngữ cảnh.
            with self.subTest(model=type(model).__name__):
                # Lưu kết quả của `recommend()` vào `recommendations`.
                recommendations = model.recommend("u1", 5)
                # Gọi `assertTrue()` để thực hiện thao tác tại đây.
                self.assertTrue(recommendations)
                # Gọi `assertNotIn()` để thực hiện thao tác tại đây.
                self.assertNotIn("a", {item for item, _ in recommendations})
                # Gọi `assertNotIn()` để thực hiện thao tác tại đây.
                self.assertNotIn("b", {item for item, _ in recommendations})

    # Kiểm thử trường hợp `matrix_factorization_is_seeded` qua các điều kiện kiểm tra trong hàm.
    def test_matrix_factorization_is_seeded(self) -> None:
        # Lưu kết quả của `MatrixFactorizationRecommender()` vào `first`.
        first = MatrixFactorizationRecommender(
            TRAIN, factors=3, epochs=2, random_seed=11
        )
        # Lưu kết quả của `MatrixFactorizationRecommender()` vào `second`.
        second = MatrixFactorizationRecommender(
            TRAIN, factors=3, epochs=2, random_seed=11
        )
        # Gọi `assertEqual()` để thực hiện thao tác tại đây.
        self.assertEqual(first.recommend("u1", 2), second.recommend("u1", 2))

    # Kiểm thử trường hợp `models_restrict_candidates_to_requested_city_catalog` qua các điều kiện kiểm tra trong hàm.
    def test_models_restrict_candidates_to_requested_city_catalog(self) -> None:
        # Lưu giá trị tính từ biểu thức bên dưới vào `models` (mô hình).
        models = [
            PopularityRecommender(TRAIN),
            UserBasedCFRecommender(TRAIN),
            MatrixFactorizationRecommender(TRAIN, factors=3, epochs=2),
        ]
        # Duyệt `models` (mô hình) và nhận `model` (mô hình) ở mỗi lượt.
        for model in models:
            # Dùng `self.subTest(model=type(model).__name__)` trong khối rồi tự động kết thúc ngữ cảnh.
            with self.subTest(model=type(model).__name__):
                # Lưu kết quả của `recommend()` vào `recommendations`.
                recommendations = model.recommend(
                    "u1", 5, allowed_business_ids={"c"}
                )
                # Gọi `assertTrue()` để thực hiện thao tác tại đây.
                self.assertTrue(recommendations)
                # Gọi `assertEqual()` để thực hiện thao tác tại đây.
                self.assertEqual(
                    {item for item, _ in recommendations},
                    {"c"},
                )


# Chỉ chạy chương trình khi tệp được gọi trực tiếp.
if __name__ == "__main__":
    # Gọi hàm chính để bắt đầu chương trình.
    unittest.main()
