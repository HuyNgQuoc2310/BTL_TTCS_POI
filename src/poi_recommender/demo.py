"""Live inference over real Yelp records and the report's training split."""
# Lấy `defaultdict` từ mô-đun `collections`.
from collections import defaultdict
# Nạp `hashlib` để dùng trong tệp này.
import hashlib
# Nạp `json` để dùng trong tệp này.
import json
# Nạp `math` để dùng trong tệp này.
import math
# Lấy `PROJECT_ROOT`, `REVIEW_FILE`, `BUSINESS_FILE`, `PROCESSED_DIR`, `RESULTS_DIR` từ mô-đun `.config`.
from .config import USER_FILE, REVIEW_FILE, BUSINESS_FILE, PROCESSED_DIR, RESULTS_DIR
# Lấy `iter_jsonl`, `load_reviews`, `load_business_metadata` từ mô-đun `.data_loader`.
from .data_loader import iter_jsonl, load_reviews, load_business_metadata
# Lấy `chronological_split`, `evaluation_context` từ mô-đun `.protocol`.
from .protocol import chronological_split, evaluation_context
# Lấy `filter_interactions` từ mô-đun `.preprocessing`.
from .preprocessing import filter_interactions
# Lấy `PopularityRecommender` từ mô-đun `.models.popularity`.
from .models.popularity import PopularityRecommender
# Lấy `UserBasedCFRecommender` từ mô-đun `.models.user_cf`.
from .models.user_cf import UserBasedCFRecommender
# Lấy `MatrixFactorizationRecommender` từ mô-đun `.models.matrix_factorization`.
from .models.matrix_factorization import MatrixFactorizationRecommender
# Lấy `GeoHybridRecommender` từ mô-đun `.models.geo_hybrid`.
from .models.geo_hybrid import GeoHybridRecommender


# Nạp mô hình từ dữ liệu lấy mẫu và phục vụ demo.
class DemoEngine:
    # Khởi tạo dữ liệu và cấu hình mà đối tượng dùng trong các lần gọi sau.
    def __init__(self):
        # Lưu `RESULTS_DIR / 'report/experiment.json'` vào `report` (báo cáo).
        report = RESULTS_DIR / 'report/experiment.json'
        # Xử lý trường hợp kết quả của `exists()` rỗng hoặc có giá trị sai.
        if not report.exists():
            # Dừng nhánh hiện tại và báo lỗi `ValueError('Run python -m scripts.run_report first.')`.
            raise ValueError('Run python -m scripts.run_report first.')
        # Lưu `json.loads(report.read_text(encoding='utf-8'))['details']` vào `details`.
        details = json.loads(report.read_text(encoding='utf-8'))['details']
        # Lưu kết quả của `stat()` vào `stat`.
        stat = REVIEW_FILE.stat()
        # Lưu giá trị tính từ biểu thức bên dưới vào `cache`.
        cache = PROCESSED_DIR / f"reviews_reservoir_{details['sample_reviews']}_seed42_{stat.st_size}_{stat.st_mtime_ns}.jsonl"
        # Xét trường hợp thỏa điều kiện bên dưới trước khi chạy nhánh này.
        if not cache.exists() or hashlib.sha256(cache.read_bytes()).hexdigest() != details['sample_sha256']:
            # Dừng nhánh hiện tại và báo lỗi với thông báo bên dưới.
            raise ValueError('Sample does not match report. Run python -m scripts.run_report again.')
        # In thông tin tiến độ hoặc kết quả với `'Reading Yelp sample and rebuilding training split...'`.
        print('Reading Yelp sample and rebuilding training split...', flush=True)
        # Lưu kết quả của `load_reviews()` vào `rows` (bản ghi).
        rows = load_reviews(cache, details['sample_reviews'], sampling='first')
        # Lưu bảng tra cứu rỗng vào `unique`.
        unique = {}
        # Duyệt danh sách đã sắp xếp từ `rows` và nhận `row` (bản ghi) ở mỗi lượt.
        for row in sorted(rows, key=lambda r: (r['date'], r['stars'])):
            # Gọi `setdefault()` để thực hiện thao tác tại đây.
            unique.setdefault((row['user_id'], row['business_id']), row)
        # Lưu kết quả của `chronological_split()` vào `train` (huấn luyện), `validation` (kiểm định), `_`.
        train, validation, _ = chronological_split(list(unique.values()))
        # Lưu kết quả của `filter_interactions()` vào `train` (huấn luyện).
        train = filter_interactions(train + validation, 2, 2)
        # Lưu kết quả của `load_business_metadata()` vào thuộc tính `metadata` (thông tin địa điểm).
        self.metadata = load_business_metadata(BUSINESS_FILE, {r['business_id'] for r in train})
        # Lưu kết quả của `evaluation_context()` vào `_`, `_`, thuộc tính `allowed` (được phép xét), `_`.
        _, _, self.allowed, _ = evaluation_context(train, [], self.metadata)
        # Lưu bảng tra cứu có giá trị mặc định từ `list` vào thuộc tính `history` (lịch sử).
        self.history = defaultdict(list)
        # Duyệt `train` (huấn luyện) và nhận `row` (bản ghi) ở mỗi lượt.
        for row in train:
            # Thêm phần tử vào cuối danh sách trên `self.history[row['user_id']]` với `row`.
            self.history[row['user_id']].append(row)
        # Lưu `USER_FILE` vào `profile_file`.
        profile_file = USER_FILE
        # Lưu kết quả của `stat()` vào `stat`.
        stat = profile_file.stat()
        # Lưu giá trị tính từ biểu thức bên dưới vào `profile_cache`.
        profile_cache = PROCESSED_DIR / f"demo_profiles_{stat.st_size}_{stat.st_mtime_ns}_{details['sample_sha256'][:16]}.json"
        # Xét trường hợp `profile_cache.exists()` trước khi chạy nhánh này.
        if profile_cache.exists():
            # Lưu dữ liệu đọc từ chuỗi JSON từ `profile_cache.read_text(encoding='utf-8')` vào thuộc tính `profiles`.
            self.profiles = json.loads(profile_cache.read_text(encoding='utf-8'))
        # Chạy nhánh còn lại của khối điều khiển.
        else:
            # In thông tin tiến độ hoặc kết quả với `'Reading actual user names from Yelp user JSON (first run only)...'`.
            print('Reading actual user names from Yelp user JSON (first run only)...', flush=True)
            # Lưu bảng tra cứu rỗng vào thuộc tính `profiles`.
            self.profiles = {}
            # Duyệt kết quả của `iter_jsonl()` và nhận `row` (bản ghi) ở mỗi lượt.
            for row in iter_jsonl(profile_file):
                # Lưu giá trị tra cứu hoặc giá trị mặc định từ `'user_id'` vào `uid` (chỉ số người dùng).
                uid = row.get('user_id')
                # Xét trường hợp `uid in self.allowed` trước khi chạy nhánh này.
                if uid in self.allowed:
                    # Lưu bảng tra cứu theo các khóa liệt kê bên dưới vào `self.profiles[uid]`.
                    self.profiles[uid] = {'user_id': uid, 'name': row.get('name') or uid}
                # Xét trường hợp `len(self.profiles) == len(self.allowed)` trước khi chạy nhánh này.
                if len(self.profiles) == len(self.allowed):
                    # Thoát vòng lặp hiện tại vì đã gặp điều kiện dừng.
                    break
            # Ghi nội dung văn bản trên `profile_cache` với `json.dumps(self.profiles, ensure_ascii=False)`.
            profile_cache.write_text(json.dumps(self.profiles, ensure_ascii=False), encoding='utf-8')
        # Only expose users with a matching record in the local Yelp user file.
        self.users = sorted(self.profiles, key=lambda u: (-len(self.history[u]), u))
        # Lưu `details['selected']` vào `selected`.
        selected = details['selected']
        # In thông tin tiến độ hoặc kết quả với `'Training MF from Yelp ratings; no prewritten recommendation lists...'`.
        print('Training MF from Yelp ratings; no prewritten recommendation lists...', flush=True)
        # Lưu kết quả của `MatrixFactorizationRecommender()` vào `mf`.
        mf = MatrixFactorizationRecommender(train, random_seed=details['seeds'][0], **selected['MatrixFactorization'])
        # Lưu bảng tra cứu theo các khóa liệt kê bên dưới vào thuộc tính `models` (mô hình).
        self.models = {
            # Ghi trường `Popularity` vào bảng dữ liệu.
            'Popularity': PopularityRecommender(train),
            # Ghi trường `UserBasedCF` vào bảng dữ liệu.
            'UserBasedCF': UserBasedCFRecommender(train, **selected['UserBasedCF']),
            # Ghi trường `MatrixFactorization` vào bảng dữ liệu.
            'MatrixFactorization': mf,
            # Ghi trường `GeoHybrid` vào bảng dữ liệu.
            'GeoHybrid': GeoHybridRecommender(mf, train, self.metadata, **selected['GeoHybrid']),
        }
        # Lưu bảng tra cứu theo các khóa liệt kê bên dưới vào thuộc tính `info`.
        self.info = {'train_interactions': len(train), 'users': len(self.users), 'places': len(self.metadata), 'sample_reviews': len(rows), 'test_start': details['test_start'], 'selected': selected, 'seed': details['seeds'][0], 'models': list(self.models), 'sources': [REVIEW_FILE.name, BUSINESS_FILE.name, profile_file.name]}

    # Tìm hồ sơ Yelp theo tên hoặc mã người dùng.
    def search_users(self, query=''):
        # Lưu kết quả của `strip()` vào `query`.
        query = query.casefold().strip()
        # Lưu danh sách tạo từ các phần tử thỏa điều kiện bên dưới vào `matches`.
        matches = [u for u in self.users if query in u.casefold() or query in self.profiles[u]['name'].casefold()]
        # Trả về bảng tra cứu theo các khóa liệt kê bên dưới cho nơi gọi.
        return {'total': len(matches), 'users': [dict(self.profiles[u], history_count=len(self.history[u])) for u in matches[:80]]}

    # Xếp hạng các địa điểm ứng viên và lấy tối đa K kết quả.
    def recommend(self, user, model, k):
        # Xét trường hợp `user not in self.profiles` trước khi chạy nhánh này.
        if user not in self.profiles:
            # Dừng nhánh hiện tại và báo lỗi `ValueError('User is not available in the trained Yelp sample.')`.
            raise ValueError('User is not available in the trained Yelp sample.')
        # Xét trường hợp `model not in self.models or not 1 <= k <= 20` trước khi chạy nhánh này.
        if model not in self.models or not 1 <= k <= 20:
            # Dừng nhánh hiện tại và báo lỗi `ValueError('Choose a supported model and K from 1 to 20.')`.
            raise ValueError('Choose a supported model and K from 1 to 20.')
        # Định nghĩa hàm `place` cho bước xử lý bên dưới.
        def place(item):
            # Lưu bảng tra cứu từ `self.metadata.get(item, {})` vào `row` (bản ghi).
            row = dict(self.metadata.get(item, {}), business_id=item)
            # Duyệt `('latitude', 'longitude')` và nhận `key` ở mỗi lượt.
            for key in ('latitude', 'longitude'):
                # Lưu giá trị tra cứu hoặc giá trị mặc định từ `key` vào `value`.
                value = row.get(key)
                # Lưu giá trị được chọn theo điều kiện trên dòng này vào `row[key]`.
                row[key] = float(value) if isinstance(value, (float, int)) and math.isfinite(value) else None
            # Trả về `row` (bản ghi) cho nơi gọi.
            return row
        # Lưu danh sách tạo bằng cách duyệt nguồn dữ liệu vào `history` (lịch sử).
        history = [dict(place(r['business_id']), stars=r['stars'], date=r['date']) for r in sorted(self.history[user], key=lambda r: r['date'], reverse=True)]
        # Lưu kết quả của `recommend()` vào `ranked`.
        ranked = self.models[model].recommend(user, k, self.allowed[user])
        # Lưu danh sách tạo bằng cách duyệt nguồn dữ liệu vào `recs`.
        recs = [dict(place(item), score=float(score), rank=i) for i, (item, score) in enumerate(ranked, 1)]
        # Lưu tập hợp các giá trị duy nhất thu được khi duyệt dữ liệu vào `seen` (đã đánh giá).
        seen = {r['business_id'] for r in history}
        # Lưu `self.allowed[user] - seen` vào `catalog`.
        catalog = self.allowed[user] - seen
        # Lưu giá trị nhỏ nhất từ `self.allowed[user]` vào `city_item`.
        city_item = min(self.allowed[user])
        # Lưu `self.metadata[city_item]` vào `city` (thành phố).
        city = self.metadata[city_item]
        # Trả về bảng tra cứu theo các khóa liệt kê bên dưới cho nơi gọi.
        return {'user': self.profiles[user], 'model': model, 'k': k, 'city': f"{city['city']}, {city['state']}", 'candidate_count': len(catalog), 'history': history, 'recommendations': recs}
