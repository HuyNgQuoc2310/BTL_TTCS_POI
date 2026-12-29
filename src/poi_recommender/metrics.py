# Nạp `math` để dùng trong tệp này.
import math


# Tính Precision, Recall và NDCG ở K vị trí đầu.
def ranking_metrics(
    # Khai báo hoặc truyền giá trị cho `recommendations` trong biểu thức nhiều dòng.
    recommendations: list[str], relevant_items: set[str], k: int
) -> dict[str, float]:
    # Xét trường hợp `k < 1` trước khi chạy nhánh này.
    if k < 1:
        # Dừng nhánh hiện tại và báo lỗi `ValueError('k must be positive')`.
        raise ValueError("k must be positive")

    # Chỉ đánh giá K vị trí đầu tiên của danh sách.
    top_k = recommendations[:k]
    # Đếm số item đúng xuất hiện trong Top-K.
    hits = sum(item in relevant_items for item in top_k)
    # Tính Precision@K bằng số gợi ý đúng chia cho K.
    precision = hits / k
    # Tính Recall@K trên toàn bộ địa điểm đúng và dùng 0 nếu tập này rỗng.
    recall = hits / len(relevant_items) if relevant_items else 0.0

    # Item đúng càng đứng gần đầu thì DCG càng cao.
    dcg = sum(
        # Giảm phần đóng góp theo logarit khi địa điểm đúng đứng xa đầu danh sách.
        1 / math.log2(rank + 1)
        # Duyệt nguồn để tạo các phần tử của biểu thức trên.
        for rank, item in enumerate(top_k, start=1)
        # Chỉ lấy các phần tử thỏa điều kiện lọc ở dòng này.
        if item in relevant_items
    )
    # Giới hạn số kết quả đúng của bảng xếp hạng lý tưởng ở K.
    ideal_hits = min(len(relevant_items), k)
    # Tính DCG lý tưởng khi tất cả địa điểm đúng đứng đầu danh sách.
    idcg = sum(1 / math.log2(rank + 1) for rank in range(1, ideal_hits + 1))
    # Trả về bảng tra cứu theo các khóa liệt kê bên dưới cho nơi gọi.
    return {
        f"precision_at_{k}": precision,
        f"recall_at_{k}": recall,
        f"ndcg_at_{k}": dcg / idcg if idcg else 0.0,
    }
