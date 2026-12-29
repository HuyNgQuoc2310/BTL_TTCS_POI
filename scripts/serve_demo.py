"""Serve generated results over localhost with a valid browser referrer."""
# Nạp `argparse` để dùng trong tệp này.
import argparse
# Nạp `csv` để dùng trong tệp này.
import csv
# Lấy `partial` từ mô-đun `functools`.
from functools import partial
# Lấy `SimpleHTTPRequestHandler`, `ThreadingHTTPServer` từ mô-đun `http.server`.
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
# Lấy `Path` từ mô-đun `pathlib`.
from pathlib import Path
# Nạp `webbrowser` để dùng trong tệp này.
import webbrowser

# Lấy `RESULTS_DIR` từ mô-đun `src.poi_recommender.config`.
from src.poi_recommender.config import RESULTS_DIR
# Lấy `write_recommendation_map` từ mô-đun `src.poi_recommender.export`.
from src.poi_recommender.export import write_recommendation_map


# Định nghĩa lớp `DemoHandler` cho bước xử lý bên dưới.
class DemoHandler(SimpleHTTPRequestHandler):
    # Xử lý yêu cầu GET và gửi dữ liệu tương ứng với đường dẫn.
    def do_GET(self):
        # Xét trường hợp `self.path == '/'` trước khi chạy nhánh này.
        if self.path == '/':
            # Lưu kết quả của `encode()` vào `body`.
            body = ('<!doctype html><html lang="vi"><meta charset="utf-8">'
                    '<title>Ban do cu</title><h1>Đây là server bản đồ cũ</h1>'
                    '<p>Chạy <code>python run.py</code> để mở ứng dụng Yelp tương tác.</p>'
                    '<p><a href="/report/recommendations_map.html">Xem bản đồ tĩnh cũ</a></p></html>').encode('utf-8')
            # Gửi mã trạng thái http trên `self` với `200`.
            self.send_response(200)
            # Gửi header http trên `self` với `'Content-Type'`.
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            # Gửi header http trên `self` với `'Content-Length'`.
            self.send_header('Content-Length', str(len(body)))
            # Kết thúc phần header http trên `self`.
            self.end_headers()
            # Ghi nội dung vào tệp hoặc phản hồi trên `self.wfile` với `body`.
            self.wfile.write(body)
            # Kết thúc hàm tại đây.
            return
        # Gọi `do_GET()` để thực hiện thao tác tại đây.
        super().do_GET()

    # Bổ sung các header phản hồi trước khi gửi nội dung.
    def end_headers(self):
        # Gửi header http trên `self` với `'Referrer-Policy'`.
        self.send_header('Referrer-Policy', 'strict-origin-when-cross-origin')
        # Kết thúc phần header http trên `super()`.
        super().end_headers()


# Phục vụ giao diện demo và kết quả đã chuẩn bị.
def main():
    # Lưu kết quả của `ArgumentParser()` vào `parser` (bộ đọc tham số dòng lệnh).
    parser = argparse.ArgumentParser(description=__doc__)
    # Khai báo một tùy chọn dòng lệnh trên `parser` với `'--port'`.
    parser.add_argument('--port', type=int, default=None)
    # Khai báo một tùy chọn dòng lệnh trên `parser` với `'--no-browser'`.
    parser.add_argument('--no-browser', action='store_true')
    # Lưu tham số đọc được từ dòng lệnh vào `args` (tham số dòng lệnh).
    args = parser.parse_args()
    # Xét trường hợp `args.port is not None and (not 1 <= args.port <= 65535)` trước khi chạy nhánh này.
    if args.port is not None and not 1 <= args.port <= 65535:
        # Gọi `error()` để thực hiện thao tác tại đây.
        parser.error('port must be between 1 and 65535')
    # Lưu `RESULTS_DIR / 'report'` vào `report` (báo cáo).
    report = RESULTS_DIR / 'report'
    # Lưu `report / 'recommendations.csv'` vào `source` (nguồn).
    source = report / 'recommendations.csv'
    # Xử lý trường hợp kết quả của `exists()` rỗng hoặc có giá trị sai.
    if not source.exists():
        # Gọi `error()` để thực hiện thao tác tại đây.
        parser.error('Run python -m scripts.run_report first to create recommendations.')
    # Regenerate only the maps, without training or changing experiment results.
    for directory in (RESULTS_DIR, report):
        # Lưu `directory / 'recommendations.csv'` vào `csv_path`.
        csv_path = directory / 'recommendations.csv'
        # Xét trường hợp `csv_path.exists()` trước khi chạy nhánh này.
        if csv_path.exists():
            # Dùng `csv_path.open(encoding='utf-8-sig', newline='')` trong khối rồi tự động kết thúc ngữ cảnh.
            with csv_path.open(encoding='utf-8-sig', newline='') as handle:
                # Lưu danh sách từ `csv.DictReader(handle)` vào `rows` (bản ghi).
                rows = list(csv.DictReader(handle))
            # Duyệt `rows` (bản ghi) và nhận `row` (bản ghi) ở mỗi lượt.
            for row in rows:
                # Lưu số nguyên từ `row['rank']` vào `row['rank']`.
                row['rank'] = int(row['rank'])
            # Gọi `write_recommendation_map()` để thực hiện thao tác tại đây.
            write_recommendation_map(rows, directory / 'recommendations_map.html')
    # Lưu kết quả của `partial()` vào `handler`.
    handler = partial(DemoHandler, directory=str(RESULTS_DIR))
    # Thử thực hiện khối này để có thể xử lý các ngoại lệ ở nhánh bên dưới.
    try:
        # Thử thực hiện khối này để có thể xử lý các ngoại lệ ở nhánh bên dưới.
        try:
            # Lưu kết quả của `ThreadingHTTPServer()` vào `server`.
            server = ThreadingHTTPServer(('127.0.0.1', args.port or 8000), handler)
        # Xử lý ngoại lệ `OSError` trong khối thử.
        except OSError:
            # Xét trường hợp `args.port is not None` trước khi chạy nhánh này.
            if args.port is not None:
                # Dừng nhánh hiện tại và báo lỗi đang được xử lý.
                raise
            # Lưu kết quả của `ThreadingHTTPServer()` vào `server`.
            server = ThreadingHTTPServer(('127.0.0.1', 0), handler)
    # Xử lý ngoại lệ `OSError` trong khối thử.
    except OSError as error:
        # Gọi `error()` để thực hiện thao tác tại đây.
        parser.error(f'Cannot start server: {error}. Try --port 8001.')
    # Lưu `f'http://127.0.0.1:{server.server_port}/report/recommendations_map.html'` vào `url`.
    url = f'http://127.0.0.1:{server.server_port}/report/recommendations_map.html'
    # In thông tin tiến độ hoặc kết quả với `f'Demo: {url}\nKeep this terminal open. Ctrl+C to stop.'`.
    print(f'Demo: {url}\nKeep this terminal open. Ctrl+C to stop.', flush=True)
    # Xử lý trường hợp `args.no_browser` rỗng hoặc có giá trị sai.
    if not args.no_browser:
        # Gọi `open()` để thực hiện thao tác tại đây.
        webbrowser.open(url)
    # Thử thực hiện khối này để có thể xử lý các ngoại lệ ở nhánh bên dưới.
    try:
        # Gọi `serve_forever()` để thực hiện thao tác tại đây.
        server.serve_forever()
    # Xử lý ngoại lệ `KeyboardInterrupt` trong khối thử.
    except KeyboardInterrupt:
        # Để trống nhánh này một cách có chủ ý.
        pass
    # Luôn chạy khối này sau bước thử để hoàn tất xử lý.
    finally:
        # Gọi `server_close()` để thực hiện thao tác tại đây.
        server.server_close()


# Chỉ chạy chương trình khi tệp được gọi trực tiếp.
if __name__ == '__main__':
    # Gọi hàm chính để bắt đầu chương trình.
    main()
