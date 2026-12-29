"""Global chronological evaluation and explicit candidate coverage accounting."""
# Lấy `defaultdict`, `Counter` từ mô-đun `collections`.
from collections import defaultdict, Counter


# Chia dữ liệu theo hai mốc thời gian chung cho cả tập.
def chronological_split(rows):
    # Lưu danh sách đã sắp xếp từ `rows` vào `ordered`.
    ordered = sorted(rows, key=lambda r: (r['date'], r['user_id'], r['business_id']))
    # Xét trường hợp `len(ordered) < 10` trước khi chạy nhánh này.
    if len(ordered) < 10:
        # Dừng nhánh hiện tại và báo lỗi `ValueError('Need at least ten interactions')`.
        raise ValueError('Need at least ten interactions')
    # Lấy ngày ở vị trí 70% làm ranh giới giữa train và validation.
    first = ordered[int(len(ordered) * .7)]['date']
    # Lấy ngày ở vị trí 85% làm ranh giới giữa validation và test.
    second = ordered[int(len(ordered) * .85)]['date']
    # Lưu danh sách tạo từ các phần tử thỏa điều kiện bên dưới vào `train` (huấn luyện).
    train = [r for r in ordered if r['date'] < first]
    # Lưu danh sách tạo từ các phần tử thỏa điều kiện bên dưới vào `validation` (kiểm định).
    validation = [r for r in ordered if first <= r['date'] < second]
    # Lưu danh sách tạo từ các phần tử thỏa điều kiện bên dưới vào `test` (kiểm thử).
    test = [r for r in ordered if r['date'] >= second]
    # Xét trường hợp `not train or not validation or (not test)` trước khi chạy nhánh này.
    if not train or not validation or not test:
        # Dừng nhánh hiện tại và báo lỗi `ValueError('Insufficient distinct dates for temporal split')`.
        raise ValueError('Insufficient distinct dates for temporal split')
    # Trả về `(train, validation, test)` cho nơi gọi.
    return train, validation, test


# Xác định đánh giá mục tiêu và kiểm tra chúng có thuộc tập ứng viên hay không.
def evaluation_context(train, heldout, metadata):
    # Lưu bảng tra cứu có giá trị mặc định từ `set` vào `seen` (đã đánh giá).
    seen = defaultdict(set)
    # Lưu bảng tra cứu có giá trị mặc định từ `Counter` vào `cities` (các thành phố).
    cities = defaultdict(Counter)
    # Lưu bảng tra cứu có giá trị mặc định từ `set` vào `catalog_by_city`.
    catalog_by_city = defaultdict(set)
    # Định nghĩa hàm `location` cho bước xử lý bên dưới.
    def location(item):
        # Lưu giá trị tra cứu hoặc giá trị mặc định từ `item` vào `row` (bản ghi).
        row = metadata.get(item, {})
        # Lưu kết quả của `casefold()` vào `city` (thành phố).
        city = str(row.get('city', '')).strip().casefold()
        # Trả về giá trị được chọn theo điều kiện trên dòng này cho nơi gọi.
        return (city, str(row.get('state', '')).strip().casefold()) if city and city != 'unknown' else None
    # Duyệt `train` (huấn luyện) và nhận `row` (bản ghi) ở mỗi lượt.
    for row in train:
        # Lưu `(str(row['user_id']), str(row['business_id']))` vào `user` (người dùng), `item` (địa điểm).
        user, item = str(row['user_id']), str(row['business_id'])
        # Thêm phần tử vào tập hợp trên `seen[user]` với `item`.
        seen[user].add(item)
        # Lưu kết quả của `location()` vào `city` (thành phố).
        city = location(item)
        # Xét trường hợp `city` trước khi chạy nhánh này.
        if city:
            # Cộng thêm `1` vào `cities[user][city]`.
            cities[user][city] += 1
            # Thêm phần tử vào tập hợp trên `catalog_by_city[city]` với `item`.
            catalog_by_city[city].add(item)
    # Lưu bảng tra cứu được tạo từ các cặp khóa và giá trị vào `allowed` (được phép xét).
    allowed = {u: catalog_by_city[sorted(c.items(), key=lambda p: (-p[1], p[0]))[0][0]] for u, c in cities.items()}
    # Lưu bảng tra cứu rỗng vào `latest` (đánh giá gần nhất của từng người).
    latest = {}
    # Duyệt danh sách đã sắp xếp từ `heldout` và nhận `row` (bản ghi) ở mỗi lượt.
    for row in sorted(heldout, key=lambda r: (r['date'], r['business_id'])):
        # Lưu `row` (bản ghi) vào `latest[str(row['user_id'])]`.
        latest[str(row['user_id'])] = row
    # Chỉ dùng đánh giá gần nhất từ 4 sao trở lên làm mục tiêu đúng.
    positive = [r for r in latest.values() if float(r['stars']) >= 4]
    # Lưu `([], [])` vào `eligible` (các mục tiêu đủ điều kiện), `covered` (các mục tiêu có trong tập ứng viên).
    eligible, covered = [], []
    # Lưu bộ đếm vào `counts` (các bộ đếm).
    counts = Counter(total_latest=len(latest), positive_latest=len(positive))
    # Duyệt `positive` và nhận `row` (bản ghi) ở mỗi lượt.
    for row in positive:
        # Lưu `(str(row['user_id']), str(row['business_id']))` vào `user` (người dùng), `item` (địa điểm).
        user, item = str(row['user_id']), str(row['business_id'])
        # Xét trường hợp `user not in seen` trước khi chạy nhánh này.
        if user not in seen:
            # Cộng thêm `1` vào `counts['cold_user']`.
            counts['cold_user'] += 1
        # Xét trường hợp `item in seen[user]` trước khi chạy nhánh này.
        elif item in seen[user]:
            # Cộng thêm `1` vào `counts['repeat_target']`.
            counts['repeat_target'] += 1
        # Xét trường hợp `user not in allowed` trước khi chạy nhánh này.
        elif user not in allowed:
            # Cộng thêm `1` vào `counts['missing_user_city']`.
            counts['missing_user_city'] += 1
        # Chạy nhánh còn lại của khối điều khiển.
        else:
            # Thêm phần tử vào cuối danh sách trên `eligible` với `row`.
            eligible.append(row)
            # Xét trường hợp `item in allowed[user]` trước khi chạy nhánh này.
            if item in allowed[user]:
                # Thêm phần tử vào cuối danh sách trên `covered` với `row`.
                covered.append(row)
            # Chạy nhánh còn lại của khối điều khiển.
            else:
                # Cộng thêm `1` vào `counts['outside_candidate_catalog']`.
                counts['outside_candidate_catalog'] += 1
    # Lưu số phần tử từ `eligible` vào `counts['eligible']`.
    counts['eligible'] = len(eligible)
    # Lưu số phần tử từ `covered` vào `counts['covered']`.
    counts['covered'] = len(covered)
    # Trả về `(eligible, covered, allowed, dict(counts))` cho nơi gọi.
    return eligible, covered, allowed, dict(counts)
