# Nạp `csv` để dùng trong tệp này.
import csv
# Nạp `html` để dùng trong tệp này.
import html
# Nạp `json` để dùng trong tệp này.
import json
# Lấy `Path` từ mô-đun `pathlib`.
from pathlib import Path
# Lấy `Any` từ mô-đun `typing`.
from typing import Any


# Định nghĩa hàm `write_metrics` cho bước xử lý bên dưới.
def write_metrics(
    # Khai báo hoặc truyền giá trị cho `metrics` (chỉ số đánh giá) trong biểu thức nhiều dòng.
    metrics: dict[str, dict[str, float]], output_dir: Path
) -> None:
    # Tạo thư mục đầu ra trên `output_dir`.
    output_dir.mkdir(parents=True, exist_ok=True)
    # Dùng `(output_dir / 'metrics.json').open('w', encoding='utf-8')` trong khối rồi tự động kết thúc ngữ cảnh.
    with (output_dir / "metrics.json").open("w", encoding="utf-8") as file:
        # Gọi `dump()` để thực hiện thao tác tại đây.
        json.dump(metrics, file, indent=2, ensure_ascii=False)

    # Lưu danh sách từ `next(iter(metrics.values()), {}).keys()` vào `metric_names`.
    metric_names = list(next(iter(metrics.values()), {}).keys())
    # Dùng `(output_dir / 'metrics.csv').open('w', encoding='utf-8-sig', newline='')` trong khối rồi tự động kết thúc ngữ cảnh.
    with (output_dir / "metrics.csv").open(
        "w", encoding="utf-8-sig", newline=""
    ) as file:
        # Lưu kết quả của `DictWriter()` vào `writer`.
        writer = csv.DictWriter(file, fieldnames=["model", *metric_names])
        # Gọi `writeheader()` để thực hiện thao tác tại đây.
        writer.writeheader()
        # Duyệt kết quả của `items()` và nhận `model_name`, `values` ở mỗi lượt.
        for model_name, values in metrics.items():
            # Ghi một dòng csv trên `writer` với `{'model': model_name, **values}`.
            writer.writerow({"model": model_name, **values})


# Định nghĩa hàm `write_experiment_report` cho bước xử lý bên dưới.
def write_experiment_report(
    # Khai báo hoặc truyền giá trị cho `metrics` (chỉ số đánh giá) trong biểu thức nhiều dòng.
    metrics: dict[str, dict[str, float]],
    # Khai báo hoặc truyền giá trị cho `details` trong biểu thức nhiều dòng.
    details: dict[str, Any],
    # Khai báo hoặc truyền giá trị cho `output_path` trong biểu thức nhiều dòng.
    output_path: Path,
) -> None:
    # Lưu `f"ndcg_at_{details['top_k']}"` vào `ranking_key`.
    ranking_key = f"ndcg_at_{details['top_k']}"
    # Lưu giá trị lớn nhất từ `metrics` vào `best_model`.
    best_model = max(metrics, key=lambda name: metrics[name][ranking_key])
    # Lưu giá trị tính từ biểu thức bên dưới vào `lines`.
    lines = [
        "# Yelp POI recommendation experiment",
        "",
        "## Experiment setup",
        "",
        f"- Sampling: `{details['sampling']}` (seed `{details['sampling_seed']}`)",
        f"- Maximum sampled reviews: {details['max_reviews']:,}",
        f"- Sample cache: {'reused' if details['sample_cache_hit'] else 'created'}",
        f"- Filtered interactions: {details['sampled_interactions_after_filtering']:,}",
        f"- Train/test interactions: {details['train_interactions']:,} / "
        f"{details['test_interactions']:,}",
        f"- Users/businesses: {details['users']:,} / {details['businesses']:,}",
        f"- Relevance threshold: at least {details['min_relevant_stars']} stars",
        f"- Positive held-out interactions in the local training catalog: "
        f"{details['locally_covered_positive_test_interactions']:,} / "
        f"{details['positive_test_interactions']:,} "
        f"({details['local_catalog_coverage']:.1%} coverage)",
        "",
        "## Results",
        "",
        f"All models were evaluated on the same time-based, leave-one-out test "
        f"set with K={details['top_k']}. Higher values are better for these "
        "ranking metrics.",
        "",
        "| Model | Precision@K | Recall@K | NDCG@K |",
        "|---|---:|---:|---:|",
    ]
    # Duyệt kết quả của `items()` và nhận `model_name`, `values` ở mỗi lượt.
    for model_name, values in metrics.items():
        # Lưu `f"precision_at_{details['top_k']}"` vào `precision_key`.
        precision_key = f"precision_at_{details['top_k']}"
        # Lưu `f"recall_at_{details['top_k']}"` vào `recall_key`.
        recall_key = f"recall_at_{details['top_k']}"
        # Thêm phần tử vào cuối danh sách trên `lines`.
        lines.append(
            f"| {model_name} | {values[precision_key]:.4f} "
            f"| {values[recall_key]:.4f} "
            f"| {values[ranking_key]:.4f} |"
        )
    # Bổ sung nhiều phần tử vào danh sách trên `lines`.
    lines.extend(
        [
            "",
            f"By NDCG@K, **{best_model}** performed best in this run "
            f"({metrics[best_model][ranking_key]:.4f}). This is a comparison "
            "on the selected sample, not proof that it is best for every Yelp user.",
            "",
            "## Limitations",
            "",
            f"- {details['sampling_note']}.",
            "- The temporal split is applied to each user's interactions present "
            "in the sampled data; it is not the user's complete Yelp history.",
            "- This experiment measures recovery of a held-out positive review "
            "among businesses in the user's detected training city and seen in "
            "training, not actual future visits.",
            "- Yelp review activity is an imperfect proxy for visits or preferences.",
            "- Compare the models only under this shared split and candidate catalog.",
        ]
    )
    # Tạo thư mục đầu ra trên `output_path.parent`.
    output_path.parent.mkdir(parents=True, exist_ok=True)
    # Ghi nội dung văn bản trên `output_path` với `'\n'.join(lines) + '\n'`.
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


# Định nghĩa hàm `write_recommendations` cho bước xử lý bên dưới.
def write_recommendations(
    # Khai báo hoặc truyền giá trị cho `rows` (bản ghi) trong biểu thức nhiều dòng.
    rows: list[dict[str, Any]], output_path: Path
) -> None:
    # Tạo thư mục đầu ra trên `output_path.parent`.
    output_path.parent.mkdir(parents=True, exist_ok=True)
    # Lưu giá trị tính từ biểu thức bên dưới vào `columns`.
    columns = [
        "user_id",
        "model",
        "rank",
        "business_id",
        "name",
        "city",
        "state",
        "categories",
        "score",
        "latitude",
        "longitude",
    ]
    # Dùng `output_path.open('w', encoding='utf-8-sig', newline='')` trong khối rồi tự động kết thúc ngữ cảnh.
    with output_path.open("w", encoding="utf-8-sig", newline="") as file:
        # Lưu kết quả của `DictWriter()` vào `writer`.
        writer = csv.DictWriter(file, fieldnames=columns)
        # Gọi `writeheader()` để thực hiện thao tác tại đây.
        writer.writeheader()
        # Ghi các dòng csv trên `writer` với `rows`.
        writer.writerows(rows)


# Ghi bản đồ HTML với tọa độ của các gợi ý hợp lệ.
def write_recommendation_map(rows: list[dict[str, Any]], output_path: Path) -> int:
    # Nạp `folium` để dùng trong tệp này.
    import folium

    # Lưu danh sách rỗng vào `points`.
    points: list[tuple[float, float]] = []
    # Duyệt `rows` (bản ghi) và nhận `row` (bản ghi) ở mỗi lượt.
    for row in rows:
        # Thử thực hiện khối này để có thể xử lý các ngoại lệ ở nhánh bên dưới.
        try:
            # Lưu số thực từ `row['latitude']` vào `latitude` (vĩ độ).
            latitude = float(row["latitude"])
            # Lưu số thực từ `row['longitude']` vào `longitude` (kinh độ).
            longitude = float(row["longitude"])
        # Xử lý ngoại lệ `(KeyError, TypeError, ValueError)` trong khối thử.
        except (KeyError, TypeError, ValueError):
            # Bỏ qua phần còn lại của lượt này và chuyển sang lượt kế tiếp.
            continue
        # Xét trường hợp `-90 <= latitude <= 90 and -180 <= longitude <= 180` trước khi chạy nhánh này.
        if -90 <= latitude <= 90 and -180 <= longitude <= 180:
            # Thêm phần tử vào cuối danh sách trên `points` với `(latitude, longitude)`.
            points.append((latitude, longitude))

    # Xử lý trường hợp `points` rỗng hoặc có giá trị sai.
    if not points:
        # Dừng nhánh hiện tại và báo lỗi `ValueError('No valid location coordinates are available for the map.')`.
        raise ValueError("No valid location coordinates are available for the map.")

    # Lưu giá trị tính từ biểu thức bên dưới vào `center`.
    center = [
        sum(point[0] for point in points) / len(points),
        sum(point[1] for point in points) / len(points),
    ]
    # Lưu kết quả của `Map()` vào `recommendation_map`.
    recommendation_map = folium.Map(location=center, zoom_start=12)
    # Gọi `add_child()` để thực hiện thao tác tại đây.
    recommendation_map.get_root().header.add_child(folium.Element(
        '<meta name="referrer" content="strict-origin-when-cross-origin">'
    ))
    # Gọi `add_child()` để thực hiện thao tác tại đây.
    recommendation_map.get_root().html.add_child(folium.Element('''
        <div id="local-file-warning" style="display:none;position:fixed;top:12px;
        left:65px;right:20px;z-index:9999;background:#fff3cd;color:#332701;
        padding:14px;border:1px solid #e0b94a;border-radius:6px;font:16px sans-serif">
        Bạn đang mở bản đồ trực tiếp từ tệp. Nền bản đồ có thể bị chặn (403).
        Chạy <code>python -m scripts.serve_demo</code> trong thư mục dự án
        rồi mở địa chỉ localhost được in trong terminal.
        </div>
        <script>
        if (window.location.protocol === 'file:') {
            document.getElementById('local-file-warning').style.display = 'block';
        }
        </script>
    '''))
    # Duyệt `rows` (bản ghi) và nhận `row` (bản ghi) ở mỗi lượt.
    for row in rows:
        # Thử thực hiện khối này để có thể xử lý các ngoại lệ ở nhánh bên dưới.
        try:
            # Lưu số thực từ `row['latitude']` vào `latitude` (vĩ độ).
            latitude = float(row["latitude"])
            # Lưu số thực từ `row['longitude']` vào `longitude` (kinh độ).
            longitude = float(row["longitude"])
        # Xử lý ngoại lệ `(KeyError, TypeError, ValueError)` trong khối thử.
        except (KeyError, TypeError, ValueError):
            # Bỏ qua phần còn lại của lượt này và chuyển sang lượt kế tiếp.
            continue
        # Xử lý trường hợp `-90 <= latitude <= 90 and -180 <= longitude <= 180` rỗng hoặc có giá trị sai.
        if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
            # Bỏ qua phần còn lại của lượt này và chuyển sang lượt kế tiếp.
            continue

        # Lưu giá trị tính từ biểu thức bên dưới vào `popup`.
        popup = (
            f"<b>#{html.escape(str(row['rank']))} "
            f"{html.escape(str(row['name']))}</b><br>"
            f"{html.escape(str(row['city']))}, "
            f"{html.escape(str(row['state']))}<br>"
            f"{html.escape(str(row['categories']))}<br>"
            f"{html.escape(str(row['model']))} score: "
            f"{html.escape(str(row['score']))}"
        )
        # Gọi `add_to()` để thực hiện thao tác tại đây.
        folium.Marker(
            # Khai báo hoặc truyền giá trị cho `location` (khu vực) trong biểu thức nhiều dòng.
            location=[latitude, longitude],
            # Khai báo hoặc truyền giá trị cho `tooltip` trong biểu thức nhiều dòng.
            tooltip=f"#{row['rank']} {html.escape(str(row['name']))}",
            # Khai báo hoặc truyền giá trị cho `popup` trong biểu thức nhiều dòng.
            popup=folium.Popup(popup, max_width=350),
            # Khai báo hoặc truyền giá trị cho `icon` trong biểu thức nhiều dòng.
            icon=folium.Icon(
                # Khai báo hoặc truyền giá trị cho `color` trong biểu thức nhiều dòng.
                color="red" if row["rank"] == 1 else "blue",
                # Khai báo hoặc truyền giá trị cho `icon` trong biểu thức nhiều dòng.
                icon="star" if row["rank"] == 1 else "info-sign",
            ),
        ).add_to(recommendation_map)

    # Gọi `fit_bounds()` để thực hiện thao tác tại đây.
    recommendation_map.fit_bounds(points)
    # Tạo thư mục đầu ra trên `output_path.parent`.
    output_path.parent.mkdir(parents=True, exist_ok=True)
    # Lưu tệp kết quả trên `recommendation_map` với `str(output_path)`.
    recommendation_map.save(str(output_path))
    # Trả về số phần tử từ `points` cho nơi gọi.
    return len(points)
