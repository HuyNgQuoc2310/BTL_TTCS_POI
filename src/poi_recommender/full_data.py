"""Stream every source review into SQLite, preserving repeated user/item reviews."""
# Nạp `hashlib` để dùng trong tệp này.
import hashlib
# Nạp `json` để dùng trong tệp này.
import json
# Nạp `sqlite3` để dùng trong tệp này.
import sqlite3
# Lấy `closing` từ mô-đun `contextlib`.
from contextlib import closing
# Lấy `datetime` từ mô-đun `datetime`.
from datetime import datetime
# Lấy `Path` từ mô-đun `pathlib`.
from pathlib import Path
# Lấy `RAW_DATA_DIR`, `PROCESSED_DIR` từ mô-đun `.config`.
from .config import RAW_DATA_DIR, PROCESSED_DIR

# Lưu `PROCESSED_DIR / 'full'` vào `FULL_DIR`.
FULL_DIR = PROCESSED_DIR / 'full'
# Lưu `FULL_DIR / 'yelp.sqlite'` vào `DB_PATH`.
DB_PATH = FULL_DIR / 'yelp.sqlite'


# Xác định phiên bản tệp dữ liệu đầu vào.
def source_signature(root=RAW_DATA_DIR):
    # Ghi nhận nguồn đầu vào để phát hiện JSON đã thay đổi.
    return {name: {'bytes': (root / name).stat().st_size, 'mtime_ns': (root / name).stat().st_mtime_ns} for name in (
        'yelp_academic_dataset_user.json', 'yelp_academic_dataset_business.json', 'yelp_academic_dataset_review.json')}


# Định nghĩa hàm `records` cho bước xử lý bên dưới.
def records(path, audit):
    # Đọc JSON Lines từng dòng, tránh nạp toàn bộ file lớn vào RAM.
    # SHA-256 dùng để kiểm tra database và checkpoint đúng nguồn.
    digest = hashlib.sha256()
    # Gọi `update()` để thực hiện thao tác tại đây.
    audit.update(lines=0, malformed=0)
    # Dùng `path.open('rb')` trong khối rồi tự động kết thúc ngữ cảnh.
    with path.open('rb') as f:
        # Duyệt `f` và nhận `line` ở mỗi lượt.
        for line in f:
            # Gọi `update()` để thực hiện thao tác tại đây.
            digest.update(line)
            # Cộng thêm `1` vào `audit['lines']`.
            audit['lines'] += 1
            # Thử thực hiện khối này để có thể xử lý các ngoại lệ ở nhánh bên dưới.
            try:
                # Lưu dữ liệu đọc từ chuỗi JSON từ `line` vào `row` (bản ghi).
                row = json.loads(line)
                # Xử lý trường hợp kết quả của `isinstance()` rỗng hoặc có giá trị sai.
                if not isinstance(row, dict):
                    # Dừng nhánh hiện tại và báo lỗi `ValueError('Not an object')`.
                    raise ValueError('Not an object')
            # Xử lý ngoại lệ `(ValueError, UnicodeDecodeError)` trong khối thử.
            except (ValueError, UnicodeDecodeError):
                # Cộng thêm `1` vào `audit['malformed']`.
                audit['malformed'] += 1
                # Bỏ qua phần còn lại của lượt này và chuyển sang lượt kế tiếp.
                continue
            # Phát từng giá trị `row` (bản ghi) để bên gọi có thể đọc dần.
            yield row
    # Lưu kết quả của `hexdigest()` vào `audit['sha256']`.
    audit['sha256'] = digest.hexdigest()


# Chuyển dữ liệu Yelp JSONL sang SQLite để truy vấn bằng chỉ mục.
def build_database(root=RAW_DATA_DIR, destination=DB_PATH):
    # Tạo SQLite từ ba file JSON user, business và review.
    destination = Path(destination)
    # Tạo thư mục đầu ra trên `destination.parent`.
    destination.parent.mkdir(parents=True, exist_ok=True)
    # Lấy chữ ký nguồn trước khi kiểm tra có thể tái sử dụng DB cũ không.
    signature = source_signature(root)
    # Xét trường hợp `destination.exists()` trước khi chạy nhánh này.
    if destination.exists():
        # Dùng `closing(sqlite3.connect(destination))` trong khối rồi tự động kết thúc ngữ cảnh.
        with closing(sqlite3.connect(destination)) as db:
            # Thử thực hiện khối này để có thể xử lý các ngoại lệ ở nhánh bên dưới.
            try:
                # Lưu dữ liệu đọc từ chuỗi JSON từ `db.execute("SELECT value FROM metadata WHERE key='manifest'").fetchone()[0]` vào `manifest` (thông tin tổng hợp của dữ liệu).
                manifest = json.loads(db.execute("SELECT value FROM metadata WHERE key='manifest'").fetchone()[0])
                # Xét trường hợp `manifest['sources'] == signature` trước khi chạy nhánh này.
                if manifest['sources'] == signature:
                    # Chạy câu lệnh sql trên `db`.
                    db.execute('CREATE INDEX IF NOT EXISTS user_demo ON users(ABS(n_reviews-50),user_id,name,n_reviews) WHERE n_reviews>0 AND has_profile=1')
                    # Lưu giao dịch hiện tại trên `db`.
                    db.commit()
                    # In thông tin tiến độ hoặc kết quả với `'Reusing complete full-data database.'`.
                    print('Reusing complete full-data database.', flush=True)
                    # Trả về `manifest` (thông tin tổng hợp của dữ liệu) cho nơi gọi.
                    return manifest
            # Xử lý ngoại lệ `(sqlite3.Error, TypeError)` trong khối thử.
            except (sqlite3.Error, TypeError):
                # Để trống nhánh này một cách có chủ ý.
                pass
        # Dừng nhánh hiện tại và báo lỗi với thông báo bên dưới.
        raise ValueError('Full database is incomplete or sources changed. Use a new --output directory.')
    # Lưu kết quả của `with_suffix()` vào `temporary`.
    temporary = destination.with_suffix('.building.sqlite')
    # Xét trường hợp `temporary.exists()` trước khi chạy nhánh này.
    if temporary.exists():
        # Dừng nhánh hiện tại và báo lỗi với thông báo bên dưới.
        raise ValueError(f'Interrupted build exists: {temporary}. Use a new --output directory.')
    # Lưu kết quả của `connect()` vào `db` (kết nối cơ sở dữ liệu).
    db = sqlite3.connect(temporary)
    # Chạy câu lệnh sql trên `db` với `'PRAGMA journal_mode=OFF'`.
    db.execute('PRAGMA journal_mode=OFF')
    # Chạy câu lệnh sql trên `db` với `'PRAGMA synchronous=OFF'`.
    db.execute('PRAGMA synchronous=OFF')
    # Chạy câu lệnh sql trên `db` với `'PRAGMA cache_size=-131072'`.
    db.execute('PRAGMA cache_size=-131072')
    # Gọi `executescript()` để thực hiện thao tác tại đây.
    db.executescript('''
        CREATE TABLE users (uid INTEGER PRIMARY KEY, user_id TEXT UNIQUE, name TEXT, has_profile INTEGER, n_reviews INTEGER DEFAULT 0);
        CREATE TABLE businesses (iid INTEGER PRIMARY KEY, business_id TEXT UNIQUE, name TEXT, city TEXT, state TEXT, categories TEXT, latitude REAL, longitude REAL, n_reviews INTEGER DEFAULT 0);
        CREATE TABLE reviews (rid INTEGER PRIMARY KEY, review_id TEXT, uid INTEGER, iid INTEGER, stars REAL, date TEXT);
        CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT);
    ''')
    # Lưu bảng tra cứu rỗng vào `audit`.
    audit = {}
    # Ánh xạ ID Yelp dạng chuỗi sang chỉ số uid/iid dạng số.
    user_ids, item_ids = {}, {}
    # Nạp hồ sơ trước để review có thể liên kết tới chúng.
    for kind, filename in [('users', 'yelp_academic_dataset_user.json'), ('businesses', 'yelp_academic_dataset_business.json')]:
        # In thông tin tiến độ hoặc kết quả với `f'Importing ALL {filename}...'`.
        print(f'Importing ALL {filename}...', flush=True)
        # Lưu bảng tra cứu theo các khóa liệt kê bên dưới vào `stats`, `audit[kind]`.
        stats = audit[kind] = {'invalid': 0}
        # Lưu danh sách rỗng vào `batch` (lô dữ liệu).
        batch = []
        # Duyệt kết quả của `records()` và nhận `row` (bản ghi) ở mỗi lượt.
        for row in records(root / filename, stats):
            # Lưu giá trị tra cứu hoặc giá trị mặc định từ `'user_id' if kind == 'users' else 'business_id'` vào `key`.
            key = row.get('user_id' if kind == 'users' else 'business_id')
            # Lưu giá trị được chọn theo điều kiện trên dòng này vào `mapping`.
            mapping = user_ids if kind == 'users' else item_ids
            # Xét trường hợp `not isinstance(key, str) or not key or key in mapping` trước khi chạy nhánh này.
            if not isinstance(key, str) or not key or key in mapping:
                # Cộng thêm `1` vào `stats['invalid']`.
                stats['invalid'] += 1
                # Bỏ qua phần còn lại của lượt này và chuyển sang lượt kế tiếp.
                continue
            # Lưu số phần tử từ `mapping` vào `idx`.
            idx = len(mapping)
            # Lưu `idx` vào `mapping[key]`.
            mapping[key] = idx
            # Xét trường hợp `kind == 'users'` trước khi chạy nhánh này.
            if kind == 'users':
                # Thêm phần tử vào cuối danh sách trên `batch` với `(idx, key, str(row.get('name') or key), 1)`.
                batch.append((idx, key, str(row.get('name') or key), 1))
            # Chạy nhánh còn lại của khối điều khiển.
            else:
                # Thêm phần tử vào cuối danh sách trên `batch`.
                batch.append((idx, key, str(row.get('name') or key), str(row.get('city') or ''), str(row.get('state') or ''), str(row.get('categories') or ''), row.get('latitude'), row.get('longitude')))
            # Xét trường hợp `len(batch) >= 10000` trước khi chạy nhánh này.
            if len(batch) >= 10000:
                # Chạy sql cho cả lô tham số trên `db`.
                db.executemany('INSERT INTO users(uid,user_id,name,has_profile) VALUES(?,?,?,?)' if kind == 'users' else 'INSERT INTO businesses(iid,business_id,name,city,state,categories,latitude,longitude) VALUES(?,?,?,?,?,?,?,?)', batch)
                # Lưu giao dịch hiện tại trên `db`.
                db.commit(); batch = []
        # Xét trường hợp `batch` trước khi chạy nhánh này.
        if batch:
            # Chạy sql cho cả lô tham số trên `db`.
            db.executemany('INSERT INTO users(uid,user_id,name,has_profile) VALUES(?,?,?,?)' if kind == 'users' else 'INSERT INTO businesses(iid,business_id,name,city,state,categories,latitude,longitude) VALUES(?,?,?,?,?,?,?,?)', batch)
        # Lưu giao dịch hiện tại trên `db`.
        db.commit()
    # Lưu bảng tra cứu theo các khóa liệt kê bên dưới vào `stats`, `audit['reviews']`.
    stats = audit['reviews'] = {'invalid': 0, 'imported': 0, 'missing_user_profile': 0, 'missing_business_metadata': 0}
    # Lưu danh sách rỗng vào `batch` (lô dữ liệu).
    batch = []
    # In thông tin tiến độ hoặc kết quả với `'Importing ALL review JSON lines; no reservoir sampling or count limit...'`.
    print('Importing ALL review JSON lines; no reservoir sampling or count limit...', flush=True)
    # Giữ toàn bộ review hợp lệ, không lấy mẫu trong pipeline full.
    for row in records(root / 'yelp_academic_dataset_review.json', stats):
        # Thử thực hiện khối này để có thể xử lý các ngoại lệ ở nhánh bên dưới.
        try:
            # Lưu `(row['user_id'], row['business_id'])` vào `user` (người dùng), `item` (địa điểm).
            user, item = row['user_id'], row['business_id']
            # Lưu số thực từ `row['stars']` vào `rating` (đánh giá).
            rating = float(row['stars'])
            # Lưu `row['date']` vào `date`.
            date = row['date']
            # Xét trường hợp thỏa điều kiện bên dưới trước khi chạy nhánh này.
            if not isinstance(user, str) or not isinstance(item, str) or not user or not item or not 1 <= rating <= 5:
                # Dừng nhánh hiện tại và báo lỗi `ValueError('Invalid interaction')`.
                raise ValueError('Invalid interaction')
            # Gọi `strptime()` để thực hiện thao tác tại đây.
            datetime.strptime(date, '%Y-%m-%d %H:%M:%S')
        # Xử lý ngoại lệ `(KeyError, ValueError, TypeError)` trong khối thử.
        except (KeyError, ValueError, TypeError):
            # Cộng thêm `1` vào `stats['invalid']`.
            stats['invalid'] += 1
            # Bỏ qua phần còn lại của lượt này và chuyển sang lượt kế tiếp.
            continue
        # Review thiếu hồ sơ vẫn được giữ bằng cách tạo user tối thiểu.
        if user not in user_ids:
            # Lưu số phần tử từ `user_ids` vào `user_ids[user]`.
            user_ids[user] = len(user_ids)
            # Chạy câu lệnh sql trên `db` với `'INSERT INTO users(uid,user_id,name,has_profile) VALUES(?,?,?,0)'`.
            db.execute('INSERT INTO users(uid,user_id,name,has_profile) VALUES(?,?,?,0)', (user_ids[user], user, user))
            # Cộng thêm `1` vào `stats['missing_user_profile']`.
            stats['missing_user_profile'] += 1
        # Xét trường hợp `item not in item_ids` trước khi chạy nhánh này.
        if item not in item_ids:
            # Lưu số phần tử từ `item_ids` vào `item_ids[item]`.
            item_ids[item] = len(item_ids)
            # Chạy câu lệnh sql trên `db`.
            db.execute('INSERT INTO businesses(iid,business_id,name,city,state,categories) VALUES(?,?,?,?,?,?)', (item_ids[item], item, item, '', '', ''))
            # Cộng thêm `1` vào `stats['missing_business_metadata']`.
            stats['missing_business_metadata'] += 1
        # Thêm phần tử vào cuối danh sách trên `batch` với `(str(row.get('review_id') or ''), user_ids[user], item_ids[item], rating, date)`.
        batch.append((str(row.get('review_id') or ''), user_ids[user], item_ids[item], rating, date))
        # Cộng thêm `1` vào `stats['imported']`.
        stats['imported'] += 1
        # Xét trường hợp `len(batch) >= 20000` trước khi chạy nhánh này.
        if len(batch) >= 20000:
            # Chạy sql cho cả lô tham số trên `db` với `'INSERT INTO reviews(review_id,uid,iid,stars,date) VALUES(?,?,?,?,?)'`.
            db.executemany('INSERT INTO reviews(review_id,uid,iid,stars,date) VALUES(?,?,?,?,?)', batch)
            # Lưu giao dịch hiện tại trên `db`.
            db.commit(); batch = []
            # Xét trường hợp `stats['imported'] % 500000 == 0` trước khi chạy nhánh này.
            if stats['imported'] % 500000 == 0:
                # In thông tin tiến độ hoặc kết quả với `f"Imported {stats['imported']:,} reviews"`.
                print(f"Imported {stats['imported']:,} reviews", flush=True)
    # Chạy sql cho cả lô tham số trên `db` với `'INSERT INTO reviews(review_id,uid,iid,stars,date) VALUES(?,?,?,?,?)'`.
    db.executemany('INSERT INTO reviews(review_id,uid,iid,stars,date) VALUES(?,?,?,?,?)', batch)
    # Lưu giao dịch hiện tại trên `db`.
    db.commit()
    # In thông tin tiến độ hoặc kết quả với `'Indexing full history and catalog...'`.
    print('Indexing full history and catalog...', flush=True)
    # Tạo index để truy vấn theo user, business và thời gian nhanh hơn.
    db.executescript('''
        CREATE INDEX review_user_item ON reviews(uid,iid);
        CREATE INDEX review_item_user ON reviews(iid,uid);
        CREATE INDEX review_date ON reviews(date);
        UPDATE users SET n_reviews=(SELECT COUNT(*) FROM reviews WHERE reviews.uid=users.uid);
        UPDATE businesses SET n_reviews=(SELECT COUNT(*) FROM reviews WHERE reviews.iid=businesses.iid);
        CREATE INDEX user_activity ON users(n_reviews DESC, user_id);
        CREATE INDEX user_demo ON users(ABS(n_reviews-50),user_id,name,n_reviews) WHERE n_reviews>0 AND has_profile=1;
        CREATE INDEX business_city ON businesses(city,state);
        ANALYZE;
    ''')
    # Manifest lưu quy mô, hash nguồn và phạm vi huấn luyện để audit.
    manifest = {'version': 1, 'sources': signature, 'audit': audit, 'users': len(user_ids), 'items': len(item_ids), 'training_rows': stats['imported'], 'sampling': 'none', 'repeat_policy': 'Every valid source review is retained, including repeated user/item pairs.', 'training_scope': 'all valid reviews; deployment model, not a held-out evaluation'}
    # Chạy câu lệnh sql trên `db` với `'INSERT INTO metadata VALUES(?,?)'`.
    db.execute('INSERT INTO metadata VALUES(?,?)', ('manifest', json.dumps(manifest)))
    # Lưu giao dịch hiện tại trên `db`.
    db.commit(); db.close()
    # Đổi tên hoặc thay thế tệp đích trên `temporary` với `destination`.
    temporary.replace(destination)
    # Ghi nội dung văn bản trên `destination.parent / 'data_manifest.json'` với `json.dumps(manifest, indent=2)`.
    (destination.parent / 'data_manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    # Trả về `manifest` (thông tin tổng hợp của dữ liệu) cho nơi gọi.
    return manifest
