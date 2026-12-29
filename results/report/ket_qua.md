# Kết quả thực nghiệm

Sinh tự động bằng `python -m scripts.run_report`.

- Mẫu: 300,000 review; 299,429 cặp user–POI duy nhất.
- Train chọn tham số: 50,791; train cuối (gộp train + validation rồi lọc): 64,254.
- Validation bắt đầu: 2019-01-07 08:09:16; test bắt đầu: 2020-03-12 01:15:00.
- Test đủ điều kiện: 1,860; target trong catalog ứng viên: 346 (18.60%).
- Chỉ số chính tính trên TẤT CẢ target đủ điều kiện, kể cả target ngoài catalog (đóng góp 0).
- Seed thay đổi khởi tạo MF trên cùng mẫu/split; không đo biến động lấy mẫu. ± là độ lệch chuẩn mẫu, không phải khoảng tin cậy.

| Mô hình | K | Precision | Recall / Hit Rate | NDCG |
|---|---:|---:|---:|---:|
| Popularity | 5 | 0.00065 ± 0.00000 | 0.00323 ± 0.00000 | 0.00143 ± 0.00000 |
| Popularity | 10 | 0.00102 ± 0.00000 | 0.01022 ± 0.00000 | 0.00361 ± 0.00000 |
| Popularity | 20 | 0.00091 ± 0.00000 | 0.01828 ± 0.00000 | 0.00562 ± 0.00000 |
| UserBasedCF | 5 | 0.00086 ± 0.00000 | 0.00430 ± 0.00000 | 0.00280 ± 0.00000 |
| UserBasedCF | 10 | 0.00075 ± 0.00000 | 0.00753 ± 0.00000 | 0.00381 ± 0.00000 |
| UserBasedCF | 20 | 0.00043 ± 0.00000 | 0.00860 ± 0.00000 | 0.00409 ± 0.00000 |
| MatrixFactorization | 5 | 0.00061 ± 0.00012 | 0.00305 ± 0.00062 | 0.00195 ± 0.00028 |
| MatrixFactorization | 10 | 0.00052 ± 0.00003 | 0.00520 ± 0.00031 | 0.00266 ± 0.00024 |
| MatrixFactorization | 20 | 0.00052 ± 0.00007 | 0.01039 ± 0.00135 | 0.00395 ± 0.00041 |
| GeoHybrid | 5 | 0.00082 ± 0.00006 | 0.00412 ± 0.00031 | 0.00326 ± 0.00003 |
| GeoHybrid | 10 | 0.00059 ± 0.00005 | 0.00591 ± 0.00054 | 0.00385 ± 0.00023 |
| GeoHybrid | 20 | 0.00051 ± 0.00005 | 0.01022 ± 0.00108 | 0.00488 ± 0.00015 |

Mô hình có NDCG@10 trung bình cao nhất trong lần chạy này: **GeoHybrid**. Đây là quan sát trên test, không dùng để điều chỉnh tham số.

## Tham số chọn bằng validation

```json
{
  "UserBasedCF": {
    "neighbors": 10
  },
  "MatrixFactorization": {
    "factors": 10,
    "regularization": 0.05
  },
  "GeoHybrid": {
    "geo_weight": 0.5,
    "bandwidth_km": 5.0
  }
}
```

## Phân bố loại trừ test

```json
{
  "total_latest": 38878,
  "positive_latest": 25281,
  "outside_candidate_catalog": 1514,
  "cold_user": 23421,
  "eligible": 1860,
  "covered": 346
}
```

## Diễn giải

- GeoHybrid so với MF là phép đối chiếu có/không có tín hiệu địa lý, dùng chung MF và tập ứng viên.
- Nếu hybrid không thắng, không kết luận địa lý luôn vô ích; chỉ kết luận cấu hình này chưa cải thiện trên mẫu này.
- UserCF có thể trả ít hơn K kết quả khi thiếu hàng xóm; các vị trí thiếu không được tính đúng.
- Cold user, target đã xem và người thiếu thành phố bị loại khỏi phạm vi warm-start; số lượng được công bố ở trên.
- Mỗi user chỉ xét review cuối trong cửa sổ test và yêu cầu >=4 sao; không đại diện mọi lượt ghé thăm.
- Dữ liệu được lấy mẫu review nên lịch sử thưa và không đầy đủ. Không suy rộng sang toàn bộ Yelp.
- Metadata là ảnh chụp tĩnh, không có lịch sử thay đổi địa điểm.
