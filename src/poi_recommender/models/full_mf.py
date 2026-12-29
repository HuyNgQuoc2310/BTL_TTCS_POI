"""Compiled SGD over dense numeric arrays; all valid review rows are visited."""
# Nạp `json` để dùng trong tệp này.
import json
# Nạp `sqlite3` để dùng trong tệp này.
import sqlite3
# Nạp `time` để dùng trong tệp này.
import time
# Lấy `closing` từ mô-đun `contextlib`.
from contextlib import closing
# Nạp `numpy` với tên `np` để dùng trong tệp này.
import numpy as np
# Lấy `njit` từ mô-đun `numba`.
from numba import njit


# Biên dịch hàm tính toán bằng Numba và lưu cache để dùng cho lần chạy sau.
@njit(cache=True)
# Duyệt một vòng dữ liệu và cập nhật trọng số MF bằng SGD.
def train_epoch(users, items, ratings, order, p, q, bu, bi, mu, lr, reg):
    # Lưu `0.0` vào `squared_error` (tổng bình phương sai số).
    squared_error = 0.0
    # Duyệt `order` (thứ tự duyệt) và nhận `index` ở mỗi lượt.
    for index in order:
        # Lưu `(users[index], items[index])` vào `u`, `i`.
        u, i = users[index], items[index]
        # Bắt đầu dự đoán từ điểm trung bình chung và hai độ lệch.
        predicted = mu + bu[u] + bi[i]
        # Duyệt kết quả của `range()` và nhận `f` ở mỗi lượt.
        for f in range(p.shape[1]):
            # Cộng tích của hai hệ số ẩn vào điểm dự đoán.
            predicted += p[u, f] * q[i, f]
        # Lấy điểm thật trừ điểm dự đoán để xác định hướng cập nhật.
        error = ratings[index] - predicted
        # Cộng bình phương sai số để cuối vòng tính RMSE.
        squared_error += error * error
        # Cập nhật độ lệch người dùng theo sai số và điều chuẩn.
        bu[u] += lr * (error - reg * bu[u])
        # Cập nhật độ lệch địa điểm theo sai số và điều chuẩn.
        bi[i] += lr * (error - reg * bi[i])
        # Duyệt kết quả của `range()` và nhận `f` ở mỗi lượt.
        for f in range(p.shape[1]):
            # Lưu `(p[u, f], q[i, f])` vào `old_p` (hệ số người dùng trước cập nhật), `old_q` (hệ số địa điểm trước cập nhật).
            old_p, old_q = p[u, f], q[i, f]
            # Cập nhật hệ số người dùng bằng hệ số địa điểm cũ.
            p[u, f] += lr * (error * old_q - reg * old_p)
            # Cập nhật hệ số địa điểm bằng hệ số người dùng cũ.
            q[i, f] += lr * (error * old_p - reg * old_q)
    # Lấy căn trung bình bình phương sai số để trả về RMSE của vòng học.
    return np.sqrt(squared_error / len(order))


# Huấn luyện hoặc nạp lại mô hình MF cho toàn bộ đánh giá hợp lệ.
def train_full(db_path, manifest, epochs=15, factors=10, seed=42):
    # Lấy `Path` từ mô-đun `pathlib`.
    from pathlib import Path
    # Lưu `Path(db_path).parent` vào `out`.
    out = Path(db_path).parent
    # Lưu bảng tra cứu vào `params` (cấu hình).
    params = dict(epochs=epochs, factors=factors, seed=seed, learning_rate=.01, regularization=.05)
    # Lưu `out / 'mf_full.npz'` vào `checkpoint` (tệp trọng số đã lưu).
    checkpoint = out / 'mf_full.npz'
    # Lưu `out / 'training.json'` vào `info_path`.
    info_path = out / 'training.json'
    # Xét trường hợp `checkpoint.exists() and info_path.exists()` trước khi chạy nhánh này.
    if checkpoint.exists() and info_path.exists():
        # Lưu dữ liệu đọc từ chuỗi JSON từ `info_path.read_text(encoding='utf-8')` vào `previous`.
        previous = json.loads(info_path.read_text(encoding='utf-8'))
        # Xét trường hợp thỏa điều kiện bên dưới trước khi chạy nhánh này.
        if previous['params'] == params and previous['source_sha256'] == manifest['audit']['reviews']['sha256']:
            # In thông tin tiến độ hoặc kết quả với `'Reusing trained full-review model.'`.
            print('Reusing trained full-review model.', flush=True)
            # Trả về `previous` cho nơi gọi.
            return previous
    # Lưu `manifest['training_rows']` vào `n`.
    n = manifest['training_rows']
    # Xét trường hợp `n < 1` trước khi chạy nhánh này.
    if n < 1:
        # Dừng nhánh hiện tại và báo lỗi `ValueError('No valid reviews available')`.
        raise ValueError('No valid reviews available')
    # Lưu mảng NumPy chưa khởi tạo giá trị từ `n` vào `users` (người dùng).
    users = np.empty(n, dtype=np.int32)
    # Lưu mảng NumPy chưa khởi tạo giá trị từ `n` vào `items` (địa điểm).
    items = np.empty(n, dtype=np.int32)
    # Lưu mảng NumPy chưa khởi tạo giá trị từ `n` vào `ratings` (điểm đánh giá).
    ratings = np.empty(n, dtype=np.float32)
    # In thông tin tiến độ hoặc kết quả với `f'Loading {n:,} interactions into compact numeric arrays...'`.
    print(f'Loading {n:,} interactions into compact numeric arrays...', flush=True)
    # Dùng `closing(sqlite3.connect(db_path))` trong khối rồi tự động kết thúc ngữ cảnh.
    with closing(sqlite3.connect(db_path)) as db:
        # Lưu kết quả của `execute()` vào `cursor` (con trỏ truy vấn).
        cursor = db.execute('SELECT uid,iid,stars FROM reviews ORDER BY rid')
        # Lưu `0` vào `offset` (vị trí ghi tiếp theo).
        offset = 0
        # Tiếp tục khi còn `batch` (lô dữ liệu) đọc được từ nguồn.
        while batch := cursor.fetchmany(100000):
            # Lưu mảng NumPy từ `batch` vào `block`.
            block = np.asarray(batch)
            # Lưu số phần tử từ `batch` vào `size`.
            size = len(batch)
            # Lưu `block[:, 0]` vào `users[offset:offset + size]`.
            users[offset:offset+size] = block[:, 0]
            # Lưu `block[:, 1]` vào `items[offset:offset + size]`.
            items[offset:offset+size] = block[:, 1]
            # Lưu `block[:, 2]` vào `ratings[offset:offset + size]`.
            ratings[offset:offset+size] = block[:, 2]
            # Cộng thêm `size` vào `offset` (vị trí ghi tiếp theo).
            offset += size
    # Kiểm tra `offset == n` và báo lỗi nếu sai.
    assert offset == n
    # Lưu kết quả của `default_rng()` vào `rng` (bộ sinh số ngẫu nhiên).
    rng = np.random.default_rng(seed)
    # Lưu kết quả của `astype()` vào `p`.
    p = rng.normal(0, .1, (manifest['users'], factors)).astype(np.float32)
    # Lưu kết quả của `astype()` vào `q`.
    q = rng.normal(0, .1, (manifest['items'], factors)).astype(np.float32)
    # Lưu giá trị tính từ biểu thức bên dưới vào `bu` (độ lệch người dùng), `bi` (độ lệch địa điểm).
    bu, bi = np.zeros(manifest['users'], np.float32), np.zeros(manifest['items'], np.float32)
    # Lưu số thực từ `ratings.mean(dtype=np.float64)` vào `mu` (điểm trung bình toàn bộ).
    mu = float(ratings.mean(dtype=np.float64))
    # Lưu kết quả của `arange()` vào `order` (thứ tự duyệt).
    order = np.arange(n, dtype=np.int32)
    # Lưu danh sách rỗng vào `history` (lịch sử).
    history = []
    # Duyệt kết quả của `range()` và nhận `epoch` (vòng học) ở mỗi lượt.
    for epoch in range(epochs):
        # Lưu kết quả của `perf_counter()` vào `start`.
        start = time.perf_counter()
        # Xáo trộn thứ tự tại chỗ trên `rng` với `order`.
        rng.shuffle(order)
        # Lưu số thực từ `train_epoch(users, items, ratings, order, p, q, bu, bi, mu, 0.01, 0.05)` vào `rmse`.
        rmse = float(train_epoch(users, items, ratings, order, p, q, bu, bi, mu, .01, .05))
        # Xử lý trường hợp kết quả của `isfinite()` rỗng hoặc có giá trị sai.
        if not np.isfinite(rmse):
            # Dừng nhánh hiện tại và báo lỗi `ValueError('Training diverged; no checkpoint saved')`.
            raise ValueError('Training diverged; no checkpoint saved')
        # Thêm phần tử vào cuối danh sách trên `history`.
        history.append(dict(epoch=epoch+1, visited_reviews=n, online_train_rmse=rmse, seconds=time.perf_counter()-start))
        # In thông tin tiến độ hoặc kết quả.
        print(f'Epoch {epoch+1}/{epochs}: {n:,} reviews; online TRAIN RMSE={rmse:.5f}; {history[-1]["seconds"]:.1f}s', flush=True)
    # Lưu `out / 'mf_full.building.npz'` vào `temporary`.
    temporary = out / 'mf_full.building.npz'
    # Lưu các mảng vào tệp npz trên `np` với `temporary`.
    np.savez(temporary, user_factors=p, item_factors=q, user_bias=bu, item_bias=bi, global_mean=np.array(mu))
    # Đổi tên hoặc thay thế tệp đích trên `temporary` với `checkpoint`.
    temporary.replace(checkpoint)
    # Lưu bảng tra cứu vào `info`.
    info = dict(params=params, source_sha256=manifest['audit']['reviews']['sha256'], training_reviews=n, history=history, evaluation='No held-out score for this deployment model. Online train RMSE is a diagnostic, not generalization accuracy.')
    # Ghi nội dung văn bản trên `info_path` với `json.dumps(info, indent=2)`.
    info_path.write_text(json.dumps(info, indent=2), encoding='utf-8')
    # Trả về `info` cho nơi gọi.
    return info
