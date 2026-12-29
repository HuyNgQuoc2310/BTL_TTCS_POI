# Nạp `sqlite3` để dùng trong tệp này.
import sqlite3
# Nạp `tempfile` để dùng trong tệp này.
import tempfile
# Lấy `Path` từ mô-đun `pathlib`.
from pathlib import Path
# Nạp `unittest` để dùng trong tệp này.
import unittest
# Lấy `fit_engine`, `target_panel` từ mô-đun `scripts.evaluate_full`.
from scripts.evaluate_full import fit_engine, target_panel


# Định nghĩa lớp `FullEvaluationTests` cho bước xử lý bên dưới.
class FullEvaluationTests(unittest.TestCase):
    # Kiểm thử trường hợp `future_reviews_do_not_enter_model_or_popularity` qua các điều kiện kiểm tra trong hàm.
    def test_future_reviews_do_not_enter_model_or_popularity(self):
        # Dùng `tempfile.TemporaryDirectory()` trong khối rồi tự động kết thúc ngữ cảnh.
        with tempfile.TemporaryDirectory() as temp:
            # Lưu `Path(temp) / 'data.sqlite'` vào `source` (nguồn).
            source=Path(temp)/'data.sqlite'
            # Lưu kết quả của `connect()` vào `db` (kết nối cơ sở dữ liệu).
            db=sqlite3.connect(source)
            # Gọi `executescript()` để thực hiện thao tác tại đây.
            db.executescript('''CREATE TABLE users(uid INTEGER,user_id TEXT,name TEXT,has_profile INTEGER,n_reviews INTEGER);
                CREATE TABLE businesses(iid INTEGER,business_id TEXT,name TEXT,city TEXT,state TEXT,categories TEXT,latitude REAL,longitude REAL,n_reviews INTEGER);
                CREATE TABLE reviews(rid INTEGER,uid INTEGER,iid INTEGER,stars REAL,date TEXT);
                INSERT INTO users VALUES(0,'u','U',1,2),(1,'v','V',1,2);
                INSERT INTO businesses VALUES(0,'a','A','City','ST','Food',10,20,99),(1,'b','B','City','ST','Food',10,20,99);
                INSERT INTO reviews VALUES(1,0,0,5,'2020-01-01'),(2,1,1,4,'2020-01-01'),(3,0,1,5,'2021-01-01'),(4,1,0,1,'2021-01-02');''')
            # Chạy câu lệnh sql trên `db` với `'ALTER TABLE reviews ADD COLUMN review_id TEXT'`.
            db.execute('ALTER TABLE reviews ADD COLUMN review_id TEXT')
            # Lưu giao dịch hiện tại trên `db`.
            db.commit();db.close()
            # Lưu kết quả của `fit_engine()` vào `engine`, `count` (số lượng).
            engine,count=fit_engine(source,'2021-01-01',42,epochs=1)
            # Thử thực hiện khối này để có thể xử lý các ngoại lệ ở nhánh bên dưới.
            try:
                # Gọi `assertEqual()` để thực hiện thao tác tại đây.
                self.assertEqual(count,2)
                # Gọi `assertEqual()` để thực hiện thao tác tại đây.
                self.assertEqual(engine.metadata[0]['n_reviews'],1)
                # Lưu kết quả của `recommend()` vào `result`.
                result=engine.recommend('u','Popularity',5)
                # Gọi `assertEqual()` để thực hiện thao tác tại đây.
                self.assertEqual(len(result['history']),1)
                # Gọi `assertEqual()` để thực hiện thao tác tại đây.
                self.assertEqual(result['recommendations'][0]['business_id'],'b')
                # Gọi `assertEqual()` để thực hiện thao tác tại đây.
                self.assertEqual(result['recommendations'][0]['evidence']['review_count'],1)
                # Lưu `engine.recommend('u', 'GeoHybrid', 5)['recommendations'][0]` vào `hybrid`.
                hybrid=engine.recommend('u','GeoHybrid',5)['recommendations'][0]
                # Gọi `assertAlmostEqual()` để thực hiện thao tác tại đây.
                self.assertAlmostEqual(hybrid['evidence']['mf_component']+hybrid['evidence']['geo_component'],hybrid['score'])
            # Đóng tài nguyên trên `engine.db`.
            finally:engine.db.close()
            # Lưu kết quả của `target_panel()` vào `panel`, `counts` (các bộ đếm).
            panel,counts=target_panel(source,'2021-01-01',None,20,42)
            # Gọi `assertEqual()` để thực hiện thao tác tại đây.
            self.assertEqual(panel,[('u','b')])
            # Gọi `assertEqual()` để thực hiện thao tác tại đây.
            self.assertEqual(counts['positive_users'],1)
