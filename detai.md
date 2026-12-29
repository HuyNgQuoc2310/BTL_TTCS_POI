# Đề tài Thực tập Cơ sở — Nhóm 6 — VLVH

**Tên đề tài:** Tìm hiểu và thực nghiệm hệ khuyến nghị địa điểm ưa thích (POI) trên dữ liệu Yelp.

**Ngôn ngữ:** Python.

## Mục tiêu
- Trình bày bài toán hệ khuyến nghị và đặc trưng POI.
- Cài đặt Popularity, User-based Collaborative Filtering và Matrix Factorization.
- Mở rộng bằng GeoHybrid kết hợp MF với khoảng cách địa lý.
- So sánh Precision@K, Recall@K, NDCG@K, phân tích coverage và hạn chế.

## Phạm vi và sản phẩm
Thực nghiệm đánh giá offline chia toàn bộ nguồn 6.990.280 review Yelp theo thời gian, học mọi review trước mốc và chấm nhóm user validation/test được chọn cố định trước khi đánh giá. Mô hình phục vụ demo được huấn luyện riêng trên tất cả review hợp lệ. Coi review là tín hiệu gián tiếp về sở thích, không phải check-in. Khuyến nghị địa điểm chưa xem cho người dùng có lịch sử, trong thành phố hoạt động chính suy ra từ lịch sử học.

Chia thời gian train/validation/test; chọn tham số trên validation; chạy nhiều seed khởi tạo MF. Sản phẩm gồm mã nguồn, kiểm thử, bảng thực nghiệm, bản đồ minh họa, báo cáo và tài liệu bảo vệ. GeoHybrid là phương pháp lai ở quy mô bài tập, không tuyên bố thuật toán mới hoặc tái hiện GeoMF.
