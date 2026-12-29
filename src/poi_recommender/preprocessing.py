# Lấy `Counter` từ mô-đun `collections`.
from collections import Counter


# Giữ các tương tác thỏa ngưỡng hoạt động của người dùng và địa điểm.
def filter_interactions(
    # Khai báo hoặc truyền giá trị cho `interactions` trong biểu thức nhiều dòng.
    interactions: list[dict[str, object]],
    # Khai báo hoặc truyền giá trị cho `min_user_interactions` trong biểu thức nhiều dòng.
    min_user_interactions: int,
    # Khai báo hoặc truyền giá trị cho `min_business_interactions` trong biểu thức nhiều dòng.
    min_business_interactions: int,
) -> list[dict[str, object]]:
    """Iteratively filter sparse users and businesses until both thresholds hold."""
    # Xét trường hợp `min_user_interactions < 1 or min_business_interactions < 1` trước khi chạy nhánh này.
    if min_user_interactions < 1 or min_business_interactions < 1:
        # Dừng nhánh hiện tại và báo lỗi `ValueError('Interaction thresholds must be positive')`.
        raise ValueError("Interaction thresholds must be positive")

    # Lưu `interactions` vào `filtered`.
    filtered = interactions
    # Lặp trong khi `filtered` còn đúng.
    while filtered:
        # Lưu bộ đếm từ `(str(row['user_id']) for row in filtered)` vào `user_counts`.
        user_counts = Counter(str(row["user_id"]) for row in filtered)
        # Lưu bộ đếm từ `(str(row['business_id']) for row in filtered)` vào `business_counts`.
        business_counts = Counter(str(row["business_id"]) for row in filtered)
        # Lưu danh sách tạo từ các phần tử thỏa điều kiện bên dưới vào `next_filtered`.
        next_filtered = [
            row
            # Duyệt nguồn để tạo các phần tử của biểu thức trên.
            for row in filtered
            # Chỉ lấy các phần tử thỏa điều kiện lọc ở dòng này.
            if user_counts[str(row["user_id"])] >= min_user_interactions
            and business_counts[str(row["business_id"])] >= min_business_interactions
        ]
        # Xét trường hợp `len(next_filtered) == len(filtered)` trước khi chạy nhánh này.
        if len(next_filtered) == len(filtered):
            # Thoát vòng lặp hiện tại vì đã gặp điều kiện dừng.
            break
        # Lưu `next_filtered` vào `filtered`.
        filtered = next_filtered
    # Trả về `filtered` cho nơi gọi.
    return filtered
