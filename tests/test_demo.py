# Nạp `unittest` để dùng trong tệp này.
import unittest
# Lấy `DemoEngine` từ mô-đun `src.poi_recommender.demo`.
from src.poi_recommender.demo import DemoEngine
# Lấy `PopularityRecommender` từ mô-đun `src.poi_recommender.models.popularity`.
from src.poi_recommender.models.popularity import PopularityRecommender


# Định nghĩa lớp `DemoTests` cho bước xử lý bên dưới.
class DemoTests(unittest.TestCase):
    # Định nghĩa hàm `setUp` cho bước xử lý bên dưới.
    def setUp(self):
        # Lưu kết quả của `__new__()` vào thuộc tính `engine`.
        self.engine = DemoEngine.__new__(DemoEngine)
        # Lưu giá trị tính từ biểu thức bên dưới vào `train` (huấn luyện).
        train = [dict(user_id='u', business_id='seen', stars=5, date='2020-01-01'), dict(user_id='v', business_id='new', stars=4, date='2020-01-01'), dict(user_id='v', business_id='outside', stars=5, date='2020-01-01')]
        # Lưu bảng tra cứu được tạo từ các cặp khóa và giá trị vào `self.engine.metadata`.
        self.engine.metadata = {i: dict(name=i, city='City', state='ST', latitude=10, longitude=20) for i in ('seen', 'new', 'outside')}
        # Lưu bảng tra cứu theo các khóa liệt kê bên dưới vào `self.engine.profiles`.
        self.engine.profiles = {'u': dict(user_id='u', name='Name from user record')}
        # Lưu `['u']` vào `self.engine.users`.
        self.engine.users = ['u']
        # Lưu bảng tra cứu theo các khóa liệt kê bên dưới vào `self.engine.history`.
        self.engine.history = {'u': [train[0]]}
        # Lưu bảng tra cứu theo các khóa liệt kê bên dưới vào `self.engine.allowed`.
        self.engine.allowed = {'u': {'seen', 'new'}}
        # Lưu bảng tra cứu theo các khóa liệt kê bên dưới vào `self.engine.models`.
        self.engine.models = {'Popularity': PopularityRecommender(train)}

    # Kiểm thử trường hợp `recommendation_uses_model_and_excludes_seen_and_outside` qua các điều kiện kiểm tra trong hàm.
    def test_recommendation_uses_model_and_excludes_seen_and_outside(self):
        # Lưu kết quả của `recommend()` vào `result`.
        result = self.engine.recommend('u', 'Popularity', 5)
        # Gọi `assertEqual()` để thực hiện thao tác tại đây.
        self.assertEqual([r['business_id'] for r in result['recommendations']], ['new'])
        # Gọi `assertEqual()` để thực hiện thao tác tại đây.
        self.assertEqual(result['history'][0]['stars'], 5)
        # Gọi `assertEqual()` để thực hiện thao tác tại đây.
        self.assertEqual(result['candidate_count'], 1)

    # Kiểm thử trường hợp `unknown_user_model_and_invalid_k_rejected` qua các điều kiện kiểm tra trong hàm.
    def test_unknown_user_model_and_invalid_k_rejected(self):
        # Duyệt `[('unknown', 'Popularity', 5), ('u', 'fake', 5), ('u', 'Popularity', 0)]` và nhận `args` (tham số dòng lệnh) ở mỗi lượt.
        for args in [('unknown', 'Popularity', 5), ('u', 'fake', 5), ('u', 'Popularity', 0)]:
            # Dùng `self.assertRaises(ValueError)` trong khối rồi tự động kết thúc ngữ cảnh.
            with self.assertRaises(ValueError):
                # Gọi `recommend()` để thực hiện thao tác tại đây.
                self.engine.recommend(*args)

    # Kiểm thử trường hợp `search_uses_profile_name_or_id` qua các điều kiện kiểm tra trong hàm.
    def test_search_uses_profile_name_or_id(self):
        # Gọi `assertEqual()` để thực hiện thao tác tại đây.
        self.assertEqual(self.engine.search_users('name')['total'], 1)
        # Gọi `assertEqual()` để thực hiện thao tác tại đây.
        self.assertEqual(self.engine.search_users('missing')['total'], 0)
