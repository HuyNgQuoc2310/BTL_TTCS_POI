"""Reproducible report experiment: python -m scripts.run_report."""
# Nạp `argparse` để dùng trong tệp này.
import argparse
# Nạp `csv` để dùng trong tệp này.
import csv
# Nạp `hashlib` để dùng trong tệp này.
import hashlib
# Nạp `json` để dùng trong tệp này.
import json
# Nạp `platform` để dùng trong tệp này.
import platform
# Lấy `Path` từ mô-đun `pathlib`.
from pathlib import Path
# Lấy `mean`, `stdev` từ mô-đun `statistics`.
from statistics import mean, stdev
# Nạp `numpy` với tên `np` để dùng trong tệp này.
import numpy as np
# Lấy `REVIEW_FILE`, `BUSINESS_FILE`, `PROCESSED_DIR`, `RESULTS_DIR` từ mô-đun `src.poi_recommender.config`.
from src.poi_recommender.config import REVIEW_FILE, BUSINESS_FILE, PROCESSED_DIR, RESULTS_DIR
# Lấy `load_reviews`, `load_business_metadata` từ mô-đun `src.poi_recommender.data_loader`.
from src.poi_recommender.data_loader import load_reviews, load_business_metadata
# Lấy `filter_interactions` từ mô-đun `src.poi_recommender.preprocessing`.
from src.poi_recommender.preprocessing import filter_interactions
# Lấy `chronological_split`, `evaluation_context` từ mô-đun `src.poi_recommender.protocol`.
from src.poi_recommender.protocol import chronological_split, evaluation_context
# Lấy `ranking_metrics` từ mô-đun `src.poi_recommender.metrics`.
from src.poi_recommender.metrics import ranking_metrics
# Lấy `PopularityRecommender` từ mô-đun `src.poi_recommender.models.popularity`.
from src.poi_recommender.models.popularity import PopularityRecommender
# Lấy `UserBasedCFRecommender` từ mô-đun `src.poi_recommender.models.user_cf`.
from src.poi_recommender.models.user_cf import UserBasedCFRecommender
# Lấy `MatrixFactorizationRecommender` từ mô-đun `src.poi_recommender.models.matrix_factorization`.
from src.poi_recommender.models.matrix_factorization import MatrixFactorizationRecommender
# Lấy `GeoHybridRecommender` từ mô-đun `src.poi_recommender.models.geo_hybrid`.
from src.poi_recommender.models.geo_hybrid import GeoHybridRecommender
# Lấy `write_recommendations`, `write_recommendation_map` từ mô-đun `src.poi_recommender.export`.
from src.poi_recommender.export import write_recommendations, write_recommendation_map


# Định nghĩa hàm `evaluate` cho bước xử lý bên dưới.
def evaluate(model, targets, allowed, ks=(5, 10, 20)):
    # Xử lý trường hợp `targets` (mục tiêu) rỗng hoặc có giá trị sai.
    if not targets:
        # Dừng nhánh hiện tại và báo lỗi `ValueError('No eligible positive targets; increase sample size')`.
        raise ValueError('No eligible positive targets; increase sample size')
    # Lưu danh sách rỗng vào `rows` (bản ghi).
    rows = []
    # Duyệt `targets` (mục tiêu) và nhận `target` (mục tiêu) ở mỗi lượt.
    for target in targets:
        # Lưu chuỗi từ `target['user_id']` vào `user` (người dùng).
        user = str(target['user_id'])
        # Lưu danh sách tạo bằng cách duyệt nguồn dữ liệu vào `ranking`.
        ranking = [item for item, _ in model.recommend(user, max(ks), allowed[user])]
        # Lưu bảng tra cứu rỗng vào `result`.
        result = {}
        # Duyệt `ks` và nhận `k` ở mỗi lượt.
        for k in ks:
            # Gọi `update()` để thực hiện thao tác tại đây.
            result.update(ranking_metrics(ranking, {str(target['business_id'])}, k))
        # Thêm phần tử vào cuối danh sách trên `rows` với `result`.
        rows.append(result)
    # Trả về bảng tra cứu được tạo từ các cặp khóa và giá trị cho nơi gọi.
    return {key: mean(row[key] for row in rows) for key in rows[0]}


# Tạo kết quả thực nghiệm và các tệp dùng trong báo cáo.
def main():
    # Lưu kết quả của `ArgumentParser()` vào `parser` (bộ đọc tham số dòng lệnh).
    parser = argparse.ArgumentParser(description=__doc__)
    # Khai báo một tùy chọn dòng lệnh trên `parser` với `'--max-reviews'`.
    parser.add_argument('--max-reviews', type=int, default=300000)
    # Khai báo một tùy chọn dòng lệnh trên `parser` với `'--seeds'`.
    parser.add_argument('--seeds', type=int, nargs='+', default=[42, 43, 44])
    # Lưu tham số đọc được từ dòng lệnh vào `args` (tham số dòng lệnh).
    args = parser.parse_args()
    # Xét trường hợp `args.max_reviews < 10 or len(set(args.seeds)) != len(args.seeds)` trước khi chạy nhánh này.
    if args.max_reviews < 10 or len(set(args.seeds)) != len(args.seeds):
        # Gọi `error()` để thực hiện thao tác tại đây.
        parser.error('Need at least 10 reviews and distinct seeds')
    # Lưu `RESULTS_DIR / 'report'` vào `out`.
    out = RESULTS_DIR / 'report'
    # Tạo thư mục đầu ra trên `out`.
    out.mkdir(parents=True, exist_ok=True)
    # Lưu kết quả của `stat()` vào `stat`.
    stat = REVIEW_FILE.stat()
    # Lưu giá trị tính từ biểu thức bên dưới vào `cache`.
    cache = PROCESSED_DIR / f'reviews_reservoir_{args.max_reviews}_seed42_{stat.st_size}_{stat.st_mtime_ns}.jsonl'
    # Xử lý trường hợp kết quả của `exists()` rỗng hoặc có giá trị sai.
    if not cache.exists():
        # In thông tin tiến độ hoặc kết quả với `'Creating reservoir sample; scanning source file.'`.
        print('Creating reservoir sample; scanning source file.', flush=True)
        # Lưu kết quả của `load_reviews()` vào `sampled`.
        sampled = load_reviews(REVIEW_FILE, args.max_reviews, random_seed=42)
        # Tạo thư mục đầu ra trên `cache.parent`.
        cache.parent.mkdir(parents=True, exist_ok=True)
        # Ghi nội dung văn bản trên `cache` với `''.join((json.dumps(r) + '\n' for r in sampled))`.
        cache.write_text(''.join(json.dumps(r) + '\n' for r in sampled), encoding='utf-8')
    # Lưu kết quả của `load_reviews()` vào `rows` (bản ghi).
    rows = load_reviews(cache, args.max_reviews, sampling='first')
    # One earliest observation per user/place: the task is discovering unseen POIs.
    unique = {}
    # Duyệt danh sách đã sắp xếp từ `rows` và nhận `row` (bản ghi) ở mỗi lượt.
    for row in sorted(rows, key=lambda r: (r['date'], r['stars'])):
        # Gọi `setdefault()` để thực hiện thao tác tại đây.
        unique.setdefault((row['user_id'], row['business_id']), row)
    # Lưu kết quả của `chronological_split()` vào `raw_train`, `validation` (kiểm định), `test` (kiểm thử).
    raw_train, validation, test = chronological_split(list(unique.values()))
    # Lưu kết quả của `filter_interactions()` vào `train` (huấn luyện).
    train = filter_interactions(raw_train, 2, 2)
    # Lưu kết quả của `load_business_metadata()` vào `metadata` (thông tin địa điểm).
    metadata = load_business_metadata(BUSINESS_FILE, {r['business_id'] for r in rows})
    # Lưu kết quả của `evaluation_context()` vào `val_targets`, `_`, `val_allowed`, `val_counts`.
    val_targets, _, val_allowed, val_counts = evaluation_context(train, validation, metadata)
    # In thông tin tiến độ hoặc kết quả với `f'Train={len(train)}, validation eligible={len(val_targets)}'`.
    print(f'Train={len(train)}, validation eligible={len(val_targets)}', flush=True)
    # Lưu danh sách rỗng vào `trials`.
    trials = []
    # Định nghĩa hàm `record` cho bước xử lý bên dưới.
    def record(name, params, model):
        # Lưu `evaluate(model, val_targets, val_allowed, (10,))['ndcg_at_10']` vào `score` (điểm).
        score = evaluate(model, val_targets, val_allowed, (10,))['ndcg_at_10']
        # Thêm phần tử vào cuối danh sách trên `trials` với `dict(model=name, params=params, validation_ndcg_at_10=score)`.
        trials.append(dict(model=name, params=params, validation_ndcg_at_10=score))
        # In thông tin tiến độ hoặc kết quả với `f'Validation {name} {params}: {score:.6f}'`.
        print(f'Validation {name} {params}: {score:.6f}', flush=True)
        # Trả về `score` (điểm) cho nơi gọi.
        return score
    # Lưu `[10, 30]` vào `cf_options`.
    cf_options = [10, 30]
    # Lưu danh sách tạo bằng cách duyệt nguồn dữ liệu vào `cf_scores`.
    cf_scores = [record('UserBasedCF', {'neighbors': n}, UserBasedCFRecommender(train, neighbors=n)) for n in cf_options]
    # Lưu `cf_options[int(np.argmax(cf_scores))]` vào `neighbors` (láng giềng).
    neighbors = cf_options[int(np.argmax(cf_scores))]
    # Lưu `[dict(factors=10, regularization=0.05), dict(factors=20, regularization=0.1)]` vào `mf_options`.
    mf_options = [dict(factors=10, regularization=.05), dict(factors=20, regularization=.1)]
    # Lưu danh sách tạo bằng cách duyệt nguồn dữ liệu vào `mf_models`.
    mf_models = [MatrixFactorizationRecommender(train, random_seed=42, **p) for p in mf_options]
    # Lưu danh sách tạo bằng cách duyệt nguồn dữ liệu vào `mf_scores`.
    mf_scores = [record('MatrixFactorization', p, model) for p, model in zip(mf_options, mf_models)]
    # Lưu số nguyên từ `np.argmax(mf_scores)` vào `best`.
    best = int(np.argmax(mf_scores))
    # Lưu danh sách tạo bằng cách duyệt nguồn dữ liệu vào `geo_options`.
    geo_options = [dict(geo_weight=w, bandwidth_km=b) for w in (.25, .5) for b in (5., 20.)]
    # Lưu danh sách tạo bằng cách duyệt nguồn dữ liệu vào `geo_scores`.
    geo_scores = [record('GeoHybrid', p, GeoHybridRecommender(mf_models[best], train, metadata, **p)) for p in geo_options]
    # Lưu `geo_options[int(np.argmax(geo_scores))]` vào `geo_params`.
    geo_params = geo_options[int(np.argmax(geo_scores))]
    # Lưu bảng tra cứu theo các khóa liệt kê bên dưới vào `selected`.
    selected = {'UserBasedCF': {'neighbors': neighbors}, 'MatrixFactorization': mf_options[best], 'GeoHybrid': geo_params}
    # Ghi nội dung văn bản trên `out / 'validation.json'` với `json.dumps({'trials': trials, 'selected': selected}, indent=2)`.
    (out / 'validation.json').write_text(json.dumps({'trials': trials, 'selected': selected}, indent=2), encoding='utf-8')
    # Test is evaluated only after all hyperparameters have been selected.
    final_train = filter_interactions(raw_train + validation, 2, 2)
    # Lưu kết quả của `evaluation_context()` vào `targets` (mục tiêu), `covered` (các mục tiêu có trong tập ứng viên), `allowed` (được phép xét), `counts` (các bộ đếm).
    targets, covered, allowed, counts = evaluation_context(final_train, test, metadata)
    # Lưu danh sách rỗng vào `results` (kết quả).
    results = []
    # Lưu bảng tra cứu theo các khóa liệt kê bên dưới vào `deterministic`.
    deterministic = {'Popularity': PopularityRecommender(final_train), 'UserBasedCF': UserBasedCFRecommender(final_train, neighbors=neighbors)}
    # Duyệt kết quả của `items()` và nhận `name`, `model` (mô hình) ở mỗi lượt.
    for name, model in deterministic.items():
        # Lưu kết quả của `evaluate()` vào `scores` (điểm).
        scores = evaluate(model, targets, allowed)
        # Duyệt `args.seeds` và nhận `seed` (hạt giống ngẫu nhiên) ở mỗi lượt.
        for seed in args.seeds:
            # Thêm phần tử vào cuối danh sách trên `results` với `dict(model=name, seed=seed, **scores)`.
            results.append(dict(model=name, seed=seed, **scores))
    # Duyệt `args.seeds` và nhận `seed` (hạt giống ngẫu nhiên) ở mỗi lượt.
    for seed in args.seeds:
        # In thông tin tiến độ hoặc kết quả với `f'Test MF and geographic hybrid, initialization seed={seed}'`.
        print(f'Test MF and geographic hybrid, initialization seed={seed}', flush=True)
        # Lưu kết quả của `MatrixFactorizationRecommender()` vào `mf`.
        mf = MatrixFactorizationRecommender(final_train, random_seed=seed, **mf_options[best])
        # Lưu kết quả của `GeoHybridRecommender()` vào `hybrid`.
        hybrid = GeoHybridRecommender(mf, final_train, metadata, **geo_params)
        # Duyệt `[('MatrixFactorization', mf), ('GeoHybrid', hybrid)]` và nhận `name`, `model` (mô hình) ở mỗi lượt.
        for name, model in [('MatrixFactorization', mf), ('GeoHybrid', hybrid)]:
            # Thêm phần tử vào cuối danh sách trên `results` với `dict(model=name, seed=seed, **evaluate(model, targets, allowed))`.
            results.append(dict(model=name, seed=seed, **evaluate(model, targets, allowed)))
        # Xét trường hợp `seed == args.seeds[0]` trước khi chạy nhánh này.
        if seed == args.seeds[0]:
            # Lưu kết quả của `next()` vào `demo_user`.
            demo_user = next((str(r['user_id']) for r in targets if hybrid.recommend(str(r['user_id']), 5, allowed[str(r['user_id'])])), None)
            # Xét trường hợp `demo_user` trước khi chạy nhánh này.
            if demo_user:
                # Lưu danh sách tạo bằng cách duyệt nguồn dữ liệu vào `demo`.
                demo = [dict(user_id=demo_user, model='GeoHybrid', rank=i, business_id=item, score=score, **metadata[item]) for i, (item, score) in enumerate(hybrid.recommend(demo_user, 5, allowed[demo_user]), 1)]
                # Gọi `write_recommendations()` để thực hiện thao tác tại đây.
                write_recommendations(demo, out / 'recommendations.csv')
                # Gọi `write_recommendation_map()` để thực hiện thao tác tại đây.
                write_recommendation_map(demo, out / 'recommendations_map.html')
    # Lưu bảng tra cứu rỗng vào `summary`.
    summary = {}
    # Duyệt `['Popularity', 'UserBasedCF', 'MatrixFactorization', 'GeoHybrid']` và nhận `name` ở mỗi lượt.
    for name in ['Popularity', 'UserBasedCF', 'MatrixFactorization', 'GeoHybrid']:
        # Lưu danh sách tạo từ các phần tử thỏa điều kiện bên dưới vào `subset`.
        subset = [r for r in results if r['model'] == name]
        # Lưu bảng tra cứu được tạo từ các cặp khóa và giá trị vào `summary[name]`.
        summary[name] = {key: {'mean': mean(r[key] for r in subset), 'std': stdev(r[key] for r in subset) if len(subset) > 1 else 0.0} for key in subset[0] if key not in ('model', 'seed')}
    # Lưu bảng tra cứu vào `details`.
    details = dict(sample_reviews=len(rows), unique_pairs=len(unique), raw_train=len(raw_train), validation=len(validation), test=len(test), tuning_train=len(train), final_train=len(final_train), train_end=max(r['date'] for r in raw_train), validation_start=min(r['date'] for r in validation), test_start=min(r['date'] for r in test), validation_counts=val_counts, test_counts=counts, coverage=len(covered)/len(targets), seeds=args.seeds, sampling_seed=42, selected=selected, sample_sha256=hashlib.sha256(cache.read_bytes()).hexdigest(), python=platform.python_version(), numpy=np.__version__)
    # Ghi nội dung văn bản trên `out / 'experiment.json'` với `json.dumps(dict(details=details, runs=results, summary=summary), indent=2)`.
    (out / 'experiment.json').write_text(json.dumps(dict(details=details, runs=results, summary=summary), indent=2), encoding='utf-8')
    # Dùng `(out / 'metrics.csv').open('w', newline='', encoding='utf-8-sig')` trong khối rồi tự động kết thúc ngữ cảnh.
    with (out / 'metrics.csv').open('w', newline='', encoding='utf-8-sig') as f:
        # Lưu kết quả của `DictWriter()` vào `writer`.
        writer = csv.DictWriter(f, fieldnames=list(results[0]))
        # Gọi `writeheader()` để thực hiện thao tác tại đây.
        writer.writeheader(); writer.writerows(results)
    # Lưu giá trị tính từ biểu thức bên dưới vào `lines`.
    lines = ['# Kết quả thực nghiệm', '', 'Sinh tự động bằng `python -m scripts.run_report`.', '', f"- Mẫu: {len(rows):,} review; {len(unique):,} cặp user–POI duy nhất.", f"- Train chọn tham số: {len(train):,}; train cuối (gộp train + validation rồi lọc): {len(final_train):,}.", f"- Validation bắt đầu: {details['validation_start']}; test bắt đầu: {details['test_start']}.", f"- Test đủ điều kiện: {len(targets):,}; target trong catalog ứng viên: {len(covered):,} ({details['coverage']:.2%}).", '- Chỉ số chính tính trên TẤT CẢ target đủ điều kiện, kể cả target ngoài catalog (đóng góp 0).', '- Seed thay đổi khởi tạo MF trên cùng mẫu/split; không đo biến động lấy mẫu. ± là độ lệch chuẩn mẫu, không phải khoảng tin cậy.', '', '| Mô hình | K | Precision | Recall / Hit Rate | NDCG |', '|---|---:|---:|---:|---:|']
    # Duyệt kết quả của `items()` và nhận `name`, `metrics` (chỉ số đánh giá) ở mỗi lượt.
    for name, metrics in summary.items():
        # Duyệt `(5, 10, 20)` và nhận `k` ở mỗi lượt.
        for k in (5, 10, 20):
            # Lưu danh sách tạo bằng cách duyệt nguồn dữ liệu vào `cells`.
            cells = [f"{metrics[f'{m}_at_{k}']['mean']:.5f} ± {metrics[f'{m}_at_{k}']['std']:.5f}" for m in ('precision', 'recall', 'ndcg')]
            # Thêm phần tử vào cuối danh sách trên `lines` với `f'| {name} | {k} | ' + ' | '.join(cells) + ' |'`.
            lines.append(f"| {name} | {k} | " + ' | '.join(cells) + ' |')
    # Lưu giá trị lớn nhất từ `summary` vào `winner`.
    winner = max(summary, key=lambda n: summary[n]['ndcg_at_10']['mean'])
    # Cộng thêm giá trị tính từ biểu thức bên dưới vào `lines`.
    lines += ['', f'Mô hình có NDCG@10 trung bình cao nhất trong lần chạy này: **{winner}**. Đây là quan sát trên test, không dùng để điều chỉnh tham số.', '', '## Tham số chọn bằng validation', '', '```json', json.dumps(selected, indent=2), '```', '', '## Phân bố loại trừ test', '', '```json', json.dumps(counts, indent=2), '```', '', '## Diễn giải', '', '- GeoHybrid so với MF là phép đối chiếu có/không có tín hiệu địa lý, dùng chung MF và tập ứng viên.', '- Nếu hybrid không thắng, không kết luận địa lý luôn vô ích; chỉ kết luận cấu hình này chưa cải thiện trên mẫu này.', '- UserCF có thể trả ít hơn K kết quả khi thiếu hàng xóm; các vị trí thiếu không được tính đúng.', '- Cold user, target đã xem và người thiếu thành phố bị loại khỏi phạm vi warm-start; số lượng được công bố ở trên.', '- Mỗi user chỉ xét review cuối trong cửa sổ test và yêu cầu >=4 sao; không đại diện mọi lượt ghé thăm.', '- Dữ liệu được lấy mẫu review nên lịch sử thưa và không đầy đủ. Không suy rộng sang toàn bộ Yelp.', '- Metadata là ảnh chụp tĩnh, không có lịch sử thay đổi địa điểm.']
    # Ghi nội dung văn bản trên `out / 'ket_qua.md'` với `'\n'.join(lines) + '\n'`.
    (out / 'ket_qua.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    # In thông tin tiến độ hoặc kết quả với `f'Completed: {out}'`.
    print(f'Completed: {out}', flush=True)
    # In thông tin tiến độ hoặc kết quả với `'To open the map demo, run: python run.py'`.
    print('To open the map demo, run: python run.py', flush=True)


# Chỉ chạy chương trình khi tệp được gọi trực tiếp.
if __name__ == '__main__':
    # Gọi hàm chính để bắt đầu chương trình.
    main()
