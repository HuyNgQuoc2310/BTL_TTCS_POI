# Lấy `defaultdict` từ mô-đun `collections`.
from collections import defaultdict
# Lấy `mean` từ mô-đun `statistics`.
from statistics import mean
# Lấy `Protocol` từ mô-đun `typing`.
from typing import Protocol

# Lấy `ranking_metrics` từ mô-đun `src.poi_recommender.metrics`.
from src.poi_recommender.metrics import ranking_metrics


# Định nghĩa lớp `Recommender` cho bước xử lý bên dưới.
class Recommender(Protocol):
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
        ...


# Đo chất lượng danh sách gợi ý trên các đánh giá giữ lại.
def evaluate_ranking(
    # Khai báo hoặc truyền giá trị cho `model` (mô hình) trong biểu thức nhiều dòng.
    model: Recommender,
    # Các bản ghi đánh giá dùng để huấn luyện.
    train: list[dict[str, object]],
    # Khai báo hoặc truyền giá trị cho `test` (kiểm thử) trong biểu thức nhiều dòng.
    test: list[dict[str, object]],
    # Số gợi ý tối đa cần trả về.
    top_k: int,
    # Khai báo hoặc truyền giá trị cho `min_relevant_stars` trong biểu thức nhiều dòng.
    min_relevant_stars: float = 4.0,
    # Khai báo hoặc truyền giá trị cho `allowed_items_by_user` trong biểu thức nhiều dòng.
    allowed_items_by_user: dict[str, set[str]] | None = None,
) -> dict[str, float]:
    # Lưu bảng tra cứu có giá trị mặc định từ `set` vào `train_users`.
    train_users: dict[str, set[str]] = defaultdict(set)
    # Duyệt `train` (huấn luyện) và nhận `row` (bản ghi) ở mỗi lượt.
    for row in train:
        # Thêm phần tử vào tập hợp trên `train_users[str(row['user_id'])]` với `str(row['business_id'])`.
        train_users[str(row["user_id"])].add(str(row["business_id"]))

    # Lưu danh sách rỗng vào `metrics_by_user`.
    metrics_by_user: list[dict[str, float]] = []
    # Duyệt `test` (kiểm thử) và nhận `row` (bản ghi) ở mỗi lượt.
    for row in test:
        # Xét trường hợp `float(row['stars']) < min_relevant_stars` trước khi chạy nhánh này.
        if float(row["stars"]) < min_relevant_stars:
            # Bỏ qua phần còn lại của lượt này và chuyển sang lượt kế tiếp.
            continue
        # Lưu chuỗi từ `row['user_id']` vào `user_id`.
        user_id = str(row["user_id"])
        # Lưu `{str(row['business_id'])}` vào `relevant`.
        relevant = {str(row["business_id"])}
        # Lưu giá trị được chọn theo điều kiện trên dòng này vào `allowed_items`.
        allowed_items = (
            allowed_items_by_user.get(user_id)
            # Chỉ lấy các phần tử thỏa điều kiện lọc ở dòng này.
            if allowed_items_by_user is not None
            else None
        )
        # Lưu kết quả của `recommend()` vào `ranked`.
        ranked = model.recommend(user_id, top_k, allowed_items)
        # Lưu danh sách tạo bằng cách duyệt nguồn dữ liệu vào `recommendations`.
        recommendations = [business_id for business_id, _ in ranked]
        # Lưu danh sách tạo từ các phần tử thỏa điều kiện bên dưới vào `recommendations`.
        recommendations = [
            business_id
            # Duyệt nguồn để tạo các phần tử của biểu thức trên.
            for business_id in recommendations
            # Chỉ lấy các phần tử thỏa điều kiện lọc ở dòng này.
            if business_id not in train_users[user_id]
        ]
        # Thêm phần tử vào cuối danh sách trên `metrics_by_user` với `ranking_metrics(recommendations, relevant, top_k)`.
        metrics_by_user.append(ranking_metrics(recommendations, relevant, top_k))

    # Xử lý trường hợp `metrics_by_user` rỗng hoặc có giá trị sai.
    if not metrics_by_user:
        # Dừng nhánh hiện tại và báo lỗi với thông báo bên dưới.
        raise ValueError(
            "No relevant test interactions; lower the relevance threshold "
            "or increase the sample size."
        )
    # Trả về bảng tra cứu được tạo từ các cặp khóa và giá trị cho nơi gọi.
    return {
        # Khai báo hoặc truyền giá trị cho `metric` trong biểu thức nhiều dòng.
        metric: mean(row[metric] for row in metrics_by_user)
        # Duyệt nguồn để tạo các phần tử của biểu thức trên.
        for metric in metrics_by_user[0]
    }
