# Nạp `unittest` để dùng trong tệp này.
import unittest
# Lấy `chronological_split`, `evaluation_context` từ mô-đun `src.poi_recommender.protocol`.
from src.poi_recommender.protocol import chronological_split, evaluation_context
# Lấy `GeoHybridRecommender` từ mô-đun `src.poi_recommender.models.geo_hybrid`.
from src.poi_recommender.models.geo_hybrid import GeoHybridRecommender


# Định nghĩa lớp `ProtocolTests` cho bước xử lý bên dưới.
class ProtocolTests(unittest.TestCase):
    # Kiểm thử trường hợp `latest_negative_does_not_become_earlier_positive` qua các điều kiện kiểm tra trong hàm.
    def test_latest_negative_does_not_become_earlier_positive(self):
        # Lưu `[dict(user_id='u', business_id='a', stars=5, date='1')]` vào `train` (huấn luyện).
        train = [dict(user_id='u', business_id='a', stars=5, date='1')]
        # Lưu giá trị tính từ biểu thức bên dưới vào `heldout` (giữ lại để đánh giá).
        heldout = [dict(user_id='u', business_id='b', stars=5, date='2'), dict(user_id='u', business_id='c', stars=1, date='3')]
        # Lưu kết quả của `evaluation_context()` vào `eligible` (các mục tiêu đủ điều kiện), `_`, `_`, `counts` (các bộ đếm).
        eligible, _, _, counts = evaluation_context(train, heldout, {'a': {'city': 'A', 'state': 'X'}})
        # Gọi `assertEqual()` để thực hiện thao tác tại đây.
        self.assertEqual(eligible, [])
        # Gọi `assertEqual()` để thực hiện thao tác tại đây.
        self.assertEqual(counts['positive_latest'], 0)

    # Kiểm thử trường hợp `city_is_inferred_from_train_not_target` qua các điều kiện kiểm tra trong hàm.
    def test_city_is_inferred_from_train_not_target(self):
        # Lưu `[dict(user_id='u', business_id='a', stars=5, date='1')]` vào `train` (huấn luyện).
        train = [dict(user_id='u', business_id='a', stars=5, date='1')]
        # Lưu `[dict(user_id='u', business_id='b', stars=5, date='2')]` vào `heldout` (giữ lại để đánh giá).
        heldout = [dict(user_id='u', business_id='b', stars=5, date='2')]
        # Lưu bảng tra cứu theo các khóa liệt kê bên dưới vào `meta`.
        meta = {'a': {'city': 'A', 'state': 'X'}, 'b': {'city': 'B', 'state': 'X'}}
        # Lưu kết quả của `evaluation_context()` vào `_`, `_`, `allowed` (được phép xét), `_`.
        _, _, allowed, _ = evaluation_context(train, heldout, meta)
        # Gọi `assertEqual()` để thực hiện thao tác tại đây.
        self.assertEqual(allowed['u'], {'a'})

    # Kiểm thử trường hợp `global_time_boundaries_do_not_overlap` qua các điều kiện kiểm tra trong hàm.
    def test_global_time_boundaries_do_not_overlap(self):
        # Lưu danh sách tạo bằng cách duyệt nguồn dữ liệu vào `rows` (bản ghi).
        rows = [dict(user_id='u', business_id=str(i), date=f'2020-01-{i//2+1:02}', stars=5) for i in range(40)]
        # Lưu kết quả của `chronological_split()` vào `train` (huấn luyện), `val`, `test` (kiểm thử).
        train, val, test = chronological_split(rows)
        # Gọi `assertLess()` để thực hiện thao tác tại đây.
        self.assertLess(max(r['date'] for r in train), min(r['date'] for r in val))
        # Gọi `assertLess()` để thực hiện thao tác tại đây.
        self.assertLess(max(r['date'] for r in val), min(r['date'] for r in test))
        # Gọi `assertEqual()` để thực hiện thao tác tại đây.
        self.assertEqual(len(train)+len(val)+len(test), len(rows))

    # Kiểm thử trường hợp `unreachable_target_is_kept_in_denominator` qua các điều kiện kiểm tra trong hàm.
    def test_unreachable_target_is_kept_in_denominator(self):
        # Lưu `[dict(user_id='u', business_id='a', stars=5, date='1')]` vào `train` (huấn luyện).
        train = [dict(user_id='u', business_id='a', stars=5, date='1')]
        # Lưu giá trị tính từ biểu thức bên dưới vào `heldout` (giữ lại để đánh giá).
        heldout = [dict(user_id='u', business_id='b', stars=5, date='2'), dict(user_id='cold', business_id='a', stars=5, date='2')]
        # Lưu kết quả của `evaluation_context()` vào `eligible` (các mục tiêu đủ điều kiện), `covered` (các mục tiêu có trong tập ứng viên), `_`, `counts` (các bộ đếm).
        eligible, covered, _, counts = evaluation_context(train, heldout, {'a': {'city': 'A', 'state': 'X'}})
        # Gọi `assertEqual()` để thực hiện thao tác tại đây.
        self.assertEqual(len(eligible), 1)
        # Gọi `assertEqual()` để thực hiện thao tác tại đây.
        self.assertEqual(covered, [])
        # Gọi `assertEqual()` để thực hiện thao tác tại đây.
        self.assertEqual(counts['cold_user'], 1)
        # Gọi `assertEqual()` để thực hiện thao tác tại đây.
        self.assertEqual(counts['outside_candidate_catalog'], 1)

    # Kiểm thử trường hợp `geography_changes_order_and_zero_weight_preserves_base` qua các điều kiện kiểm tra trong hàm.
    def test_geography_changes_order_and_zero_weight_preserves_base(self):
        # Định nghĩa lớp `Base` cho bước xử lý bên dưới.
        class Base:
            # Lưu `['near', 'far']` vào `items` (địa điểm).
            items = ['near', 'far']
            # Xếp hạng các địa điểm ứng viên và lấy tối đa K kết quả.
            def recommend(self, user, k, allowed=None):
                # Trả về `[(i, 3.0) for i in ['far', 'near'] if allowed is None or i in allowed][:k]` cho nơi gọi.
                return [(i, 3.) for i in ['far', 'near'] if allowed is None or i in allowed][:k]
        # Lưu bảng tra cứu theo các khóa liệt kê bên dưới vào `metadata` (thông tin địa điểm).
        metadata = {'seen': dict(latitude=0, longitude=0), 'near': dict(latitude=0, longitude=.01), 'far': dict(latitude=0, longitude=20)}
        # Lưu `[dict(user_id='u', business_id='seen')]` vào `train` (huấn luyện).
        train = [dict(user_id='u', business_id='seen')]
        # Lưu kết quả của `GeoHybridRecommender()` vào `hybrid`.
        hybrid = GeoHybridRecommender(Base(), train, metadata, .5, 5)
        # Gọi `assertEqual()` để thực hiện thao tác tại đây.
        self.assertEqual(hybrid.recommend('u', 1)[0][0], 'near')
        # Gọi `assertEqual()` để thực hiện thao tác tại đây.
        self.assertEqual(hybrid.recommend('u', 2, {'far'})[0][0], 'far')
        # Gọi `assertEqual()` để thực hiện thao tác tại đây.
        self.assertEqual(GeoHybridRecommender(Base(), train, metadata, 0).recommend('u', 1)[0][0], 'far')
        # Gọi `assertEqual()` để thực hiện thao tác tại đây.
        self.assertEqual(hybrid.recommend('unknown', 1)[0][0], 'far')


# Chỉ chạy chương trình khi tệp được gọi trực tiếp.
if __name__ == '__main__':
    # Gọi hàm chính để bắt đầu chương trình.
    unittest.main()
