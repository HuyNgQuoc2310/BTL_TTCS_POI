# Lấy `Counter` từ mô-đun `collections`.
from collections import Counter


# Xếp hạng địa điểm theo số lượt xuất hiện trong tập huấn luyện.
class PopularityRecommender:
    """Rank businesses by the number of training reviews.

    Đây là mô hình baseline: không học sở thích riêng của từng user.
    Nó chỉ giả định nơi có nhiều review thì có khả năng được quan tâm hơn.
    """

    # Khởi tạo dữ liệu và cấu hình mà đối tượng dùng trong các lần gọi sau.
    def __init__(self, train: list[dict[str, object]]) -> None:
        # Lưu tập tương tác dùng để đếm độ phổ biến.
        self.train = train
        # Counter đếm số lần mỗi business xuất hiện trong review.
        self.popularity = Counter(str(row["business_id"]) for row in train)
        # Sắp xếp giảm dần theo số review. business_id dùng để phá hòa.
        self.ranked_items = sorted(
            self.popularity.items(), key=lambda pair: (-pair[1], pair[0])
        )
        # Lưu các business user đã review để không đề xuất lại.
        self.user_items: dict[str, set[str]] = {}
        # Duyệt `train` (huấn luyện) và nhận `row` (bản ghi) ở mỗi lượt.
        for row in train:
            # Thêm phần tử vào tập hợp trên `self.user_items.setdefault(str(row['user_id']), set())` với `str(row['business_id'])`.
            self.user_items.setdefault(str(row["user_id"]), set()).add(
                str(row["business_id"])
            )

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
        # Nếu user chưa có lịch sử thì dùng tập rỗng.
        already_rated = self.user_items.get(user_id, set())
        # Lưu danh sách rỗng vào `recommendations`.
        recommendations: list[tuple[str, float]] = []
        # Duyệt từ business phổ biến nhất xuống dưới.
        for business_id, count in self.ranked_items:
            # Xét trường hợp `business_id in already_rated` trước khi chạy nhánh này.
            if business_id in already_rated:
                # Bỏ qua phần còn lại của lượt này và chuyển sang lượt kế tiếp.
                continue
            # Xét trường hợp `allowed_business_ids is not None and business_id not in allowed_business_ids` trước khi chạy nhánh này.
            if (
                allowed_business_ids is not None
                and business_id not in allowed_business_ids
            ):
                # Bỏ qua phần còn lại của lượt này và chuyển sang lượt kế tiếp.
                continue
            # Điểm trả về chính là số review, đổi sang float để thống nhất API.
            recommendations.append((business_id, float(count)))
            # Xét trường hợp `len(recommendations) == top_k` trước khi chạy nhánh này.
            if len(recommendations) == top_k:
                # Thoát vòng lặp hiện tại vì đã gặp điều kiện dừng.
                break
        # Trả về `recommendations` cho nơi gọi.
        return recommendations
