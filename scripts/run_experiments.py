# Nạp `argparse` để dùng trong tệp này.
import argparse
# Nạp `json` để dùng trong tệp này.
import json
# Lấy `Counter`, `defaultdict` từ mô-đun `collections`.
from collections import Counter, defaultdict
# Lấy `Any` từ mô-đun `typing`.
from typing import Any

# Lấy `BUSINESS_FILE`, `DEFAULT_MAX_REVIEWS`, `DEFAULT_MIN_BUSINESS_INTERACTIONS`, `DEFAULT_MIN_RELEVANT_STARS`, `DEFAULT_MIN_USER_INTERACTIONS`, `DEFAULT_TOP_K`, `PROCESSED_DIR`, `RANDOM_SEED`, `RESULTS_DIR`, `REVIEW_FILE` từ mô-đun `src.poi_recommender.config`.
from src.poi_recommender.config import (
    BUSINESS_FILE,
    DEFAULT_MAX_REVIEWS,
    DEFAULT_MIN_BUSINESS_INTERACTIONS,
    DEFAULT_MIN_RELEVANT_STARS,
    DEFAULT_MIN_USER_INTERACTIONS,
    DEFAULT_TOP_K,
    PROCESSED_DIR,
    RANDOM_SEED,
    RESULTS_DIR,
    REVIEW_FILE,
)
# Lấy `load_business_metadata`, `load_reviews` từ mô-đun `src.poi_recommender.data_loader`.
from src.poi_recommender.data_loader import load_business_metadata, load_reviews
# Lấy `evaluate_ranking` từ mô-đun `src.poi_recommender.evaluator`.
from src.poi_recommender.evaluator import evaluate_ranking
# Lấy `write_metrics`, `write_experiment_report`, `write_recommendation_map`, `write_recommendations` từ mô-đun `src.poi_recommender.export`.
from src.poi_recommender.export import (
    write_metrics,
    write_experiment_report,
    write_recommendation_map,
    write_recommendations,
)
# Lấy `PopularityRecommender` từ mô-đun `src.poi_recommender.models.popularity`.
from src.poi_recommender.models.popularity import PopularityRecommender
# Lấy `MatrixFactorizationRecommender` từ mô-đun `src.poi_recommender.models.matrix_factorization`.
from src.poi_recommender.models.matrix_factorization import (
    MatrixFactorizationRecommender,
)
# Lấy `UserBasedCFRecommender` từ mô-đun `src.poi_recommender.models.user_cf`.
from src.poi_recommender.models.user_cf import UserBasedCFRecommender
# Lấy `filter_interactions` từ mô-đun `src.poi_recommender.preprocessing`.
from src.poi_recommender.preprocessing import filter_interactions
# Lấy `split_by_user_time` từ mô-đun `src.poi_recommender.split`.
from src.poi_recommender.split import split_by_user_time


# Chạy luồng thực nghiệm từ nạp dữ liệu đến xuất chỉ số.
def main() -> None:
    # Lưu kết quả của `ArgumentParser()` vào `parser` (bộ đọc tham số dòng lệnh).
    parser = argparse.ArgumentParser(description="Run the Yelp POI baseline.")
    # Khai báo một tùy chọn dòng lệnh trên `parser` với `'--max-reviews'`.
    parser.add_argument("--max-reviews", type=int, default=DEFAULT_MAX_REVIEWS)
    # Khai báo một tùy chọn dòng lệnh trên `parser` với `'--top-k'`.
    parser.add_argument("--top-k", type=int, default=DEFAULT_TOP_K)
    # Khai báo một tùy chọn dòng lệnh trên `parser` với `'--sampling'`.
    parser.add_argument(
        "--sampling",
        # Khai báo hoặc truyền giá trị cho `choices` trong biểu thức nhiều dòng.
        choices=("reservoir", "first"),
        # Khai báo hoặc truyền giá trị cho `default` trong biểu thức nhiều dòng.
        default="reservoir",
        # Khai báo hoặc truyền giá trị cho `help` trong biểu thức nhiều dòng.
        help="Reservoir is a reproducible uniform sample but scans the whole review file.",
    )
    # Khai báo một tùy chọn dòng lệnh trên `parser` với `'--seed'`.
    parser.add_argument("--seed", type=int, default=RANDOM_SEED)
    # Khai báo một tùy chọn dòng lệnh trên `parser` với `'--min-user-interactions'`.
    parser.add_argument(
        "--min-user-interactions", type=int, default=DEFAULT_MIN_USER_INTERACTIONS
    )
    # Khai báo một tùy chọn dòng lệnh trên `parser` với `'--min-business-interactions'`.
    parser.add_argument(
        "--min-business-interactions",
        # Khai báo hoặc truyền giá trị cho `type` trong biểu thức nhiều dòng.
        type=int,
        # Khai báo hoặc truyền giá trị cho `default` trong biểu thức nhiều dòng.
        default=DEFAULT_MIN_BUSINESS_INTERACTIONS,
    )
    # Khai báo một tùy chọn dòng lệnh trên `parser` với `'--min-relevant-stars'`.
    parser.add_argument(
        "--min-relevant-stars", type=float, default=DEFAULT_MIN_RELEVANT_STARS
    )
    # Khai báo một tùy chọn dòng lệnh trên `parser` với `'--user-id'`.
    parser.add_argument("--user-id", help="Export recommendations for this user.")
    # Khai báo một tùy chọn dòng lệnh trên `parser` với `'--recommendation-model'`.
    parser.add_argument(
        "--recommendation-model",
        # Khai báo hoặc truyền giá trị cho `choices` trong biểu thức nhiều dòng.
        choices=("Popularity", "UserBasedCF", "MatrixFactorization"),
        # Khai báo hoặc truyền giá trị cho `default` trong biểu thức nhiều dòng.
        default="MatrixFactorization",
    )
    # Lưu tham số đọc được từ dòng lệnh vào `args` (tham số dòng lệnh).
    args = parser.parse_args()
    # Xét trường hợp thỏa điều kiện bên dưới trước khi chạy nhánh này.
    if (
        args.max_reviews < 1
        or args.top_k < 1
        or args.min_user_interactions < 1
        or args.min_business_interactions < 1
    ):
        # Gọi `error()` để thực hiện thao tác tại đây.
        parser.error("review count, top-k, and interaction thresholds must be positive")
    # Xử lý trường hợp `1 <= args.min_relevant_stars <= 5` rỗng hoặc có giá trị sai.
    if not 1 <= args.min_relevant_stars <= 5:
        # Gọi `error()` để thực hiện thao tác tại đây.
        parser.error("--min-relevant-stars must be between 1 and 5")

    # Duyệt `(REVIEW_FILE, BUSINESS_FILE)` và nhận `path` (đường dẫn) ở mỗi lượt.
    for path in (REVIEW_FILE, BUSINESS_FILE):
        # Xử lý trường hợp kết quả của `exists()` rỗng hoặc có giá trị sai.
        if not path.exists():
            # Dừng nhánh hiện tại và báo lỗi `FileNotFoundError(f'Required Yelp file was not found: {path}')`.
            raise FileNotFoundError(f"Required Yelp file was not found: {path}")

    # Lưu kết quả của `stat()` vào `source_stat`.
    source_stat = REVIEW_FILE.stat()
    # Lưu giá trị tính từ biểu thức bên dưới vào `sample_cache`.
    sample_cache = PROCESSED_DIR / (
        f"reviews_{args.sampling}_{args.max_reviews}_seed{args.seed}_"
        f"{source_stat.st_size}_{source_stat.st_mtime_ns}.jsonl"
    )
    # Lưu kết quả của `exists()` vào `sample_cache_hit`.
    sample_cache_hit = sample_cache.exists()
    # Xét trường hợp `sample_cache_hit` trước khi chạy nhánh này.
    if sample_cache_hit:
        # Lưu kết quả của `load_reviews()` vào `interactions`.
        interactions = load_reviews(
            sample_cache, args.max_reviews, sampling="first", random_seed=args.seed
        )
    # Chạy nhánh còn lại của khối điều khiển.
    else:
        # Lưu kết quả của `load_reviews()` vào `interactions`.
        interactions = load_reviews(
            REVIEW_FILE,
            args.max_reviews,
            # Khai báo hoặc truyền giá trị cho `sampling` trong biểu thức nhiều dòng.
            sampling=args.sampling,
            # Khai báo hoặc truyền giá trị cho `random_seed` trong biểu thức nhiều dòng.
            random_seed=args.seed,
        )
        # Tạo thư mục đầu ra trên `PROCESSED_DIR`.
        PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
        # Dùng `sample_cache.open('w', encoding='utf-8')` trong khối rồi tự động kết thúc ngữ cảnh.
        with sample_cache.open("w", encoding="utf-8") as file:
            # Duyệt `interactions` và nhận `row` (bản ghi) ở mỗi lượt.
            for row in interactions:
                # Ghi nội dung vào tệp hoặc phản hồi trên `file` với `json.dumps(row, ensure_ascii=False) + '\n'`.
                file.write(json.dumps(row, ensure_ascii=False) + "\n")
    # Lưu kết quả của `filter_interactions()` vào `interactions`.
    interactions = filter_interactions(
        interactions,
        args.min_user_interactions,
        args.min_business_interactions,
    )
    # Lưu kết quả của `split_by_user_time()` vào `train` (huấn luyện), `test` (kiểm thử).
    train, test = split_by_user_time(interactions)
    # Xét trường hợp `not train or not test` trước khi chạy nhánh này.
    if not train or not test:
        # Dừng nhánh hiện tại và báo lỗi `ValueError('Not enough interactions after filtering to create train/test.')`.
        raise ValueError("Not enough interactions after filtering to create train/test.")

    # Lưu tập hợp các giá trị duy nhất thu được khi duyệt dữ liệu vào `catalog`.
    catalog = {str(row["business_id"]) for row in train}
    # Lưu kết quả của `load_business_metadata()` vào `metadata` (thông tin địa điểm).
    metadata = load_business_metadata(BUSINESS_FILE, catalog)
    # Lưu bảng tra cứu được tạo từ các cặp khóa và giá trị vào `location_by_business`.
    location_by_business = {
        # Khai báo hoặc truyền giá trị cho `business_id` trong biểu thức nhiều dòng.
        business_id: (
            str(place["city"]).strip().casefold(),
            str(place["state"]).strip().casefold(),
        )
        # Duyệt nguồn để tạo các phần tử của biểu thức trên.
        for business_id, place in metadata.items()
        # Chỉ lấy các phần tử thỏa điều kiện lọc ở dòng này.
        if str(place["city"]).strip()
        and str(place["city"]).strip().casefold() != "unknown"
    }
    # Lưu bảng tra cứu có giá trị mặc định từ `Counter` vào `locations_by_user`.
    locations_by_user: dict[str, Counter[tuple[str, str]]] = defaultdict(Counter)
    # Duyệt `train` (huấn luyện) và nhận `row` (bản ghi) ở mỗi lượt.
    for row in train:
        # Lưu chuỗi từ `row['user_id']` vào `user_id`.
        user_id = str(row["user_id"])
        # Lưu giá trị tra cứu hoặc giá trị mặc định từ `str(row['business_id'])` vào `location` (khu vực).
        location = location_by_business.get(str(row["business_id"]))
        # Xét trường hợp `location` trước khi chạy nhánh này.
        if location:
            # Cộng thêm `1` vào `locations_by_user[user_id][location]`.
            locations_by_user[user_id][location] += 1
    # Lưu bảng tra cứu được tạo từ các cặp khóa và giá trị vào `user_location`.
    user_location = {
        # Khai báo hoặc truyền giá trị cho `user_id` trong biểu thức nhiều dòng.
        user_id: sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))[0][0]
        # Duyệt nguồn để tạo các phần tử của biểu thức trên.
        for user_id, counts in locations_by_user.items()
        # Chỉ lấy các phần tử thỏa điều kiện lọc ở dòng này.
        if counts
    }
    # Lưu bảng tra cứu có giá trị mặc định từ `set` vào `items_by_location`.
    items_by_location: dict[tuple[str, str], set[str]] = defaultdict(set)
    # Duyệt kết quả của `items()` và nhận `business_id`, `location` (khu vực) ở mỗi lượt.
    for business_id, location in location_by_business.items():
        # Thêm phần tử vào tập hợp trên `items_by_location[location]` với `business_id`.
        items_by_location[location].add(business_id)
    # Lưu bảng tra cứu được tạo từ các cặp khóa và giá trị vào `allowed_items_by_user`.
    allowed_items_by_user = {
        # Khai báo hoặc truyền giá trị cho `user_id` trong biểu thức nhiều dòng.
        user_id: items_by_location[preferred_location]
        # Duyệt nguồn để tạo các phần tử của biểu thức trên.
        for user_id, preferred_location in user_location.items()
    }

    # Lưu bảng tra cứu theo các khóa liệt kê bên dưới vào `models` (mô hình).
    models = {
        # Ghi trường `Popularity` vào bảng dữ liệu.
        "Popularity": PopularityRecommender(train),
        # Ghi trường `UserBasedCF` vào bảng dữ liệu.
        "UserBasedCF": UserBasedCFRecommender(train),
        # Ghi trường `MatrixFactorization` vào bảng dữ liệu.
        "MatrixFactorization": MatrixFactorizationRecommender(
            train, random_seed=args.seed
        ),
    }
    # Lưu danh sách tạo từ các phần tử thỏa điều kiện bên dưới vào `relevant_test`.
    relevant_test = [
        row
        # Duyệt nguồn để tạo các phần tử của biểu thức trên.
        for row in test
        # Chỉ lấy các phần tử thỏa điều kiện lọc ở dòng này.
        if float(row["stars"]) >= args.min_relevant_stars
    ]
    # Lưu danh sách tạo từ các phần tử thỏa điều kiện bên dưới vào `catalog_covered_test`.
    catalog_covered_test = [
        row
        # Duyệt nguồn để tạo các phần tử của biểu thức trên.
        for row in relevant_test
        # Chỉ lấy các phần tử thỏa điều kiện lọc ở dòng này.
        if str(row["business_id"]) in catalog
        and (
            str(row["user_id"]) not in user_location
            or location_by_business.get(str(row["business_id"]))
            == user_location[str(row["user_id"])]
        )
    ]
    # Xử lý trường hợp `catalog_covered_test` rỗng hoặc có giá trị sai.
    if not catalog_covered_test:
        # Dừng nhánh hiện tại và báo lỗi với thông báo bên dưới.
        raise ValueError(
            "No positive test locations exist in the user's training city and "
            "training catalog. "
            "Increase --max-reviews or lower --min-relevant-stars."
        )

    # In thông tin tiến độ hoặc kết quả.
    print(
        f"Sampled valid reviews: {len(interactions):,}; "
        f"train: {len(train):,}; test: {len(test):,}"
    )
    # In thông tin tiến độ hoặc kết quả.
    print(
        f"Positive held-out locations: {len(relevant_test):,}; "
        f"in-catalog evaluated: {len(catalog_covered_test):,}; "
        f"local catalog coverage: {len(catalog_covered_test) / len(relevant_test):.1%}"
    )
    # Lưu bảng tra cứu được tạo từ các cặp khóa và giá trị vào `metrics` (chỉ số đánh giá).
    metrics = {
        # Khai báo hoặc truyền giá trị cho `name` trong biểu thức nhiều dòng.
        name: evaluate_ranking(
            model,
            train,
            catalog_covered_test,
            args.top_k,
            # Khai báo hoặc truyền giá trị cho `min_relevant_stars` trong biểu thức nhiều dòng.
            min_relevant_stars=args.min_relevant_stars,
            # Khai báo hoặc truyền giá trị cho `allowed_items_by_user` trong biểu thức nhiều dòng.
            allowed_items_by_user=allowed_items_by_user,
        )
        # Duyệt nguồn để tạo các phần tử của biểu thức trên.
        for name, model in models.items()
    }
    # Gọi `write_metrics()` để thực hiện thao tác tại đây.
    write_metrics(metrics, RESULTS_DIR)

    # Lưu `models[args.recommendation_model]` vào `model` (mô hình).
    model = models[args.recommendation_model]
    # Lưu `args.user_id or str(catalog_covered_test[0]['user_id'])` vào `user_id`.
    user_id = args.user_id or str(catalog_covered_test[0]["user_id"])
    # Lưu tập hợp các giá trị duy nhất thu được khi duyệt dữ liệu vào `training_users`.
    training_users = {str(row["user_id"]) for row in train}
    # Xét trường hợp `args.recommendation_model != 'Popularity' and user_id not in training_users` trước khi chạy nhánh này.
    if args.recommendation_model != "Popularity" and user_id not in training_users:
        # Dừng nhánh hiện tại và báo lỗi với thông báo bên dưới.
        raise ValueError(
            f"User {user_id!r} has no training history for "
            f"{args.recommendation_model}. Choose a known user or use Popularity."
        )
    # Lưu giá trị tra cứu hoặc giá trị mặc định từ `user_id` vào `allowed_business_ids`.
    allowed_business_ids = allowed_items_by_user.get(user_id)
    # Lưu kết quả của `recommend()` vào `recommendations`.
    recommendations = model.recommend(
        user_id, args.top_k, allowed_business_ids=allowed_business_ids
    )
    # Xử lý trường hợp `recommendations` rỗng hoặc có giá trị sai.
    if not recommendations:
        # Dừng nhánh hiện tại và báo lỗi với thông báo bên dưới.
        raise ValueError(
            f"{args.recommendation_model} produced no recommendations for "
            f"user {user_id!r}; choose another user or model."
        )
    # Lưu danh sách rỗng vào `output_rows`.
    output_rows: list[dict[str, Any]] = []
    # Duyệt kết quả của `enumerate()` và nhận `rank` (thứ hạng), `business_id`, `score` (điểm) ở mỗi lượt.
    for rank, (business_id, score) in enumerate(recommendations, start=1):
        # Lưu giá trị tra cứu hoặc giá trị mặc định từ `business_id` vào `place`.
        place = metadata.get(business_id, {})
        # Thêm phần tử vào cuối danh sách trên `output_rows`.
        output_rows.append(
            {
                # Ghi trường `user_id` vào bảng dữ liệu.
                "user_id": user_id,
                # Ghi trường `model` (mô hình) vào bảng dữ liệu.
                "model": args.recommendation_model,
                # Ghi trường `rank` (thứ hạng) vào bảng dữ liệu.
                "rank": rank,
                # Ghi trường `business_id` vào bảng dữ liệu.
                "business_id": business_id,
                # Ghi trường `name` vào bảng dữ liệu.
                "name": place.get("name", "Unknown"),
                # Ghi trường `city` (thành phố) vào bảng dữ liệu.
                "city": place.get("city", "Unknown"),
                # Ghi trường `state` (bang) vào bảng dữ liệu.
                "state": place.get("state", ""),
                # Ghi trường `categories` vào bảng dữ liệu.
                "categories": place.get("categories", ""),
                # Ghi trường `score` (điểm) vào bảng dữ liệu.
                "score": score,
                # Ghi trường `latitude` (vĩ độ) vào bảng dữ liệu.
                "latitude": place.get("latitude", ""),
                # Ghi trường `longitude` (kinh độ) vào bảng dữ liệu.
                "longitude": place.get("longitude", ""),
            }
        )
    # Gọi `write_recommendations()` để thực hiện thao tác tại đây.
    write_recommendations(output_rows, RESULTS_DIR / "recommendations.csv")
    # Lưu kết quả của `write_recommendation_map()` vào `mapped_locations`.
    mapped_locations = write_recommendation_map(
        output_rows, RESULTS_DIR / "recommendations_map.html"
    )
    # In thông tin tiến độ hoặc kết quả với `f'Metrics saved to: {RESULTS_DIR}'`.
    print(f"Metrics saved to: {RESULTS_DIR}")
    # In thông tin tiến độ hoặc kết quả với `f"Recommendations saved: {RESULTS_DIR / 'recommendations.csv'}"`.
    print(f"Recommendations saved: {RESULTS_DIR / 'recommendations.csv'}")
    # In thông tin tiến độ hoặc kết quả.
    print(
        f"Map saved ({mapped_locations} locations): "
        f"{RESULTS_DIR / 'recommendations_map.html'}"
    )
    # Lưu bảng tra cứu theo các khóa liệt kê bên dưới vào `details`.
    details = {
        # Ghi trường `sampling` vào bảng dữ liệu.
        "sampling": args.sampling,
        # Ghi trường `sampling_seed` vào bảng dữ liệu.
        "sampling_seed": args.seed,
        # Ghi trường `max_reviews` vào bảng dữ liệu.
        "max_reviews": args.max_reviews,
        # Ghi trường `sample_cache` vào bảng dữ liệu.
        "sample_cache": str(sample_cache.relative_to(REVIEW_FILE.parent)),
        # Ghi trường `sample_cache_hit` vào bảng dữ liệu.
        "sample_cache_hit": sample_cache_hit,
        # Ghi trường `sampling_note` vào bảng dữ liệu.
        "sampling_note": (
            (
                "uses a cached reservoir sample; its initial creation required "
                "a full scan of the review file"
                # Chỉ lấy các phần tử thỏa điều kiện lọc ở dòng này.
                if sample_cache_hit
                else "reservoir samples valid reviews across the whole JSONL "
                "file and therefore reads the complete file"
            )
            # Chỉ lấy các phần tử thỏa điều kiện lọc ở dòng này.
            if args.sampling == "reservoir"
            else "first reads only the first max_reviews lines and may be biased"
        ),
        # Ghi trường `min_user_interactions` vào bảng dữ liệu.
        "min_user_interactions": args.min_user_interactions,
        # Ghi trường `min_business_interactions` vào bảng dữ liệu.
        "min_business_interactions": args.min_business_interactions,
        # Ghi trường `min_relevant_stars` vào bảng dữ liệu.
        "min_relevant_stars": args.min_relevant_stars,
        # Ghi trường `top_k` (K kết quả đầu tiên) vào bảng dữ liệu.
        "top_k": args.top_k,
        # Ghi trường `sampled_interactions_after_filtering` vào bảng dữ liệu.
        "sampled_interactions_after_filtering": len(interactions),
        # Ghi trường `train_interactions` vào bảng dữ liệu.
        "train_interactions": len(train),
        # Ghi trường `test_interactions` vào bảng dữ liệu.
        "test_interactions": len(test),
        # Ghi trường `positive_test_interactions` vào bảng dữ liệu.
        "positive_test_interactions": len(relevant_test),
        # Ghi trường `locally_covered_positive_test_interactions` vào bảng dữ liệu.
        "locally_covered_positive_test_interactions": len(catalog_covered_test),
        # Ghi trường `local_catalog_coverage` vào bảng dữ liệu.
        "local_catalog_coverage": len(catalog_covered_test) / len(relevant_test),
        # Ghi trường `user_city_filter` vào bảng dữ liệu.
        "user_city_filter": True,
        # Ghi trường `users_with_detected_location` vào bảng dữ liệu.
        "users_with_detected_location": len(user_location),
        # Ghi trường `users` (người dùng) vào bảng dữ liệu.
        "users": len({str(row["user_id"]) for row in interactions}),
        # Ghi trường `businesses` vào bảng dữ liệu.
        "businesses": len({str(row["business_id"]) for row in interactions}),
        # Ghi trường `recommendation_model` vào bảng dữ liệu.
        "recommendation_model": args.recommendation_model,
    }
    # Dùng `(RESULTS_DIR / 'experiment_details.json').open('w', encoding='utf-8')` trong khối rồi tự động kết thúc ngữ cảnh.
    with (RESULTS_DIR / "experiment_details.json").open(
        "w", encoding="utf-8"
    ) as file:
        # Gọi `dump()` để thực hiện thao tác tại đây.
        json.dump(details, file, indent=2, ensure_ascii=False)
    # Gọi `write_experiment_report()` để thực hiện thao tác tại đây.
    write_experiment_report(
        metrics, details, RESULTS_DIR / "experiment_report.md"
    )
    # In thông tin tiến độ hoặc kết quả với `f"Experiment details: {RESULTS_DIR / 'experiment_details.json'}"`.
    print(f"Experiment details: {RESULTS_DIR / 'experiment_details.json'}")
    # In thông tin tiến độ hoặc kết quả với `f"Experiment report: {RESULTS_DIR / 'experiment_report.md'}"`.
    print(f"Experiment report: {RESULTS_DIR / 'experiment_report.md'}")
# Chỉ chạy chương trình khi tệp được gọi trực tiếp.
if __name__ == "__main__":
    # Gọi hàm chính để bắt đầu chương trình.
    main()
