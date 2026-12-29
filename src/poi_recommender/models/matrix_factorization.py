# Nạp `numpy` với tên `np` để dùng trong tệp này.
import numpy as np


# Dự đoán điểm bằng vector ẩn và độ lệch của người dùng, địa điểm.
class MatrixFactorizationRecommender:
    """MF có bias, huấn luyện bằng SGD.

    User và business được biểu diễn bằng vector ẩn. Tích vô hướng hai vector
    biểu thị mức phù hợp giữa user và business.
    """

    # Khởi tạo dữ liệu và cấu hình mà đối tượng dùng trong các lần gọi sau.
    def __init__(
        self,
        # Các bản ghi đánh giá dùng để huấn luyện.
        train: list[dict[str, object]],
        # Số chiều của mỗi vector ẩn.
        factors: int = 20,
        # Số lần duyệt qua tập huấn luyện.
        epochs: int = 15,
        # Bước cập nhật trọng số trong mỗi lượt SGD.
        learning_rate: float = 0.01,
        # Hệ số L2 kiểm soát độ lớn của trọng số.
        regularization: float = 0.05,
        # Giá trị khởi tạo ngẫu nhiên để có thể lặp lại kết quả.
        random_seed: int = 42,
    ) -> None:
        # Xử lý trường hợp `train` (huấn luyện) rỗng hoặc có giá trị sai.
        if not train:
            # Dừng nhánh hiện tại và báo lỗi `ValueError('Training data cannot be empty')`.
            raise ValueError("Training data cannot be empty")
        # Lưu dữ liệu và các siêu tham số huấn luyện.
        self.train = train
        # Lưu `factors` (đặc trưng ẩn) vào thuộc tính `factors` (đặc trưng ẩn).
        self.factors = factors
        # Lưu `epochs` (số vòng học) vào thuộc tính `epochs` (số vòng học).
        self.epochs = epochs
        # Lưu `learning_rate` vào thuộc tính `learning_rate`.
        self.learning_rate = learning_rate
        # Lưu `regularization` vào thuộc tính `regularization`.
        self.regularization = regularization
        # Lưu `random_seed` vào thuộc tính `random_seed`.
        self.random_seed = random_seed
        # Lập danh sách ID và ánh xạ ID chuỗi sang vị trí trong mảng NumPy.
        self.users = sorted({str(row["user_id"]) for row in train})
        # Lấy các mã địa điểm duy nhất rồi sắp xếp để tạo chỉ số ổn định.
        self.items = sorted({str(row["business_id"]) for row in train})
        # Ánh xạ mỗi mã người dùng tới hàng tương ứng trong ma trận người dùng.
        self.user_index = {user_id: index for index, user_id in enumerate(self.users)}
        # Ánh xạ mỗi mã địa điểm tới hàng tương ứng trong ma trận địa điểm.
        self.item_index = {item_id: index for index, item_id in enumerate(self.items)}
        # Ghi nhận business user đã xem để loại khỏi recommendation.
        self.user_items: dict[str, set[str]] = {}
        # Duyệt `train` (huấn luyện) và nhận `row` (bản ghi) ở mỗi lượt.
        for row in train:
            # Thêm phần tử vào tập hợp trên `self.user_items.setdefault(str(row['user_id']), set())` với `str(row['business_id'])`.
            self.user_items.setdefault(str(row["user_id"]), set()).add(
                str(row["business_id"])
            )
        # Rating trung bình làm mức điểm nền cho mọi dự đoán.
        self.global_mean = sum(float(row["stars"]) for row in train) / len(train)
        # Huấn luyện ngay sau khi đã chuẩn bị chỉ số và lịch sử.
        self._fit()

    # Học độ lệch và các vector ẩn từ điểm đánh giá đã biết.
    def _fit(self) -> None:
        # Seed giúp kết quả có thể tái lập giữa các lần chạy.
        rng = np.random.default_rng(self.random_seed)
        # Khởi tạo vector user/business nhỏ ngẫu nhiên.
        user_factors = rng.normal(0.0, 0.1, (len(self.users), self.factors))
        # Khởi tạo một vector ẩn ngẫu nhiên cho mỗi địa điểm.
        item_factors = rng.normal(0.0, 0.1, (len(self.items), self.factors))
        # Lưu mảng chứa toàn số 0 từ `len(self.users)` vào `user_bias`.
        user_bias = np.zeros(len(self.users))
        # Lưu mảng chứa toàn số 0 từ `len(self.items)` vào `item_bias`.
        item_bias = np.zeros(len(self.items))
        # Lưu mảng NumPy từ `[self.user_index[str(row['user_id'])] for row in self.train]` vào `user_indices`.
        user_indices = np.array(
            [self.user_index[str(row["user_id"])] for row in self.train]
        )
        # Lưu mảng NumPy từ `[self.item_index[str(row['business_id'])] for row in self.train]` vào `item_indices`.
        item_indices = np.array(
            [self.item_index[str(row["business_id"])] for row in self.train]
        )
        # Lưu mảng NumPy từ `[float(row['stars']) for row in self.train]` vào `ratings` (điểm đánh giá).
        ratings = np.array([float(row["stars"]) for row in self.train])
        # Lưu kết quả của `arange()` vào `order` (thứ tự duyệt).
        order = np.arange(len(self.train))

        # Mỗi epoch đi qua toàn bộ review một lần.
        for _ in range(self.epochs):
            # Xáo trộn thứ tự tại chỗ trên `rng` với `order`.
            rng.shuffle(order)
            # Duyệt `order` (thứ tự duyệt) và nhận `sample_index` ở mỗi lượt.
            for sample_index in order:
                # Lưu `user_indices[sample_index]` vào `user_idx`.
                user_idx = user_indices[sample_index]
                # Lưu `item_indices[sample_index]` vào `item_idx`.
                item_idx = item_indices[sample_index]
                # Giữ bản sao vector người dùng trước khi SGD cập nhật cả hai vector.
                user_vector = user_factors[user_idx].copy()
                # Giữ bản sao vector địa điểm để dùng giá trị cũ trong cả hai phép cập nhật.
                item_vector = item_factors[item_idx].copy()
                # Công thức dự đoán rating cho một review.
                prediction = (
                    # Bắt đầu từ điểm trung bình toàn bộ đánh giá huấn luyện.
                    self.global_mean
                    # Cộng độ lệch riêng của người dùng.
                    + user_bias[user_idx]
                    # Cộng độ lệch riêng của địa điểm.
                    + item_bias[item_idx]
                    # Cộng tích vô hướng để tính mức phù hợp giữa hai vector ẩn.
                    + float(user_vector @ item_vector)
                )
                # Sai số dương nghĩa là mô hình dự đoán thấp hơn rating thật.
                error = ratings[sample_index] - prediction
                # Cập nhật bias user và business theo SGD + L2.
                user_bias[user_idx] += self.learning_rate * (
                    # Dùng sai số làm hướng cập nhật và L2 để hạn chế độ lệch quá lớn.
                    error - self.regularization * user_bias[user_idx]
                )
                # Cộng thêm `self.learning_rate * (error - self.regularization * item_bias[item_idx])` vào `item_bias[item_idx]`.
                item_bias[item_idx] += self.learning_rate * (
                    # Tính hướng cập nhật độ lệch địa điểm có điều chuẩn L2.
                    error - self.regularization * item_bias[item_idx]
                )
                # Cập nhật vector user và business để giảm sai số.
                user_factors[user_idx] += self.learning_rate * (
                    # Tính hướng cập nhật vector người dùng từ sai số và vector địa điểm cũ.
                    error * item_vector - self.regularization * user_vector
                )
                # Cộng thêm `self.learning_rate * (error * user_vector - self.regularization * item_vector)` vào `item_factors[item_idx]`.
                item_factors[item_idx] += self.learning_rate * (
                    # Tính hướng cập nhật vector địa điểm từ sai số và vector người dùng cũ.
                    error * user_vector - self.regularization * item_vector
                )

        # Lưu `user_factors` vào thuộc tính `user_factors`.
        self.user_factors = user_factors
        # Lưu `item_factors` vào thuộc tính `item_factors`.
        self.item_factors = item_factors
        # Lưu `user_bias` vào thuộc tính `user_bias`.
        self.user_bias = user_bias
        # Lưu `item_bias` vào thuộc tính `item_bias`.
        self.item_bias = item_bias

    # Dự đoán điểm cho một cặp người dùng và địa điểm.
    def predict(self, user_id: str, business_id: str) -> float:
        # Lưu giá trị tra cứu hoặc giá trị mặc định từ `user_id` vào `user_idx`.
        user_idx = self.user_index.get(user_id)
        # Lưu giá trị tra cứu hoặc giá trị mặc định từ `business_id` vào `item_idx`.
        item_idx = self.item_index.get(business_id)
        # Kiểm tra cặp dự đoán có người dùng hoặc địa điểm chưa xuất hiện lúc huấn luyện hay không.
        if user_idx is None or item_idx is None:
            # Trả về `self.global_mean` cho nơi gọi.
            return self.global_mean
        # Dự đoán sau huấn luyện. User/business mới dùng global_mean.
        prediction = (
            # Bắt đầu từ điểm trung bình toàn bộ đánh giá huấn luyện.
            self.global_mean
            # Cộng độ lệch của người dùng hiện tại.
            + self.user_bias[user_idx]
            # Cộng độ lệch của địa điểm đang dự đoán.
            + self.item_bias[item_idx]
            # Cộng độ phù hợp đo bằng tích vô hướng của hai vector đã học.
            + float(self.user_factors[user_idx] @ self.item_factors[item_idx])
        )
        # Giới hạn điểm dự đoán về thang 1–5 sao.
        return float(np.clip(prediction, 1.0, 5.0))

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
        # Lưu giá trị tra cứu hoặc giá trị mặc định từ `user_id` vào `user_idx`.
        user_idx = self.user_index.get(user_id)
        # Xét trường hợp `user_idx is None` trước khi chạy nhánh này.
        if user_idx is None:
            # Trả về danh sách rỗng cho nơi gọi.
            return []
        # Tính điểm cho toàn bộ business ứng viên cùng lúc bằng NumPy.
        scores = (
            # Bắt đầu từ điểm trung bình toàn bộ đánh giá huấn luyện.
            self.global_mean
            # Cộng độ lệch của người dùng hiện tại.
            + self.user_bias[user_idx]
            # Cộng độ lệch của từng địa điểm vào mảng điểm.
            + self.item_bias
            # Tính mức phù hợp với mọi địa điểm bằng một phép nhân ma trận.
            + self.item_factors @ self.user_factors[user_idx]
        )
        # Không đề xuất lại các business user đã review.
        already_rated = self.user_items.get(user_id, set())
        # Xét trường hợp `allowed_business_ids is None` trước khi chạy nhánh này.
        if allowed_business_ids is None:
            # Lưu kết quả của `arange()` vào `candidate_indices`.
            candidate_indices = np.arange(len(self.items))
        # Chạy nhánh còn lại của khối điều khiển.
        else:
            # Lưu kết quả của `fromiter()` vào `candidate_indices`.
            candidate_indices = np.fromiter(
                (
                    self.item_index[business_id]
                    # Duyệt nguồn để tạo các phần tử của biểu thức trên.
                    for business_id in allowed_business_ids
                    # Chỉ lấy các phần tử thỏa điều kiện lọc ở dòng này.
                    if business_id in self.item_index
                ),
                # Quy định kiểu phần tử cho mảng NumPy.
                dtype=int,
            )
        # Xét trường hợp `candidate_indices.size == 0` trước khi chạy nhánh này.
        if candidate_indices.size == 0:
            # Trả về danh sách rỗng cho nơi gọi.
            return []
        # Lưu mảng NumPy từ `[index for index in candidate_indices if self.items[index] not in already_rated]` vào `unseen_indices`.
        unseen_indices = np.array(
            [
                index
                # Duyệt nguồn để tạo các phần tử của biểu thức trên.
                for index in candidate_indices
                # Chỉ lấy các phần tử thỏa điều kiện lọc ở dòng này.
                if self.items[index] not in already_rated
            ],
            # Quy định kiểu phần tử cho mảng NumPy.
            dtype=int,
        )
        # Xét trường hợp `unseen_indices.size == 0` trước khi chạy nhánh này.
        if unseen_indices.size == 0:
            # Trả về danh sách rỗng cho nơi gọi.
            return []
        # Lưu `scores[unseen_indices]` vào `candidate_scores`.
        candidate_scores = scores[unseen_indices]
        # Giới hạn số gợi ý theo số địa điểm chưa đánh giá thực tế còn lại.
        take = min(top_k, len(unseen_indices))
        # Chọn các vị trí có điểm cao nhất bằng phân hoạch mảng trước khi sắp xếp.
        top_positions = np.argpartition(candidate_scores, -take)[-take:]
        # Lưu danh sách đã sắp xếp từ `unseen_indices[top_positions]` vào `ranked_indices`.
        ranked_indices = sorted(
            unseen_indices[top_positions],
            # Xếp điểm cao trước và dùng mã địa điểm để phân thứ tự khi điểm bằng nhau.
            key=lambda index: (-float(scores[index]), self.items[index]),
        )
        # Trả về danh sách tạo bằng cách duyệt nguồn dữ liệu cho nơi gọi.
        return [
            (self.items[index], float(np.clip(scores[index], 1.0, 5.0)))
            # Duyệt nguồn để tạo các phần tử của biểu thức trên.
            for index in ranked_indices
        ]
