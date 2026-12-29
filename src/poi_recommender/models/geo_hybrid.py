"""An educational hybrid; not a reproduction of a published GeoMF model."""
# Lấy `defaultdict` từ mô-đun `collections`.
from collections import defaultdict
# Nạp `numpy` với tên `np` để dùng trong tệp này.
import numpy as np


# Kết hợp điểm mô hình nền với mức độ gần lịch sử địa lý.
class GeoHybridRecommender:
    # Khởi tạo dữ liệu và cấu hình mà đối tượng dùng trong các lần gọi sau.
    def __init__(self, base, train, metadata, geo_weight=0.25, bandwidth_km=10.0):
        # Kiểm tra trọng số địa lý nằm trong [0, 1] và băng thông khoảng cách dương.
        if not 0 <= geo_weight <= 1 or bandwidth_km <= 0:
            # Dừng nhánh hiện tại và báo lỗi `ValueError('Invalid geographic weight or bandwidth')`.
            raise ValueError("Invalid geographic weight or bandwidth")
        # base thường là MF, chịu trách nhiệm tạo điểm sở thích ban đầu.
        self.base = base
        # Lưu `geo_weight` vào thuộc tính `geo_weight`.
        self.geo_weight = geo_weight
        # Lưu `bandwidth_km` vào thuộc tính `bandwidth_km`.
        self.bandwidth_km = bandwidth_km
        # Lưu tọa độ hợp lệ dưới dạng radian để tính Haversine.
        self.coords = {}
        # Duyệt kết quả của `items()` và nhận `item` (địa điểm), `row` (bản ghi) ở mỗi lượt.
        for item, row in metadata.items():
            # Thử thực hiện khối này để có thể xử lý các ngoại lệ ở nhánh bên dưới.
            try:
                # Lưu `(float(row['latitude']), float(row['longitude']))` vào `lat` (vĩ độ), `lon` (kinh độ).
                lat, lon = float(row['latitude']), float(row['longitude'])
                # Xét trường hợp `np.isfinite([lat, lon]).all() and -90 <= lat <= 90 and (-180 <= lon <= 180)` trước khi chạy nhánh này.
                if np.isfinite([lat, lon]).all() and -90 <= lat <= 90 and -180 <= lon <= 180:
                    # Lưu kết quả của `radians()` vào `self.coords[item]`.
                    self.coords[item] = np.radians([lat, lon])
            # Xử lý ngoại lệ `(KeyError, TypeError, ValueError)` trong khối thử.
            except (KeyError, TypeError, ValueError):
                # Bỏ qua phần còn lại của lượt này và chuyển sang lượt kế tiếp.
                continue
        # Lưu các business có tọa độ trong lịch sử từng user.
        self.history = defaultdict(set)
        # Duyệt `train` (huấn luyện) và nhận `row` (bản ghi) ở mỗi lượt.
        for row in train:
            # Xét trường hợp `str(row['business_id']) in self.coords` trước khi chạy nhánh này.
            if str(row['business_id']) in self.coords:
                # Thêm phần tử vào tập hợp trên `self.history[str(row['user_id'])]` với `str(row['business_id'])`.
                self.history[str(row['user_id'])].add(str(row['business_id']))

    # Xếp hạng các địa điểm ứng viên và lấy tối đa K kết quả.
    def recommend(self, user_id, top_k, allowed_business_ids=None):
        # Xét trường hợp `top_k < 1` trước khi chạy nhánh này.
        if top_k < 1:
            # Dừng nhánh hiện tại và báo lỗi `ValueError('top_k must be positive')`.
            raise ValueError('top_k must be positive')
        # Lấy toàn bộ ứng viên từ mô hình nền trước khi cộng tín hiệu địa lý.
        ranked = self.base.recommend(user_id, len(self.base.items), allowed_business_ids)
        # Xét trường hợp `not ranked or self.geo_weight == 0 or (not self.history[user_id])` trước khi chạy nhánh này.
        if not ranked or self.geo_weight == 0 or not self.history[user_id]:
            # Trả về `ranked[:top_k]` cho nơi gọi.
            return ranked[:top_k]
        # Lưu mảng NumPy từ `[self.coords[item] for item in sorted(self.history[user_id])]` vào `history` (lịch sử).
        history = np.array([self.coords[item] for item in sorted(self.history[user_id])])
        # Lưu mảng NumPy từ `[self.coords.get(item, [np.nan, np.nan]) for (item, _) in ranked]` vào `points`.
        points = np.array([self.coords.get(item, [np.nan, np.nan]) for item, _ in ranked])
        # Lưu mảng chứa toàn số 0 từ `len(ranked)` vào `geo` (điểm địa lý).
        geo = np.zeros(len(ranked))
        # Tính độ gần của từng ứng viên tới từng điểm trong lịch sử.
        for point in history:
            # Tính chênh lệch vĩ độ và kinh độ giữa ứng viên và một điểm trong lịch sử.
            delta = points - point
            # Tính thành phần góc của công thức Haversine từ tọa độ radian.
            a = np.sin(delta[:, 0] / 2)**2 + np.cos(points[:, 0]) * np.cos(point[0]) * np.sin(delta[:, 1] / 2)**2
            # Haversine trả khoảng cách km, bán kính Trái Đất là 6371.0088 km.
            distance = 6371.0088 * 2 * np.arcsin(np.sqrt(np.clip(a, 0, 1)))
            # Lấy trung bình tín hiệu gần xa trên lịch sử, với điểm giảm theo hàm mũ của khoảng cách.
            geo += np.nan_to_num(np.exp(-distance / self.bandwidth_km)) / len(history)
        # Chuẩn hóa điểm rating về 0-1 rồi trộn với điểm địa lý.
        scored = [(item, float((1 - self.geo_weight) * (rating - 1) / 4 + self.geo_weight * geo[i])) for i, (item, rating) in enumerate(ranked)]
        # Trả về `sorted(scored, key=lambda pair: (-pair[1], pair[0]))[:top_k]` cho nơi gọi.
        return sorted(scored, key=lambda pair: (-pair[1], pair[0]))[:top_k]
