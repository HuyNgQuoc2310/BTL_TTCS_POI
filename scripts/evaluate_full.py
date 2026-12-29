"""Temporal evaluation trained on the full source, with a fixed sampled user panel."""
# Nạp `argparse` để dùng trong tệp này.
import argparse
# Lấy `Counter` từ mô-đun `collections`.
from collections import Counter
# Nạp `hashlib` để dùng trong tệp này.
import hashlib
# Nạp `numba` để dùng trong tệp này.
import numba
# Nạp `json` để dùng trong tệp này.
import json
# Lấy `Path` từ mô-đun `pathlib`.
from pathlib import Path
# Nạp `sqlite3` để dùng trong tệp này.
import sqlite3
# Lấy `closing` từ mô-đun `contextlib`.
from contextlib import closing
# Nạp `time` để dùng trong tệp này.
import time
# Nạp `platform` để dùng trong tệp này.
import platform
# Nạp `numpy` với tên `np` để dùng trong tệp này.
import numpy as np
# Lấy `DB_PATH` từ mô-đun `src.poi_recommender.full_data`.
from src.poi_recommender.full_data import DB_PATH
# Lấy `FullDemoEngine` từ mô-đun `src.poi_recommender.full_demo`.
from src.poi_recommender.full_demo import FullDemoEngine
# Lấy `train_epoch` từ mô-đun `src.poi_recommender.models.full_mf`.
from src.poi_recommender.models.full_mf import train_epoch
# Lấy `ranking_metrics` từ mô-đun `src.poi_recommender.metrics`.
from src.poi_recommender.metrics import ranking_metrics

# Lưu đường dẫn từ `'results/full_evaluation'` vào `OUT`.
OUT = Path('results/full_evaluation')


# Huấn luyện các mô hình tại mốc thời gian đang đánh giá.
def fit_engine(source, cutoff, seed, epochs=15):
    # Lưu kết quả của `__new__()` vào `engine`.
    engine = FullDemoEngine.__new__(FullDemoEngine)
    # Lưu kết quả của `connect()` vào `engine.db`.
    engine.db = sqlite3.connect(':memory:')
    # Lưu `sqlite3.Row` vào `engine.db.row_factory`.
    engine.db.row_factory = sqlite3.Row
    # Chạy câu lệnh sql trên `engine.db` với `'ATTACH DATABASE ? AS source'`.
    engine.db.execute('ATTACH DATABASE ? AS source', (str(source.resolve()),))
    # ISO timestamp comes from SQLite, never from HTTP or user-controlled SQL.
    engine.db.execute('CREATE TEMP VIEW reviews AS SELECT * FROM source.reviews WHERE date < '+repr(cutoff))
    # Chạy câu lệnh sql trên `engine.db` với `'CREATE TEMP VIEW users AS SELECT * FROM source.users'`.
    engine.db.execute('CREATE TEMP VIEW users AS SELECT * FROM source.users')
    # Lưu `engine.db.execute('SELECT COUNT(*) FROM reviews').fetchone()[0]` vào `n`.
    n = engine.db.execute('SELECT COUNT(*) FROM reviews').fetchone()[0]
    # Lưu `engine.db.execute('SELECT MAX(uid)+1 FROM source.users').fetchone()[0]` vào `nu`.
    nu = engine.db.execute('SELECT MAX(uid)+1 FROM source.users').fetchone()[0]
    # Lưu `engine.db.execute('SELECT MAX(iid)+1 FROM source.businesses').fetchone()[0]` vào `ni`.
    ni = engine.db.execute('SELECT MAX(iid)+1 FROM source.businesses').fetchone()[0]
    # Lưu `(np.empty(n, np.int32), np.empty(n, np.int32), np.empty(n, np.float32))` vào `users` (người dùng), `items` (địa điểm), `ratings` (điểm đánh giá).
    users, items, ratings = np.empty(n,np.int32),np.empty(n,np.int32),np.empty(n,np.float32)
    # Lưu kết quả của `execute()` vào `cursor` (con trỏ truy vấn).
    cursor=engine.db.execute('SELECT uid,iid,stars FROM reviews ORDER BY rid')
    # Lưu `0` vào `offset` (vị trí ghi tiếp theo).
    offset=0
    # Tiếp tục khi còn `batch` (lô dữ liệu) đọc được từ nguồn.
    while batch:=cursor.fetchmany(100000):
        # Lưu mảng NumPy từ `batch` vào `a`.
        a=np.asarray(batch); end=offset+len(a)
        # Lưu `(a[:, 0], a[:, 1], a[:, 2])` vào `users[offset:end]`, `items[offset:end]`, `ratings[offset:end]`.
        users[offset:end],items[offset:end],ratings[offset:end]=a[:,0],a[:,1],a[:,2]
        # Lưu `end` vào `offset` (vị trí ghi tiếp theo).
        offset=end
    # Lưu kết quả của `default_rng()` vào `rng` (bộ sinh số ngẫu nhiên).
    rng=np.random.default_rng(seed)
    # Lưu kết quả của `astype()` vào `engine.p`.
    engine.p=rng.normal(0,.1,(nu,10)).astype(np.float32)
    # Lưu kết quả của `astype()` vào `engine.q`.
    engine.q=rng.normal(0,.1,(ni,10)).astype(np.float32)
    # Lưu `(np.zeros(nu, np.float32), np.zeros(ni, np.float32))` vào `engine.bu`, `engine.bi`.
    engine.bu,engine.bi=np.zeros(nu,np.float32),np.zeros(ni,np.float32)
    # Lưu số thực từ `ratings.mean(dtype=np.float64)` vào `engine.mu`.
    engine.mu=float(ratings.mean(dtype=np.float64))
    # Lưu kết quả của `arange()` vào `order` (thứ tự duyệt).
    order=np.arange(n,dtype=np.int32)
    # Duyệt kết quả của `range()` và nhận `epoch` (vòng học) ở mỗi lượt.
    for epoch in range(epochs):
        # Xáo trộn thứ tự tại chỗ trên `rng` với `order`.
        rng.shuffle(order)
        # Gọi `train_epoch()` để thực hiện thao tác tại đây.
        train_epoch(users,items,ratings,order,engine.p,engine.q,engine.bu,engine.bi,engine.mu,.01,.05)
    # Lưu kết quả của `bincount()` vào `counts` (các bộ đếm).
    counts=np.bincount(items,minlength=ni)
    # Lưu bảng tra cứu được tạo từ các cặp khóa và giá trị vào `engine.metadata`.
    engine.metadata={r['iid']:dict(r) for r in engine.db.execute('SELECT * FROM source.businesses')}
    # Duyệt kết quả của `items()` và nhận `i`, `row` (bản ghi) ở mỗi lượt.
    for i,row in engine.metadata.items():
        # Lưu số nguyên từ `counts[i]` vào `row['n_reviews']`.
        row['n_reviews']=int(counts[i])
    # Lưu bảng tra cứu theo các khóa liệt kê bên dưới vào `engine.info`.
    engine.info={'models':['Popularity','UserBasedCF','MatrixFactorization','GeoHybrid']}
    # Lưu bảng tra cứu rỗng vào `engine._neighbor_cache`.
    engine._neighbor_cache={}
    # Trả về `(engine, n)` cho nơi gọi.
    return engine,n


# Chọn các đánh giá mục tiêu trong cửa sổ thời gian chỉ định.
def target_panel(source, start, end, size, seed):
    # Dùng `closing(sqlite3.connect(source))` trong khối rồi tự động kết thúc ngữ cảnh.
    with closing(sqlite3.connect(source)) as db:
        # One latest review per user; ties resolved by source row ID.
        clause='date>=?' + (' AND date<?' if end else '')
        # Lưu `[start] + ([end] if end else [])` vào `params` (cấu hình).
        params=[start]+([end] if end else [])
        # Lưu kết quả của `execute()` vào `cursor` (con trỏ truy vấn).
        cursor=db.execute('SELECT uid,iid,stars,date,rid FROM reviews WHERE '+clause+' ORDER BY date,rid',params)
        # Lưu bảng tra cứu rỗng vào `latest` (đánh giá gần nhất của từng người).
        latest={}
        # Duyệt `cursor` (con trỏ truy vấn) và nhận `row` (bản ghi) ở mỗi lượt.
        for row in cursor:
            # Lưu `row` (bản ghi) vào `latest[row[0]]`.
            latest[row[0]]=row
        # Lưu danh sách tạo từ các phần tử thỏa điều kiện bên dưới vào `positive`.
        positive=[r for r in latest.values() if r[2]>=4]
        # Deterministic panel sampled before scoring, not by favorable results.
        positive.sort(key=lambda r:hashlib.sha256(f'{seed}:{r[0]}'.encode()).digest())
        # Lưu bảng tra cứu được tạo từ các cặp khóa và giá trị vào `ids`.
        ids={r[0]:r[1] for r in db.execute('SELECT uid,user_id FROM users')}
        # Lưu bảng tra cứu được tạo từ các cặp khóa và giá trị vào `items` (địa điểm).
        items={r[0]:r[1] for r in db.execute('SELECT iid,business_id FROM businesses')}
    # Trả về giá trị tính từ biểu thức bên dưới cho nơi gọi.
    return [(ids[r[0]],items[r[1]]) for r in positive[:size]],dict(latest_users=len(latest),positive_users=len(positive),sampled_positive_users=min(size,len(positive)),sampling_seed=seed)


# Chấm cùng tập mục tiêu bằng từng mô hình.
def score_panel(engine,panel,models):
    # Lưu bảng tra cứu được tạo từ các cặp khóa và giá trị vào `totals`.
    totals={m:Counter() for m in models}
    # Lưu bộ đếm vào `counts` (các bộ đếm).
    counts=Counter(panel_users=len(panel))
    # Duyệt kết quả của `enumerate()` và nhận `index`, `user` (người dùng), `target` (mục tiêu) ở mỗi lượt.
    for index,(user,target) in enumerate(panel,1):
        # Lưu dòng tiếp theo từ truy vấn vào `profile`.
        profile=engine.db.execute('SELECT uid FROM users WHERE user_id=? AND has_profile=1',(user,)).fetchone()
        # Xét trường hợp `profile is None` trước khi chạy nhánh này.
        if profile is None:
            # Cộng thêm `1` vào `counts['missing_profile']`.
            counts['missing_profile']+=1;continue
        # Lưu toàn bộ dòng truy vấn vào `seen` (đã đánh giá).
        seen=engine.db.execute('SELECT DISTINCT iid FROM reviews WHERE uid=?',(profile[0],)).fetchall()
        # Xử lý trường hợp `seen` (đã đánh giá) rỗng hoặc có giá trị sai.
        if not seen:
            # Cộng thêm `1` vào `counts['cold_user']`.
            counts['cold_user']+=1;continue
        # Xét trường hợp `target in {engine.metadata[r[0]]['business_id'] for r in seen}` trước khi chạy nhánh này.
        if target in {engine.metadata[r[0]]['business_id'] for r in seen}:
            # Cộng thêm `1` vào `counts['repeat_target']`.
            counts['repeat_target']+=1;continue
        # Lưu bảng tra cứu rỗng vào `successful`.
        successful={}
        # Thử thực hiện khối này để có thể xử lý các ngoại lệ ở nhánh bên dưới.
        try:
            # Duyệt `models` (mô hình) và nhận `model` (mô hình) ở mỗi lượt.
            for model in models:
                # Lưu kết quả của `recommend()` vào `successful[model]`.
                successful[model]=engine.recommend(user,model,20)
        # Xử lý ngoại lệ `ValueError` trong khối thử.
        except ValueError:
            # Cộng thêm `1` vào `counts['missing_city']`.
            counts['missing_city']+=1;continue
        # Cộng thêm `1` vào `counts['eligible']`.
        counts['eligible']+=1
        # Lưu kết quả của `next()` vào `example`.
        example=next(iter(successful.values()))
        # Lưu kết quả của `next()` vào `target_meta`.
        target_meta=next((r for r in engine.metadata.values() if r['business_id']==target),None)
        # Lưu giá trị được chọn theo điều kiện trên dòng này vào `target_location`.
        target_location=(target_meta['city'].strip().casefold(),target_meta['state'].strip().casefold()) if target_meta else None
        # Lưu kết quả của `tuple()` vào `user_location`.
        user_location=tuple(part.strip().casefold() for part in example['city'].rsplit(', ',1))
        # Xét trường hợp thỏa điều kiện bên dưới trước khi chạy nhánh này.
        if target_meta and target_meta['n_reviews']>0 and target_location==user_location:
            # Cộng thêm `1` vào `counts['covered']`.
            counts['covered']+=1
        # Duyệt kết quả của `items()` và nhận `model` (mô hình), `result` ở mỗi lượt.
        for model,result in successful.items():
            # Lưu danh sách tạo bằng cách duyệt nguồn dữ liệu vào `ranked`.
            ranked=[r['business_id'] for r in result['recommendations']]
            # Xử lý trường hợp `ranked` rỗng hoặc có giá trị sai.
            if not ranked: counts['empty_'+model]+=1
            # Duyệt `(5, 10, 20)` và nhận `k` ở mỗi lượt.
            for k in (5,10,20):
                # Gọi `update()` để thực hiện thao tác tại đây.
                totals[model].update(ranking_metrics(ranked,{target},k))
        # Xét trường hợp `index % 100 == 0` trước khi chạy nhánh này.
        if index%100==0: print(f'Evaluated {index}/{len(panel)} panel users',flush=True)
    # Xử lý trường hợp `counts['eligible']` rỗng hoặc có giá trị sai.
    if not counts['eligible']:raise ValueError('No eligible users')
    # Trả về giá trị tính từ biểu thức bên dưới cho nơi gọi.
    return {m:{key:value/counts['eligible'] for key,value in sums.items()} for m,sums in totals.items()},dict(counts)


# Đánh giá trên các cửa sổ thời gian và lưu kết quả.
def main():
    # Lưu kết quả của `ArgumentParser()` vào `parser` (bộ đọc tham số dòng lệnh).
    parser=argparse.ArgumentParser(description=__doc__)
    # Khai báo một tùy chọn dòng lệnh trên `parser` với `'--validation-users'`.
    parser.add_argument('--validation-users',type=int,default=1500)
    # Khai báo một tùy chọn dòng lệnh trên `parser` với `'--test-users'`.
    parser.add_argument('--test-users',type=int,default=2000)
    # Lưu tham số đọc được từ dòng lệnh vào `args` (tham số dòng lệnh).
    args=parser.parse_args()
    # Xét trường hợp `min(args.validation_users, args.test_users) < 1` trước khi chạy nhánh này.
    if min(args.validation_users,args.test_users)<1:parser.error('Panel sizes must be positive')
    # Tạo thư mục đầu ra trên `OUT`.
    OUT.mkdir(parents=True,exist_ok=True)
    # Dùng `closing(sqlite3.connect(DB_PATH))` trong khối rồi tự động kết thúc ngữ cảnh.
    with closing(sqlite3.connect(DB_PATH)) as db:
        # Lưu `db.execute('SELECT COUNT(*) FROM reviews').fetchone()[0]` vào `n`.
        n=db.execute('SELECT COUNT(*) FROM reviews').fetchone()[0]
        # Lưu danh sách tạo bằng cách duyệt nguồn dữ liệu vào `boundaries`.
        boundaries=[db.execute('SELECT date FROM reviews ORDER BY date LIMIT 1 OFFSET ?',(int(n*f),)).fetchone()[0] for f in (.7,.85)]
        # Lưu dữ liệu đọc từ chuỗi JSON từ `db.execute("SELECT value FROM metadata WHERE key='manifest'").fetchone()[0]` vào `manifest` (thông tin tổng hợp của dữ liệu).
        manifest=json.loads(db.execute("SELECT value FROM metadata WHERE key='manifest'").fetchone()[0])
    # Lưu kết quả của `target_panel()` vào `validation` (kiểm định), `val_selection`.
    validation,val_selection=target_panel(DB_PATH,boundaries[0],boundaries[1],args.validation_users,20261105)
    # Lưu kết quả của `target_panel()` vào `test` (kiểm thử), `test_selection`.
    test,test_selection=target_panel(DB_PATH,boundaries[1],None,args.test_users,20261106)
    # Lưu bảng tra cứu vào `setup`.
    setup=dict(total_reviews=n,validation_start=boundaries[0],test_start=boundaries[1],validation_panel=val_selection,test_panel=test_selection,source_sha256=manifest['audit']['reviews']['sha256'],mf_params=dict(factors=10,epochs=15,learning_rate=.01,regularization=.05),runtime=dict(python=platform.python_version(),numpy=np.__version__,numba=numba.__version__),note='All source reviews define the temporal split; train includes ALL reviews before cutoff. Evaluation uses a fixed uniform hash-sampled panel of positive-latest users, not every test user. No filtering by whether target can be recommended.',seeds=[42,43,44])
    # In thông tin tiến độ hoặc kết quả với `'Training validation model on complete temporal train...'`.
    print('Training validation model on complete temporal train...',flush=True)
    # Lưu kết quả của `fit_engine()` vào `engine`, `setup['validation_train_rows']`.
    engine,setup['validation_train_rows']=fit_engine(DB_PATH,boundaries[0],42)
    # Lưu danh sách rỗng vào `trials`.
    trials=[]
    # Duyệt `(0.25, 0.5)` và nhận `weight` (trọng số) ở mỗi lượt.
    for weight in (.25,.5):
        # Duyệt `(5.0, 20.0)` và nhận `bandwidth` ở mỗi lượt.
        for bandwidth in (5.,20.):
            # Lưu `(weight, bandwidth)` vào `engine.geo_weight`, `engine.bandwidth_km`.
            engine.geo_weight,engine.bandwidth_km=weight,bandwidth
            # Lưu kết quả của `score_panel()` vào `scores` (điểm), `coverage`.
            scores,coverage=score_panel(engine,validation,['GeoHybrid'])
            # Thêm phần tử vào cuối danh sách trên `trials`.
            trials.append(dict(geo_weight=weight,bandwidth_km=bandwidth,ndcg_at_10=scores['GeoHybrid']['ndcg_at_10']))
            # In thông tin tiến độ hoặc kết quả với `'Validation'`.
            print('Validation',trials[-1],flush=True)
    # Lưu giá trị lớn nhất từ `trials` vào `best`.
    best=max(trials,key=lambda r:r['ndcg_at_10'])
    # Lưu bảng tra cứu được tạo từ các cặp khóa và giá trị vào `setup['selected_geo']`.
    setup['selected_geo']={k:best[k] for k in ('geo_weight','bandwidth_km')}
    # Lưu `coverage` vào `setup['validation_counts']`.
    setup['validation_counts']=coverage
    # Ghi nội dung văn bản trên `OUT / 'validation.json'` với `json.dumps(dict(setup=setup, trials=trials), indent=2)`.
    (OUT/'validation.json').write_text(json.dumps(dict(setup=setup,trials=trials),indent=2),encoding='utf-8')
    # Đóng tài nguyên trên `engine.db`.
    engine.db.close();del engine
    # Lưu danh sách rỗng vào `runs`.
    runs=[]
    # Duyệt `setup['seeds']` và nhận `seed` (hạt giống ngẫu nhiên) ở mỗi lượt.
    for seed in setup['seeds']:
        # In thông tin tiến độ hoặc kết quả với `f'Training test model with seed {seed} on all pre-test reviews...'`.
        print(f'Training test model with seed {seed} on all pre-test reviews...',flush=True)
        # Lưu kết quả của `fit_engine()` vào `engine`, `setup['test_train_rows']`.
        engine,setup['test_train_rows']=fit_engine(DB_PATH,boundaries[1],seed)
        # Lưu `(best['geo_weight'], best['bandwidth_km'])` vào `engine.geo_weight`, `engine.bandwidth_km`.
        engine.geo_weight,engine.bandwidth_km=best['geo_weight'],best['bandwidth_km']
        # Lưu giá trị được chọn theo điều kiện trên dòng này vào `models` (mô hình).
        models=engine.info['models'] if seed==42 else ['MatrixFactorization','GeoHybrid']
        # Lưu kết quả của `score_panel()` vào `metrics` (chỉ số đánh giá), `counts` (các bộ đếm).
        metrics,counts=score_panel(engine,test,models)
        # Thêm phần tử vào cuối danh sách trên `runs` với `dict(seed=seed, metrics=metrics, counts=counts)`.
        runs.append(dict(seed=seed,metrics=metrics,counts=counts))
        # Đóng tài nguyên trên `engine.db`.
        engine.db.close();del engine
        # Ghi nội dung văn bản trên `OUT / 'progress.json'` với `json.dumps(dict(setup=setup, runs=runs), indent=2)`.
        (OUT/'progress.json').write_text(json.dumps(dict(setup=setup,runs=runs),indent=2),encoding='utf-8')
    # Lưu bảng tra cứu rỗng vào `summary`.
    summary={}
    # Duyệt `runs[0]['metrics']` và nhận `model` (mô hình) ở mỗi lượt.
    for model in runs[0]['metrics']:
        # Lưu danh sách tạo từ các phần tử thỏa điều kiện bên dưới vào `values`.
        values=[r['metrics'][model] for r in runs if model in r['metrics']]
        # Lưu bảng tra cứu được tạo từ các cặp khóa và giá trị vào `summary[model]`.
        summary[model]={key:dict(mean=float(np.mean([v[key] for v in values])),std=float(np.std([v[key] for v in values],ddof=1)) if len(values)>1 else 0.) for key in values[0]}
    # Lưu bảng tra cứu vào `result`.
    result=dict(setup=setup,runs=runs,summary=summary)
    # Ghi nội dung văn bản trên `OUT / 'experiment.json'` với `json.dumps(result, indent=2)`.
    (OUT/'experiment.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    # In thông tin tiến độ hoặc kết quả với `'Full-source temporal evaluation complete:'`.
    print('Full-source temporal evaluation complete:',OUT,flush=True)


# Xét trường hợp `__name__ == '__main__'` trước khi chạy nhánh này.
if __name__=='__main__':main()
