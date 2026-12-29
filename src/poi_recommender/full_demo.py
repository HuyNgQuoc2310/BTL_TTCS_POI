"""Read full histories from SQLite and serve a saved all-review MF model."""
# Lấy `Counter` từ mô-đun `collections`.
from collections import Counter
# Nạp `json` để dùng trong tệp này.
import json
# Nạp `math` để dùng trong tệp này.
import math
# Nạp `sqlite3` để dùng trong tệp này.
import sqlite3
# Nạp `numpy` với tên `np` để dùng trong tệp này.
import numpy as np
# Lấy `DB_PATH`, `source_signature` từ mô-đun `.full_data`.
from .full_data import DB_PATH, source_signature
# Lấy `RESULTS_DIR` từ mô-đun `.config`.
from .config import RESULTS_DIR
# Lấy `location_display`, `state_display`, `translate_categories` từ mô-đun `.localization`.
from .localization import location_display, state_display, translate_categories
# Lấy `UserBasedCFRecommender` từ mô-đun `.models.user_cf`.
from .models.user_cf import UserBasedCFRecommender


# Dùng SQLite và trọng số MF toàn bộ dữ liệu để phục vụ demo.
class FullDemoEngine:
    # Khởi tạo dữ liệu và cấu hình mà đối tượng dùng trong các lần gọi sau.
    def __init__(self, db_path=DB_PATH):
        # Engine phục vụ web demo bằng SQLite và checkpoint MF đã huấn luyện.
        if not db_path.exists() or not (db_path.parent / 'mf_full.npz').exists():
            # Dừng nhánh hiện tại và báo lỗi với thông báo bên dưới.
            raise ValueError('Run python -m scripts.prepare_full once before opening the full-data demo.')
        # Lưu kết quả của `connect()` vào thuộc tính `db` (kết nối cơ sở dữ liệu).
        self.db = sqlite3.connect(db_path)
        # Lưu `sqlite3.Row` vào `self.db.row_factory`.
        self.db.row_factory = sqlite3.Row
        # Đọc manifest để xác nhận database khớp bộ JSON nguồn.
        manifest = json.loads(self.db.execute("SELECT value FROM metadata WHERE key='manifest'").fetchone()[0])
        # Xét trường hợp `manifest['sources'] != source_signature()` trước khi chạy nhánh này.
        if manifest['sources'] != source_signature():
            # Dừng nhánh hiện tại và báo lỗi với thông báo bên dưới.
            raise ValueError('Source files changed. Rebuild in a new output directory before using this model.')
        # Lưu dữ liệu đọc từ chuỗi JSON từ `(db_path.parent / 'training.json').read_text(encoding='utf-8')` vào `training` (huấn luyện).
        training = json.loads((db_path.parent / 'training.json').read_text(encoding='utf-8'))
        # Xét trường hợp `training['source_sha256'] != manifest['audit']['reviews']['sha256']` trước khi chạy nhánh này.
        if training['source_sha256'] != manifest['audit']['reviews']['sha256']:
            # Dừng nhánh hiện tại và báo lỗi `ValueError('Checkpoint and database do not match')`.
            raise ValueError('Checkpoint and database do not match')
        # Tải vector và bias MF, không huấn luyện lại khi mở website.
        with np.load(db_path.parent / 'mf_full.npz', allow_pickle=False) as data:
            # Lưu `(data['user_factors'], data['item_factors'])` vào thuộc tính `p`, thuộc tính `q`.
            self.p, self.q = data['user_factors'], data['item_factors']
            # Lưu `(data['user_bias'], data['item_bias'])` vào thuộc tính `bu` (độ lệch người dùng), thuộc tính `bi` (độ lệch địa điểm).
            self.bu, self.bi = data['user_bias'], data['item_bias']
            # Lưu số thực từ `data['global_mean']` vào thuộc tính `mu` (điểm trung bình toàn bộ).
            self.mu = float(data['global_mean'])
        # Dictionary metadata giúp đổi iid thành tên, thành phố và tọa độ.
        self.metadata = {r['iid']: dict(r) for r in self.db.execute('SELECT * FROM businesses')}
        # Chạy câu lệnh sql trên `self.db`.
        self.db.execute('CREATE INDEX IF NOT EXISTS user_demo ON users(ABS(n_reviews-50),user_id,name,n_reviews) WHERE n_reviews>0 AND has_profile=1')
        # Lưu giao dịch hiện tại trên `self.db`.
        self.db.commit()
        # Lưu `(0.5, 5.0)` vào thuộc tính `geo_weight`, thuộc tính `bandwidth_km`.
        self.geo_weight,self.bandwidth_km=.5,5.
        # Lưu `RESULTS_DIR / 'full_evaluation/validation.json'` vào `validation_path`.
        validation_path=RESULTS_DIR/'full_evaluation/validation.json'
        # Xét trường hợp `validation_path.exists()` trước khi chạy nhánh này.
        if validation_path.exists():
            # Lưu `json.loads(validation_path.read_text(encoding='utf-8'))['setup']` vào `validated`.
            validated=json.loads(validation_path.read_text(encoding='utf-8'))['setup']
            # Xét trường hợp `validated['source_sha256'] == manifest['audit']['reviews']['sha256']` trước khi chạy nhánh này.
            if validated['source_sha256']==manifest['audit']['reviews']['sha256']:
                # Lưu `validated['selected_geo']['geo_weight']` vào thuộc tính `geo_weight`.
                self.geo_weight=validated['selected_geo']['geo_weight']
                # Lưu `validated['selected_geo']['bandwidth_km']` vào thuộc tính `bandwidth_km`.
                self.bandwidth_km=validated['selected_geo']['bandwidth_km']
        # Lưu bảng tra cứu vào thuộc tính `info`.
        self.info = dict(mode='full', sample_reviews=manifest['training_rows'], train_interactions=manifest['training_rows'], users=self.db.execute('SELECT COUNT(*) FROM users INDEXED BY user_demo WHERE n_reviews>0 AND has_profile=1').fetchone()[0], places=len(self.metadata), test_start=None, selected={'MatrixFactorization': training['params'], 'GeoHybrid': {'geo_weight': .5, 'bandwidth_km': 5.}, 'UserBasedCF': {'neighbors':10,'max_candidate_neighbors':200,'repeated_ratings':'mean per user/item'}}, seed=training['params']['seed'], models=['Popularity','UserBasedCF','MatrixFactorization','GeoHybrid'], sources=list(manifest['sources']), scope_note='Mô hình demo học trên TOÀN BỘ review hợp lệ, gồm cả các mốc thời gian từng dùng làm test. Không dùng kết quả demo này để tính độ chính xác test; bảng báo cáo 300.000 review là thí nghiệm riêng.', audit=manifest['audit']['reviews'])
        # Lưu bảng tra cứu rỗng vào thuộc tính `_neighbor_cache`.
        self._neighbor_cache = {}
        # Lưu bảng tra cứu theo các khóa liệt kê bên dưới vào `self.info['selected']['GeoHybrid']`.
        self.info['selected']['GeoHybrid']={'geo_weight':self.geo_weight,'bandwidth_km':self.bandwidth_km}
        # Lưu giá trị tính từ biểu thức bên dưới vào `self.info['scope_note']`.
        self.info['scope_note']='Checkpoint demo học mọi review hợp lệ. Thực nghiệm đánh giá riêng học mọi review trước mốc và chấm nhóm người test được chọn cố định; xem results/full_evaluation. Không dùng checkpoint demo để tính độ chính xác test.'
        # In thông tin tiến độ hoặc kết quả với `f"Loaded all-review checkpoint: {manifest['training_rows']:,} training reviews."`.
        print(f"Loaded all-review checkpoint: {manifest['training_rows']:,} training reviews.", flush=True)

    # Tìm hồ sơ Yelp theo tên hoặc mã người dùng.
    def search_users(self, query=''):
        # Lưu kết quả của `strip()` vào `query`.
        query = query.strip()
        # Lưu `'n_reviews>0 AND has_profile=1'` vào `clause`.
        clause = 'n_reviews>0 AND has_profile=1'
        # Lưu danh sách rỗng vào `params` (cấu hình).
        params = []
        # Xét trường hợp `query` trước khi chạy nhánh này.
        if query:
            # Exact ID lookup avoids scanning for the common ID-search case.
            row = self.db.execute('SELECT user_id,name,n_reviews AS history_count FROM users WHERE user_id=? AND n_reviews>0 AND has_profile=1', (query,)).fetchone()
            # Xét trường hợp `row` trước khi chạy nhánh này.
            if row:
                # Trả về bảng tra cứu theo các khóa liệt kê bên dưới cho nơi gọi.
                return {'total': 1, 'users': [dict(row)]}
            # Cộng thêm `" AND (name LIKE ? ESCAPE '\\' OR user_id LIKE ? ESCAPE '\\')"` vào `clause`.
            clause += " AND (name LIKE ? ESCAPE '\\' OR user_id LIKE ? ESCAPE '\\')"
            # Lưu kết quả của `replace()` vào `escaped`.
            escaped = query.replace('\\','\\\\').replace('%','\\%').replace('_','\\_')
            # Lưu `[f'%{escaped}%', f'%{escaped}%']` vào `params` (cấu hình).
            params = [f'%{escaped}%', f'%{escaped}%']
        # Lưu giá trị được chọn theo điều kiện trên dòng này vào `total`.
        total = self.info['users'] if not query else self.db.execute('SELECT COUNT(*) FROM users INDEXED BY user_demo WHERE '+clause, params).fetchone()[0]
        # Prefer manageable ~50-review histories for the initial demo, without excluding anyone.
        rows = self.db.execute('SELECT user_id,name,n_reviews AS history_count FROM users INDEXED BY user_demo WHERE '+clause+' ORDER BY ABS(n_reviews-50),user_id LIMIT 80',params).fetchall()
        # Trả về bảng tra cứu theo các khóa liệt kê bên dưới cho nơi gọi.
        return {'total':total,'users':[dict(r) for r in rows]}

    # Tính điểm cho ứng viên dựa trên đánh giá của các láng giềng.
    def _cf_scores(self, uid, candidates):
        # Mỗi user có nhóm hàng xóm riêng, nên kết quả được cache theo uid.
        if uid not in self._neighbor_cache:
            # Tìm tối đa 200 user có nhiều business chung nhất.
            others = self.db.execute('''SELECT r.uid,COUNT(DISTINCT r.iid) overlap FROM reviews r
                JOIN (SELECT DISTINCT iid FROM reviews WHERE uid=?) target ON target.iid=r.iid
                WHERE r.uid<>? GROUP BY r.uid ORDER BY overlap DESC,r.uid LIMIT 200''',(uid,uid)).fetchall()
            # Lưu `[uid] + [r[0] for r in others]` vào `ids`.
            ids = [uid] + [r[0] for r in others]
            # Gộp review lặp cùng user-business bằng rating trung bình.
            rows = self.db.execute('SELECT uid,iid,AVG(stars) stars FROM reviews WHERE uid IN ('+','.join('?' for _ in ids)+') GROUP BY uid,iid',ids)
            # Lưu danh sách tạo bằng cách duyệt nguồn dữ liệu vào `data` (dữ liệu).
            data = [dict(user_id=str(r[0]),business_id=str(r[1]),stars=r[2]) for r in rows]
            # Lưu kết quả của `UserBasedCFRecommender()` vào `model` (mô hình).
            model = UserBasedCFRecommender(data,neighbors=10)
            # Xét trường hợp `len(self._neighbor_cache) >= 8` trước khi chạy nhánh này.
            if len(self._neighbor_cache)>=8:
                # Gọi `pop()` để thực hiện thao tác tại đây.
                self._neighbor_cache.pop(next(iter(self._neighbor_cache)))
            # Lưu `model` (mô hình) vào `self._neighbor_cache[uid]`.
            self._neighbor_cache[uid]=model
        # Trả về kết quả của `recommend()` cho nơi gọi.
        return self._neighbor_cache[uid].recommend(str(uid),20,{str(i) for i in candidates})

    # Xếp hạng các địa điểm ứng viên và lấy tối đa K kết quả.
    def recommend(self, user, model, k):
        # Hàm trung tâm: lấy lịch sử, tạo ứng viên, chấm điểm và trả Top-K.
        if model not in self.info['models'] or not 1 <= k <= 20:
            # Dừng nhánh hiện tại và báo lỗi `ValueError('Choose a supported model and K from 1 to 20.')`.
            raise ValueError('Choose a supported model and K from 1 to 20.')
        # Chỉ user có hồ sơ và lịch sử mới được cá nhân hóa.
        profile = self.db.execute('SELECT * FROM users WHERE user_id=? AND has_profile=1 AND n_reviews>0',(user,)).fetchone()
        # Xét trường hợp `profile is None` trước khi chạy nhánh này.
        if profile is None:
            # Dừng nhánh hiện tại và báo lỗi `ValueError('No matching Yelp user with review history.')`.
            raise ValueError('No matching Yelp user with review history.')
        # Lưu `profile['uid']` vào `uid` (chỉ số người dùng).
        uid=profile['uid']
        # Lấy lịch sử để loại business đã xem và suy ra khu vực chính.
        records=self.db.execute('SELECT iid,stars,date,review_id FROM reviews WHERE uid=? ORDER BY date DESC,rid DESC',(uid,)).fetchall()
        # Lưu tập hợp các giá trị duy nhất thu được khi duyệt dữ liệu vào `seen` (đã đánh giá).
        seen={r['iid'] for r in records}
        # Đếm review theo city/state rồi chọn nơi xuất hiện nhiều nhất.
        cities=Counter((self.metadata[r['iid']]['city'].strip().casefold(),self.metadata[r['iid']]['state'].strip().casefold()) for r in records if self.metadata[r['iid']]['city'].strip())
        # Xử lý trường hợp `cities` (các thành phố) rỗng hoặc có giá trị sai.
        if not cities:
            # Dừng nhánh hiện tại và báo lỗi `ValueError('This user has no valid city metadata to restrict recommendations.')`.
            raise ValueError('This user has no valid city metadata to restrict recommendations.')
        # Lưu `sorted(cities, key=lambda c: (-cities[c], c))[0]` vào `location` (khu vực).
        location=sorted(cities,key=lambda c:(-cities[c],c))[0]
        # Catalog ứng viên: có review, cùng thành phố và chưa từng được review.
        candidates=np.array([i for i,m in self.metadata.items() if m['n_reviews']>0 and (m['city'].strip().casefold(),m['state'].strip().casefold())==location and i not in seen],dtype=np.int32)
        # Định nghĩa hàm `clean` cho bước xử lý bên dưới.
        def clean(i):
            # Lưu bảng tra cứu được tạo từ các cặp khóa và giá trị vào `row` (bản ghi).
            row={key:value for key,value in self.metadata[int(i)].items() if key not in ('iid','n_reviews')}
            # Lưu kết quả của `translate_categories()` vào `row['categories_vi']`.
            row['categories_vi']=translate_categories(row.get('categories'))
            # Lưu kết quả của `state_display()` vào `row['state_display']`.
            row['state_display']=state_display(row.get('state'))
            # Lưu kết quả của `location_display()` vào `row['location_display']`.
            row['location_display']=location_display(row.get('city'),row.get('state'))
            # Duyệt `('latitude', 'longitude')` và nhận `key` ở mỗi lượt.
            for key in ('latitude','longitude'):
                # Lưu giá trị tra cứu hoặc giá trị mặc định từ `key` vào `val`.
                val=row.get(key)
                # Lưu giá trị được chọn theo điều kiện trên dòng này vào `row[key]`.
                row[key]=float(val) if isinstance(val,(int,float)) and math.isfinite(val) else None
            # Trả về `row` (bản ghi) cho nơi gọi.
            return row
        # Lưu bảng tra cứu rỗng vào `signals`.
        signals={}
        # Xét trường hợp `model == 'UserBasedCF'` trước khi chạy nhánh này.
        if model=='UserBasedCF':
            # UserCF dùng hàng xóm và rating hỗ trợ thay vì vector MF.
            ranking=[(int(i),score) for i,score in self._cf_scores(uid,candidates)][:k]
            # Lưu `self._neighbor_cache[uid]` vào `cf`.
            cf=self._neighbor_cache[uid]
            # Lưu kết quả của `_neighbors_for()` vào `neighbors` (láng giềng).
            neighbors=cf._neighbors_for(str(uid))
            # Duyệt `ranking` và nhận `i`, `_` ở mỗi lượt.
            for i,_ in ranking:
                # Lưu bảng tra cứu theo các khóa liệt kê bên dưới vào `signals[i]`.
                signals[i]={'supporting_neighbors':sum(str(i) in cf.ratings[n] for n,_ in neighbors)}
        # Xử lý trường hợp số phần tử từ `candidates` rỗng hoặc có giá trị sai.
        elif not len(candidates):
            # Lưu danh sách rỗng vào `ranking`.
            ranking=[]
        # Chạy nhánh còn lại của khối điều khiển.
        else:
            # Xét trường hợp `model == 'Popularity'` trước khi chạy nhánh này.
            if model=='Popularity':
                # Popularity dùng số review được tính trong SQLite.
                scores=np.array([self.metadata[int(i)]['n_reviews'] for i in candidates],float)
            # Chạy nhánh còn lại của khối điều khiển.
            else:
                # Lưu `self.mu + self.bu[uid] + self.bi[candidates] + self.q[candidates] @ self.p[uid]` vào `scores` (điểm).
                scores=self.mu+self.bu[uid]+self.bi[candidates]+self.q[candidates]@self.p[uid]
                # Lưu kết quả của `copy()` vào `mf_scores`.
                mf_scores=scores.copy()
                # Lưu `None` vào `geo` (điểm địa lý).
                geo=None
                # Xét trường hợp `model == 'GeoHybrid'` trước khi chạy nhánh này.
                if model=='GeoHybrid':
                    # GeoHybrid cộng thêm mức gần tới các điểm trong lịch sử.
                    def coords(i):
                        # Lưu kết quả của `clean()` vào `m`.
                        m=clean(i)
                        # Lưu `(m['latitude'], m['longitude'])` vào `a`, `b`.
                        a,b=m['latitude'],m['longitude']
                        # Trả về giá trị được chọn theo điều kiện trên dòng này cho nơi gọi.
                        return [a,b] if a is not None and b is not None and abs(a)<=90 and abs(b)<=180 else [np.nan,np.nan]
                    # Lưu kết quả của `radians()` vào `points`.
                    points=np.radians(np.array([coords(i) for i in candidates]))
                    # Lưu kết quả của `radians()` vào `history` (lịch sử).
                    history=np.radians(np.array([coords(i) for i in sorted(seen)]))
                    # Lưu `history[np.isfinite(history).all(axis=1)]` vào `history` (lịch sử).
                    history=history[np.isfinite(history).all(axis=1)]
                    # Xét trường hợp `len(history)` trước khi chạy nhánh này.
                    if len(history):
                        # Lưu mảng chứa toàn số 0 từ `len(points)` vào `geo` (điểm địa lý).
                        geo=np.zeros(len(points))
                        # Duyệt `history` (lịch sử) và nhận `point` ở mỗi lượt.
                        for point in history:
                            # Lưu `points - point` vào `d`.
                            d=points-point
                            # Lưu giá trị tính từ biểu thức bên dưới vào `a`.
                            a=np.sin(d[:,0]/2)**2+np.cos(points[:,0])*np.cos(point[0])*np.sin(d[:,1]/2)**2
                            # Lưu `6371.0088 * 2 * np.arcsin(np.sqrt(np.clip(a, 0, 1)))` vào `distance` (khoảng cách).
                            distance=6371.0088*2*np.arcsin(np.sqrt(np.clip(a,0,1)))
                            # Cộng thêm giá trị tính từ biểu thức bên dưới vào `geo` (điểm địa lý).
                            geo+=np.nan_to_num(np.exp(-distance/getattr(self,'bandwidth_km',5.)))/len(history)
                        # Lưu kết quả của `getattr()` vào `weight` (trọng số).
                        weight=getattr(self,'geo_weight',.5)
                        # Lưu `(1 - weight) * (np.clip(scores, 1, 5) - 1) / 4 + weight * geo` vào `scores` (điểm).
                        scores=(1-weight)*(np.clip(scores,1,5)-1)/4+weight*geo
            # Sắp giảm dần theo score, business_id dùng phá hòa ổn định.
            order=sorted(range(len(candidates)),key=lambda j:(-float(scores[j]),self.metadata[int(candidates[j])]['business_id']))[:k]
            # Lưu danh sách tạo bằng cách duyệt nguồn dữ liệu vào `ranking`.
            ranking=[(int(candidates[j]),float(scores[j])) for j in order]
            # Duyệt `order` (thứ tự duyệt) và nhận `j` ở mỗi lượt.
            for j in order:
                # Lưu số nguyên từ `candidates[j]` vào `i`.
                i=int(candidates[j])
                # Xét trường hợp `model == 'Popularity'` trước khi chạy nhánh này.
                if model=='Popularity':
                    # Lưu bảng tra cứu theo các khóa liệt kê bên dưới vào `signals[i]`.
                    signals[i]={'review_count':self.metadata[i]['n_reviews']}
                # Chạy nhánh còn lại của khối điều khiển.
                else:
                    # Lưu bảng tra cứu theo các khóa liệt kê bên dưới vào `signals[i]`.
                    signals[i]={'mf_prediction':float(mf_scores[j])}
                    # Xét trường hợp `model == 'GeoHybrid'` trước khi chạy nhánh này.
                    if model=='GeoHybrid':
                        # Xét trường hợp `geo is not None` trước khi chạy nhánh này.
                        if geo is not None:
                            # Lưu kết quả của `getattr()` vào `weight` (trọng số).
                            weight=getattr(self,'geo_weight',.5)
                            # Gọi `update()` để thực hiện thao tác tại đây.
                            signals[i].update(mf_component=float((1-weight)*(np.clip(mf_scores[j],1,5)-1)/4),geo_component=float(weight*geo[j]),geo_weight=weight,bandwidth_km=getattr(self,'bandwidth_km',5.))
                        # Chạy nhánh còn lại của khối điều khiển.
                        else:
                            # Lưu `'MF: không có tọa độ lịch sử hợp lệ'` vào `signals[i]['fallback']`.
                            signals[i]['fallback']='MF: không có tọa độ lịch sử hợp lệ'
        # Lưu danh sách tạo bằng cách duyệt nguồn dữ liệu vào `recs`.
        recs=[dict(clean(i),rank=rank,score=score,evidence=signals.get(i,{})) for rank,(i,score) in enumerate(ranking,1)]
        # Lưu danh sách tạo bằng cách duyệt nguồn dữ liệu vào `history` (lịch sử).
        history=[dict(clean(r['iid']),business_id=self.metadata[r['iid']]['business_id'],stars=r['stars'],date=r['date'],review_id=r['review_id']) for r in records]
        # Lưu kết quả của `next()` vào `city_meta`.
        city_meta=next(self.metadata[r['iid']] for r in records if (self.metadata[r['iid']]['city'].strip().casefold(),self.metadata[r['iid']]['state'].strip().casefold())==location)
        # Trả về bảng tra cứu theo các khóa liệt kê bên dưới cho nơi gọi.
        return {'user':{'user_id':user,'name':profile['name']},'model':model,'k':k,'city':f"{city_meta['city']}, {city_meta['state']}",'city_display':location_display(city_meta['city'],city_meta['state']),'candidate_count':len(candidates),'history':history,'recommendations':recs,'mode':'full'}

    # Cung cấp hồ sơ mẫu để mở nhanh các tình huống demo.
    def presets(self):
        # Xét trường hợp `hasattr(self, '_presets')` trước khi chạy nhánh này.
        if hasattr(self,'_presets'):return self._presets
        # Lưu danh sách rỗng vào `selected`.
        selected=[]
        # Duyệt `self.search_users()['users']` và nhận `row` (bản ghi) ở mỗi lượt.
        for row in self.search_users()['users']:
            # Lưu giá trị tính từ biểu thức bên dưới vào `uid` (chỉ số người dùng).
            uid=self.db.execute('SELECT uid FROM users WHERE user_id=?',(row['user_id'],)).fetchone()[0]
            # Lưu bộ đếm vào `locations`.
            locations=Counter((self.metadata[r[0]]['city'],self.metadata[r[0]]['state']) for r in self.db.execute('SELECT iid FROM reviews WHERE uid=?',(uid,)) if self.metadata[r[0]]['city'])
            # Xử lý trường hợp `locations` rỗng hoặc có giá trị sai.
            if not locations:continue
            # Lưu `max(locations.values()) / sum(locations.values())` vào `share`.
            share=max(locations.values())/sum(locations.values())
            # Lưu giá trị được chọn theo điều kiện trên dòng này vào `kind`.
            kind='Tập trung một thành phố' if share>=.8 else 'Hoạt động nhiều thành phố' if share<=.6 else None
            # Xét trường hợp `kind and (not any((r['label'] == kind for r in selected)))` trước khi chạy nhánh này.
            if kind and not any(r['label']==kind for r in selected):selected.append(dict(row,label=kind,dominant_city_share=share))
            # Xét trường hợp `len(selected) == 2` trước khi chạy nhánh này.
            if len(selected)==2:break
        # Lưu dòng tiếp theo từ truy vấn vào `low`.
        low=self.db.execute('SELECT user_id,name,n_reviews history_count FROM users INDEXED BY user_demo WHERE has_profile=1 AND n_reviews>0 AND n_reviews BETWEEN 2 AND 5 LIMIT 1').fetchone()
        # Xét trường hợp `low` trước khi chạy nhánh này.
        if low:selected.append(dict(low,label='Ít lịch sử'))
        # Lưu `selected` vào thuộc tính `_presets`.
        self._presets=selected
        # Trả về `selected` cho nơi gọi.
        return selected
