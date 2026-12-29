# Kết quả đánh giá theo thời gian trên nguồn Yelp đầy đủ

Nguồn: 6,990,280 review. Dữ liệu huấn luyện không lấy mẫu; nhóm người đánh giá có lấy mẫu cố định.

- Bắt đầu validation: 2019-01-06 03:47:03; bắt đầu test: 2020-03-10 04:53:28.
- Review học validation: 4,893,196; học test (train + validation): 5,941,738.
- Nhóm user dương validation/test trước loại trừ: 1,500 / 2,000.
- Nhóm test đủ điều kiện: 791; target thuộc catalog: 277 (35.02%).
- Target ngoài catalog vẫn đóng góp 0. Cold user và target đã xem được loại và công bố.
- MF: 10 factors, 15 epoch, lr=0,01, L2=0,05. GeoHybrid chọn alpha=0.5, bandwidth=20.0 km.
- Seed MF: 42,43,44. ± là độ lệch chuẩn khởi tạo, không phải khoảng tin cậy. Popularity/UserCF tính một lần vì xác định.

| Mô hình | K | Precision | Recall | NDCG |
|---|---:|---:|---:|---:|
| Popularity | 5 | 0.001770 ± 0.000000 | 0.008850 ± 0.000000 | 0.005079 ± 0.000000 |
| Popularity | 10 | 0.001391 ± 0.000000 | 0.013906 ± 0.000000 | 0.006767 ± 0.000000 |
| Popularity | 20 | 0.001138 ± 0.000000 | 0.022756 ± 0.000000 | 0.009001 ± 0.000000 |
| UserBasedCF | 5 | 0.000253 ± 0.000000 | 0.001264 ± 0.000000 | 0.000632 ± 0.000000 |
| UserBasedCF | 10 | 0.000379 ± 0.000000 | 0.003793 ± 0.000000 | 0.001481 ± 0.000000 |
| UserBasedCF | 20 | 0.000442 ± 0.000000 | 0.008850 ± 0.000000 | 0.002797 ± 0.000000 |
| MatrixFactorization | 5 | 0.000421 ± 0.000146 | 0.002107 ± 0.000730 | 0.000973 ± 0.000402 |
| MatrixFactorization | 10 | 0.000337 ± 0.000193 | 0.003371 ± 0.001931 | 0.001363 ± 0.000708 |
| MatrixFactorization | 20 | 0.000295 ± 0.000097 | 0.005900 ± 0.001931 | 0.001977 ± 0.000703 |
| GeoHybrid | 5 | 0.000253 ± 0.000000 | 0.001264 ± 0.000000 | 0.000508 ± 0.000032 |
| GeoHybrid | 10 | 0.000169 ± 0.000073 | 0.001686 ± 0.000730 | 0.000634 ± 0.000252 |
| GeoHybrid | 20 | 0.000190 ± 0.000000 | 0.003793 ± 0.000000 | 0.001159 ± 0.000078 |

Quan sát: **Popularity** có NDCG@10 trung bình cao nhất trong lần chạy này. Chưa kiểm định ý nghĩa thống kê; không kết luận mô hình này tốt nhất mọi tình huống.

- Môi trường chạy: Python 3.10.0, NumPy 2.2.6, Numba 0.68.1.

## Số hit thực tế tại K=10

| Seed | Mô hình | User trúng target |
|---:|---|---:|
| 42 | Popularity | 11 |
| 42 | UserBasedCF | 3 |
| 42 | MatrixFactorization | 1 |
| 42 | GeoHybrid | 1 |
| 43 | MatrixFactorization | 3 |
| 43 | GeoHybrid | 2 |
| 44 | MatrixFactorization | 4 |
| 44 | GeoHybrid | 1 |

## Phân tích

Có 1,183/2,000 user trong nhóm chọn trước không có review học. Kết quả chính chỉ áp dụng nhóm warm-start còn lại, không mô tả chất lượng cho người dùng mới.
Nếu số hit của MF/GeoHybrid rất ít, một thay đổi vài thứ hạng có thể làm chỉ số biến động đáng kể; không nên diễn giải chênh lệch nhỏ thành ưu thế chắc chắn.
MF đang tối ưu dự đoán sao, không tối ưu trực tiếp tìm lại target trong top-K. Địa lý chỉ bổ sung mức gần lịch sử, chưa dùng danh mục hoặc ý định hiện tại. Đây là các giả thuyết cần kiểm chứng thêm khi giải thích vì sao mô hình phức tạp chưa thắng baseline.

- Lượt test Popularity trúng 11/791 user ở Top 10. So sánh ở đây chỉ với nhóm test này.
- MF có 1, 3, 4 hit theo các seed; GeoHybrid có 1, 2, 1. Số hit nhỏ khiến độ biến động thứ hạng đáng chú ý.

## Chọn cấu hình trên validation

| Alpha | Bandwidth (km) | NDCG@10 |
|---:|---:|---:|
| 0.25 | 5.0 | 0.001748 |
| 0.25 | 20.0 | 0.002275 |
| 0.5 | 5.0 | 0.001748 |
| 0.5 | 20.0 | 0.002851 |

## Loại trừ và giới hạn

```json
{
  "panel_users": 2000,
  "cold_user": 1183,
  "eligible": 791,
  "covered": 277,
  "empty_UserBasedCF": 28,
  "repeat_target": 26,
  "empty_Popularity": 1,
  "empty_MatrixFactorization": 1,
  "empty_GeoHybrid": 1
}
```

- Cửa sổ test có 296,049 user với review cuối dương, nhưng chỉ chọn 2,000 user trước loại trừ. Không gọi đây là chấm mọi user test.
- Review cuối >=4 sao chỉ là một target; các sở thích chưa quan sát không được biết.
- Metadata là ảnh chụp tĩnh; thành phố chính có thể không phải điểm đến tiếp theo.
- Mô hình demo học tất cả review, khác mô hình này. Không dùng checkpoint demo để tính các metric trên.
- Kết quả cũ trong results/report thuộc giao thức lấy mẫu review khác, không so chênh lệch trực tiếp.

## Tái lập

`python -m scripts.evaluate_full` rồi `python -m scripts.build_report`.
