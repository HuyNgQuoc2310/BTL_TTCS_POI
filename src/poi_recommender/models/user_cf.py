# Lấy `defaultdict` từ mô-đun `collections`.
from collections import defaultdict
# Lấy `Counter` từ mô-đun `collections`.
from collections import Counter
# Lấy `sqrt` từ mô-đun `math`.
from math import sqrt


# Gợi ý từ những người có lịch sử đánh giá tương tự.
class UserBasedCFRecommender:
    """Lọc cộng tác theo user, dùng cosine similarity giữa lịch sử rating."""

    # Khởi tạo dữ liệu và cấu hình mà đối tượng dùng trong các lần gọi sau.
    def __init__(
        self,
        # Các bản ghi đánh giá dùng để huấn luyện.
        train: list[dict[str, object]],
        # Số láng giềng giữ lại để dự đoán.
        neighbors: int = 30,
        # Số láng giềng tối đa cần tính độ tương đồng.
        max_candidate_neighbors: int = 200,
        # Mức giảm trọng số cho cặp người dùng có ít địa điểm chung.
        overlap_shrinkage: float = 2.0,
    ) -> None:
        # Lưu `neighbors` (láng giềng) vào thuộc tính `neighbors` (láng giềng).
        self.neighbors = neighbors
        # Lưu `max_candidate_neighbors` vào thuộc tính `max_candidate_neighbors`.
        self.max_candidate_neighbors = max_candidate_neighbors
        # Lưu `overlap_shrinkage` vào thuộc tính `overlap_shrinkage`.
        self.overlap_shrinkage = overlap_shrinkage
        # ratings[user][business] = số sao user đã cho business.
        self.ratings: dict[str, dict[str, float]] = defaultdict(dict)
        # item_users[business][user] giúp tìm nhanh user có business chung.
        self.item_users: dict[str, dict[str, float]] = defaultdict(dict)
        # Lưu bảng tra cứu rỗng vào thuộc tính `user_means`.
        self.user_means: dict[str, float] = {}
        # Lưu bảng tra cứu rỗng vào thuộc tính `item_means`.
        self.item_means: dict[str, float] = {}
        # Lưu bảng tra cứu rỗng vào thuộc tính `neighbor_cache`.
        self.neighbor_cache: dict[str, list[tuple[str, float]]] = {}
        # Chuyển từng dòng review thành hai hướng tra cứu user và business.
        for row in train:
            # Lưu chuỗi từ `row['user_id']` vào `user_id`.
            user_id = str(row["user_id"])
            # Lưu chuỗi từ `row['business_id']` vào `business_id`.
            business_id = str(row["business_id"])
            # Lưu số thực từ `row['stars']` vào `rating` (đánh giá).
            rating = float(row["stars"])
            # Lưu `rating` (đánh giá) vào `self.ratings[user_id][business_id]`.
            self.ratings[user_id][business_id] = rating
            # Lưu `rating` (đánh giá) vào `self.item_users[business_id][user_id]`.
            self.item_users[business_id][user_id] = rating

        # Tính rating trung bình của từng user để hiệu chỉnh dự đoán.
        for user_id, ratings in self.ratings.items():
            # Lưu `sum(ratings.values()) / len(ratings)` vào `self.user_means[user_id]`.
            self.user_means[user_id] = sum(ratings.values()) / len(ratings)
        # Duyệt kết quả của `items()` và nhận `business_id`, `users` (người dùng) ở mỗi lượt.
        for business_id, users in self.item_users.items():
            # Lưu `sum(users.values()) / len(users)` vào `self.item_means[business_id]`.
            self.item_means[business_id] = sum(users.values()) / len(users)

    # Chọn và tính độ tương đồng của những người có địa điểm đồng đánh giá.
    def _neighbors_for(self, user_id: str) -> list[tuple[str, float]]:
        # Xét trường hợp `user_id in self.neighbor_cache` trước khi chạy nhánh này.
        if user_id in self.neighbor_cache:
            # Trả về `self.neighbor_cache[user_id]` cho nơi gọi.
            return self.neighbor_cache[user_id]
        # Lịch sử rating của user cần đề xuất.
        target = self.ratings.get(user_id, {})
        # Lưu bộ đếm vào `overlap_counts`.
        overlap_counts: Counter[str] = Counter()
        # Đếm số business chung với từng user khác.
        for business_id in target:
            # Duyệt `self.item_users[business_id]` và nhận `other_id` ở mỗi lượt.
            for other_id in self.item_users[business_id]:
                # Xét trường hợp `other_id != user_id` trước khi chạy nhánh này.
                if other_id != user_id:
                    # Cộng thêm `1` vào `overlap_counts[other_id]`.
                    overlap_counts[other_id] += 1

        # Chỉ giữ tối đa 200 ứng viên có overlap lớn nhất để giảm chi phí.
        possible_neighbors = [
            other_id
            # Duyệt nguồn để tạo các phần tử của biểu thức trên.
            for other_id, _ in overlap_counts.most_common(
                self.max_candidate_neighbors
            )
        ]
        # Lưu danh sách rỗng vào `similarities`.
        similarities: list[tuple[str, float]] = []
        # Duyệt `possible_neighbors` và nhận `other_id` ở mỗi lượt.
        for other_id in possible_neighbors:
            # Lưu `self.ratings[other_id]` vào `other_ratings`.
            other_ratings = self.ratings[other_id]
            # Cosine chỉ được tính trên những business cả hai cùng review.
            shared_items = target.keys() & other_ratings.keys()
            # Xử lý trường hợp `shared_items` rỗng hoặc có giá trị sai.
            if not shared_items:
                # Bỏ qua phần còn lại của lượt này và chuyển sang lượt kế tiếp.
                continue
            # Tính tích vô hướng của hai dãy điểm trên các địa điểm được cả hai đánh giá.
            numerator = sum(target[item] * other_ratings[item] for item in shared_items)
            # Tính độ dài vector điểm của người dùng cần gợi ý.
            left_norm = sqrt(sum(target[item] ** 2 for item in shared_items))
            # Tính độ dài vector điểm của láng giềng đang xét.
            right_norm = sqrt(
                # Cộng bình phương các điểm của láng giềng trên cùng tập địa điểm.
                sum(other_ratings[item] ** 2 for item in shared_items)
            )
            # Nhân hai độ dài để làm mẫu số của độ tương đồng cosine.
            denominator = left_norm * right_norm
            # Chuẩn hóa tích vô hướng thành độ tương đồng cosine và dùng 0 khi mẫu số bằng 0.
            cosine = numerator / denominator if denominator else 0.0
            # Lưu số phần tử từ `shared_items` vào `overlap`.
            overlap = len(shared_items)
            # Shrinkage giảm độ tin cậy khi số điểm chung quá ít.
            similarity = cosine * overlap / (overlap + self.overlap_shrinkage)
            # Xét trường hợp `similarity > 0` trước khi chạy nhánh này.
            if similarity > 0:
                # Thêm phần tử vào cuối danh sách trên `similarities` với `(other_id, similarity)`.
                similarities.append((other_id, similarity))
        # Sắp xếp tại chỗ trên `similarities`.
        similarities.sort(key=lambda pair: (-pair[1], pair[0]))
        # Lưu `similarities[:self.neighbors]` vào `result`.
        result = similarities[: self.neighbors]
        # Lưu `result` vào `self.neighbor_cache[user_id]`.
        self.neighbor_cache[user_id] = result
        # Trả về `result` cho nơi gọi.
        return result

    # Xếp hạng các địa điểm ứng viên và lấy tối đa K kết quả.
    def recommend(
        self,
        # Mã Yelp của người dùng cần gợi ý.
        user_id: str,
        # Số gợi ý tối đa cần trả về.
        top_k: int,
        # Tập mã địa điểm được xét, hoặc None để dùng toàn bộ danh mục.
        allowed_business_ids: set[str] | None = None,
    ) -> list[tuple[str, float]]:
        # Xét trường hợp `top_k < 1` trước khi chạy nhánh này.
        if top_k < 1:
            # Dừng nhánh hiện tại và báo lỗi `ValueError('top_k must be positive')`.
            raise ValueError("top_k must be positive")
        # Lấy rating của user hiện tại và điểm trung bình của user.
        user_ratings = self.ratings.get(user_id, {})
        # Lưu giá trị tra cứu hoặc giá trị mặc định từ `user_id` vào `user_mean`.
        user_mean = self.user_means.get(user_id, 0.0)
        # Lưu kết quả của `_neighbors_for()` vào `neighbors` (láng giềng).
        neighbors = self._neighbors_for(user_id)
        # Lưu bảng tra cứu có giá trị mặc định từ `float` vào `totals`.
        totals: dict[str, float] = defaultdict(float)
        # Lưu bảng tra cứu có giá trị mặc định từ `float` vào `weights` (trọng số).
        weights: dict[str, float] = defaultdict(float)

        # Mỗi hàng xóm đóng góp phần lệch rating so với trung bình của họ.
        for neighbor_id, similarity in neighbors:
            # Lưu `self.user_means[neighbor_id]` vào `neighbor_mean`.
            neighbor_mean = self.user_means[neighbor_id]
            # Duyệt kết quả của `items()` và nhận `business_id`, `rating` (đánh giá) ở mỗi lượt.
            for business_id, rating in self.ratings[neighbor_id].items():
                # Xét trường hợp `business_id in user_ratings` trước khi chạy nhánh này.
                if business_id in user_ratings:
                    # Bỏ qua phần còn lại của lượt này và chuyển sang lượt kế tiếp.
                    continue
                # Xét trường hợp `allowed_business_ids is not None and business_id not in allowed_business_ids` trước khi chạy nhánh này.
                if (
                    allowed_business_ids is not None
                    and business_id not in allowed_business_ids
                ):
                    # Bỏ qua phần còn lại của lượt này và chuyển sang lượt kế tiếp.
                    continue
                # Cộng độ lệch điểm của láng giềng sau khi nhân với độ tương đồng.
                totals[business_id] += similarity * (rating - neighbor_mean)
                # Cộng trọng số để sau đó tính trung bình có trọng số.
                weights[business_id] += similarity

        # Cộng phần hiệu chỉnh vào trung bình của user hiện tại.
        scored = [
            (
                business_id,
                # Lấy trung bình của người dùng làm điểm nền và cộng độ lệch trung bình từ láng giềng.
                user_mean + totals[business_id] / weights[business_id],
            )
            # Duyệt nguồn để tạo các phần tử của biểu thức trên.
            for business_id in totals
            # Giữ địa điểm có ít nhất một đóng góp với trọng số dương.
            if weights[business_id] > 0
        ]
        # Sắp xếp tại chỗ trên `scored`.
        scored.sort(key=lambda item: (-item[1], item[0]))
        # Trả tối đa K địa điểm đứng đầu bảng xếp hạng.
        return scored[:top_k]
