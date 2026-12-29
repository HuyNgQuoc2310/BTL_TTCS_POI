# Nạp `json` để dùng trong tệp này.
import json
# Lấy `Iterator` từ mô-đun `collections.abc`.
from collections.abc import Iterator
# Lấy `Path` từ mô-đun `pathlib`.
from pathlib import Path
# Nạp `random` để dùng trong tệp này.
import random
# Lấy `Any` từ mô-đun `typing`.
from typing import Any


# Đọc từng bản ghi JSONL để tránh đưa cả tệp vào bộ nhớ.
def iter_jsonl(path: Path, max_records: int | None = None) -> Iterator[dict[str, Any]]:
    """Yield JSON objects from a JSON Lines file without loading it all into memory."""
    # Xét trường hợp `max_records is not None and max_records < 1` trước khi chạy nhánh này.
    if max_records is not None and max_records < 1:
        # Dừng nhánh hiện tại và báo lỗi `ValueError('max_records must be positive or None')`.
        raise ValueError("max_records must be positive or None")

    # Dùng `path.open('r', encoding='utf-8')` trong khối rồi tự động kết thúc ngữ cảnh.
    with path.open("r", encoding="utf-8") as file:
        # Duyệt kết quả của `enumerate()` và nhận `index`, `line` ở mỗi lượt.
        for index, line in enumerate(file):
            # Xét trường hợp `max_records is not None and index >= max_records` trước khi chạy nhánh này.
            if max_records is not None and index >= max_records:
                # Thoát vòng lặp hiện tại vì đã gặp điều kiện dừng.
                break
            # Thử thực hiện khối này để có thể xử lý các ngoại lệ ở nhánh bên dưới.
            try:
                # Lưu dữ liệu đọc từ chuỗi JSON từ `line` vào `record`.
                record = json.loads(line)
            # Xử lý ngoại lệ `json.JSONDecodeError` trong khối thử.
            except json.JSONDecodeError as error:
                # Dừng nhánh hiện tại và báo lỗi `ValueError(f'Invalid JSON at {path}, line {index + 1}')`.
                raise ValueError(f"Invalid JSON at {path}, line {index + 1}") from error
            # Xử lý trường hợp kết quả của `isinstance()` rỗng hoặc có giá trị sai.
            if not isinstance(record, dict):
                # Dừng nhánh hiện tại và báo lỗi `ValueError(f'Expected a JSON object at {path}, line {index + 1}')`.
                raise ValueError(f"Expected a JSON object at {path}, line {index + 1}")
            # Phát từng giá trị `record` để bên gọi có thể đọc dần.
            yield record


# Chuẩn hóa các trường cần dùng của một đánh giá Yelp.
def _review_from_record(record: dict[str, Any]) -> dict[str, Any] | None:
    # Thử thực hiện khối này để có thể xử lý các ngoại lệ ở nhánh bên dưới.
    try:
        # Lưu số thực từ `record['stars']` vào `stars`.
        stars = float(record["stars"])
        # Lưu chuỗi từ `record['user_id']` vào `user_id`.
        user_id = str(record["user_id"])
        # Lưu chuỗi từ `record['business_id']` vào `business_id`.
        business_id = str(record["business_id"])
        # Lưu chuỗi từ `record['date']` vào `date`.
        date = str(record["date"])
    # Xử lý ngoại lệ `(KeyError, TypeError, ValueError)` trong khối thử.
    except (KeyError, TypeError, ValueError):
        # Trả về `None` cho nơi gọi.
        return None
    # Xét trường hợp `not user_id or not business_id or (not 1 <= stars <= 5)` trước khi chạy nhánh này.
    if not user_id or not business_id or not 1 <= stars <= 5:
        # Trả về `None` cho nơi gọi.
        return None
    # Trả về bảng tra cứu theo các khóa liệt kê bên dưới cho nơi gọi.
    return {
        # Ghi trường `user_id` vào bảng dữ liệu.
        "user_id": user_id,
        # Ghi trường `business_id` vào bảng dữ liệu.
        "business_id": business_id,
        # Ghi trường `stars` vào bảng dữ liệu.
        "stars": stars,
        # Ghi trường `date` vào bảng dữ liệu.
        "date": date,
    }


# Đọc đánh giá và lấy mẫu theo cấu hình thực nghiệm.
def load_reviews(
    # Khai báo hoặc truyền giá trị cho `path` (đường dẫn) trong biểu thức nhiều dòng.
    path: Path,
    # Khai báo hoặc truyền giá trị cho `max_records` trong biểu thức nhiều dòng.
    max_records: int,
    # Khai báo hoặc truyền giá trị cho `sampling` trong biểu thức nhiều dòng.
    sampling: str = "reservoir",
    # Giá trị khởi tạo ngẫu nhiên để có thể lặp lại kết quả.
    random_seed: int = 42,
) -> list[dict[str, Any]]:
    # Xét trường hợp `sampling not in {'first', 'reservoir'}` trước khi chạy nhánh này.
    if sampling not in {"first", "reservoir"}:
        # Dừng nhánh hiện tại và báo lỗi `ValueError("sampling must be 'first' or 'reservoir'")`.
        raise ValueError("sampling must be 'first' or 'reservoir'")
    # Xét trường hợp `max_records < 1` trước khi chạy nhánh này.
    if max_records < 1:
        # Dừng nhánh hiện tại và báo lỗi `ValueError('max_records must be positive or None')`.
        raise ValueError("max_records must be positive or None")

    # Xét trường hợp `sampling == 'first'` trước khi chạy nhánh này.
    if sampling == "first":
        # Lưu danh sách rỗng vào `reviews` (đánh giá).
        reviews: list[dict[str, Any]] = []
        # Duyệt kết quả của `iter_jsonl()` và nhận `record` ở mỗi lượt.
        for record in iter_jsonl(path, max_records=max_records):
            # Lưu kết quả của `_review_from_record()` vào `review` (đánh giá).
            review = _review_from_record(record)
            # Xét trường hợp `review is not None` trước khi chạy nhánh này.
            if review is not None:
                # Thêm phần tử vào cuối danh sách trên `reviews` với `review`.
                reviews.append(review)
        # Trả về `reviews` (đánh giá) cho nơi gọi.
        return reviews

    # Lưu kết quả của `Random()` vào `rng` (bộ sinh số ngẫu nhiên).
    rng = random.Random(random_seed)
    # Lưu danh sách rỗng vào `reservoir`.
    reservoir: list[dict[str, Any]] = []
    # Lưu `0` vào `valid_count`.
    valid_count = 0
    # Duyệt kết quả của `iter_jsonl()` và nhận `record` ở mỗi lượt.
    for record in iter_jsonl(path):
        # Lưu kết quả của `_review_from_record()` vào `review` (đánh giá).
        review = _review_from_record(record)
        # Xét trường hợp `review is None` trước khi chạy nhánh này.
        if review is None:
            # Bỏ qua phần còn lại của lượt này và chuyển sang lượt kế tiếp.
            continue
        # Cộng thêm `1` vào `valid_count`.
        valid_count += 1
        # Xét trường hợp `len(reservoir) < max_records` trước khi chạy nhánh này.
        if len(reservoir) < max_records:
            # Thêm phần tử vào cuối danh sách trên `reservoir` với `review`.
            reservoir.append(review)
            # Bỏ qua phần còn lại của lượt này và chuyển sang lượt kế tiếp.
            continue
        # Lưu kết quả của `randrange()` vào `replacement`.
        replacement = rng.randrange(valid_count)
        # Xét trường hợp `replacement < max_records` trước khi chạy nhánh này.
        if replacement < max_records:
            # Lưu `review` (đánh giá) vào `reservoir[replacement]`.
            reservoir[replacement] = review
    # Trả về `reservoir` cho nơi gọi.
    return reservoir


# Đọc thông tin địa điểm theo các mã Yelp cần dùng.
def load_business_metadata(
    # Khai báo hoặc truyền giá trị cho `path` (đường dẫn) trong biểu thức nhiều dòng.
    path: Path, business_ids: set[str]
) -> dict[str, dict[str, Any]]:
    # Lưu bảng tra cứu rỗng vào `metadata` (thông tin địa điểm).
    metadata: dict[str, dict[str, Any]] = {}
    # Duyệt kết quả của `iter_jsonl()` và nhận `record` ở mỗi lượt.
    for record in iter_jsonl(path):
        # Lưu giá trị tra cứu hoặc giá trị mặc định từ `'business_id'` vào `business_id`.
        business_id = record.get("business_id")
        # Xét trường hợp `business_id not in business_ids` trước khi chạy nhánh này.
        if business_id not in business_ids:
            # Bỏ qua phần còn lại của lượt này và chuyển sang lượt kế tiếp.
            continue
        # Lưu bảng tra cứu theo các khóa liệt kê bên dưới vào `metadata[business_id]`.
        metadata[business_id] = {
            # Ghi trường `name` vào bảng dữ liệu.
            "name": str(record.get("name") or "Unknown"),
            # Ghi trường `city` (thành phố) vào bảng dữ liệu.
            "city": str(record.get("city") or "Unknown"),
            # Ghi trường `state` (bang) vào bảng dữ liệu.
            "state": str(record.get("state") or ""),
            # Ghi trường `categories` vào bảng dữ liệu.
            "categories": str(record.get("categories") or ""),
            # Ghi trường `latitude` (vĩ độ) vào bảng dữ liệu.
            "latitude": record.get("latitude"),
            # Ghi trường `longitude` (kinh độ) vào bảng dữ liệu.
            "longitude": record.get("longitude"),
        }
        # Xét trường hợp `len(metadata) == len(business_ids)` trước khi chạy nhánh này.
        if len(metadata) == len(business_ids):
            # Thoát vòng lặp hiện tại vì đã gặp điều kiện dừng.
            break
    # Trả về `metadata` (thông tin địa điểm) cho nơi gọi.
    return metadata
