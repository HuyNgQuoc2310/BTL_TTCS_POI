# Lấy `defaultdict` từ mô-đun `collections`.
from collections import defaultdict


# Chia lịch sử từng người theo thời gian để đánh giá dự đoán tương lai.
def split_by_user_time(
    # Khai báo hoặc truyền giá trị cho `interactions` trong biểu thức nhiều dòng.
    interactions: list[dict[str, object]],
) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    """Hold out each user's latest interaction for testing."""
    # Lưu bảng tra cứu có giá trị mặc định từ `list` vào `by_user`.
    by_user: dict[str, list[dict[str, object]]] = defaultdict(list)
    # Duyệt `interactions` và nhận `row` (bản ghi) ở mỗi lượt.
    for row in interactions:
        # Thêm phần tử vào cuối danh sách trên `by_user[str(row['user_id'])]` với `row`.
        by_user[str(row["user_id"])].append(row)

    # Lưu danh sách rỗng vào `train` (huấn luyện).
    train: list[dict[str, object]] = []
    # Lưu danh sách rỗng vào `test` (kiểm thử).
    test: list[dict[str, object]] = []
    # Duyệt kết quả của `values()` và nhận `user_rows` ở mỗi lượt.
    for user_rows in by_user.values():
        # Lưu danh sách đã sắp xếp từ `user_rows` vào `ordered`.
        ordered = sorted(user_rows, key=lambda row: str(row["date"]))
        # Xét trường hợp `len(ordered) < 2` trước khi chạy nhánh này.
        if len(ordered) < 2:
            # Bổ sung nhiều phần tử vào danh sách trên `train` với `ordered`.
            train.extend(ordered)
            # Bỏ qua phần còn lại của lượt này và chuyển sang lượt kế tiếp.
            continue
        # Bổ sung nhiều phần tử vào danh sách trên `train` với `ordered[:-1]`.
        train.extend(ordered[:-1])
        # Thêm phần tử vào cuối danh sách trên `test` với `ordered[-1]`.
        test.append(ordered[-1])
    # Trả về `(train, test)` cho nơi gọi.
    return train, test
