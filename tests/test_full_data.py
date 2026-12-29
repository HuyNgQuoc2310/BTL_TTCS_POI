# Nạp `json` để dùng trong tệp này.
import json
# Lấy `Path` từ mô-đun `pathlib`.
from pathlib import Path
# Nạp `sqlite3` để dùng trong tệp này.
import sqlite3
# Nạp `tempfile` để dùng trong tệp này.
import tempfile
# Nạp `unittest` để dùng trong tệp này.
import unittest
# Lấy `closing` từ mô-đun `contextlib`.
from contextlib import closing
# Nạp `numpy` với tên `np` để dùng trong tệp này.
import numpy as np
# Lấy `build_database` từ mô-đun `src.poi_recommender.full_data`.
from src.poi_recommender.full_data import build_database
# Lấy `train_epoch`, `train_full` từ mô-đun `src.poi_recommender.models.full_mf`.
from src.poi_recommender.models.full_mf import train_epoch, train_full


# Định nghĩa lớp `FullDataTests` cho bước xử lý bên dưới.
class FullDataTests(unittest.TestCase):
    # Kiểm thử trường hợp `every_valid_review_including_repeats_is_trained` qua các điều kiện kiểm tra trong hàm.
    def test_every_valid_review_including_repeats_is_trained(self):
        # Dùng `tempfile.TemporaryDirectory()` trong khối rồi tự động kết thúc ngữ cảnh.
        with tempfile.TemporaryDirectory() as temp:
            # Lưu đường dẫn từ `temp` vào `root`.
            root = Path(temp)
            # Định nghĩa hàm `write` cho bước xử lý bên dưới.
            def write(name, rows):
                # Ghi nội dung văn bản trên `root / f'yelp_academic_dataset_{name}.json'` với `''.join((json.dumps(r) + '\n' for r in rows))`.
                (root / f'yelp_academic_dataset_{name}.json').write_text(''.join(json.dumps(r)+'\n' for r in rows),encoding='utf-8')
            # Ghi nội dung vào tệp hoặc phản hồi với `'user'`.
            write('user',[dict(user_id='u',name='U')])
            # Ghi nội dung vào tệp hoặc phản hồi với `'business'`.
            write('business',[dict(business_id='i',name='I',city='City',state='ST',latitude=10,longitude=20)])
            # Lưu danh sách tạo bằng cách duyệt nguồn dữ liệu vào `reviews` (đánh giá).
            reviews=[dict(review_id=str(i),user_id='u',business_id='i',stars=4,date='2020-01-01 00:00:00') for i in range(4)]
            # Cộng thêm giá trị tính từ biểu thức bên dưới vào `reviews` (đánh giá).
            reviews += [dict(review_id='missing-profile',user_id='v',business_id='j',stars=3,date='2020-02-01 00:00:00'),dict(user_id='u',business_id='i',stars=9,date='bad')]
            # Ghi nội dung vào tệp hoặc phản hồi với `'review'`.
            write('review',reviews)
            # Lưu `root / 'processed/yelp.sqlite'` vào `dest`.
            dest=root/'processed/yelp.sqlite'
            # Lưu kết quả của `build_database()` vào `manifest` (thông tin tổng hợp của dữ liệu).
            manifest=build_database(root,dest)
            # Gọi `assertEqual()` để thực hiện thao tác tại đây.
            self.assertEqual(manifest['training_rows'],5)
            # Gọi `assertEqual()` để thực hiện thao tác tại đây.
            self.assertEqual(manifest['audit']['reviews']['invalid'],1)
            # Dùng `closing(sqlite3.connect(dest))` trong khối rồi tự động kết thúc ngữ cảnh.
            with closing(sqlite3.connect(dest)) as db:
                # Gọi `assertEqual()` để thực hiện thao tác tại đây.
                self.assertEqual(db.execute('SELECT COUNT(*) FROM reviews WHERE uid=0 AND iid=0').fetchone()[0],4)
            # Lưu kết quả của `train_full()` vào `info`.
            info=train_full(dest,manifest,epochs=2,factors=2)
            # Gọi `assertEqual()` để thực hiện thao tác tại đây.
            self.assertEqual([r['visited_reviews'] for r in info['history']],[5,5])
            # Gọi `assertEqual()` để thực hiện thao tác tại đây.
            self.assertEqual(build_database(root,dest)['training_rows'],5)

    # Kiểm thử trường hợp `compiled_sgd_matches_single_observation_update` qua các điều kiện kiểm tra trong hàm.
    def test_compiled_sgd_matches_single_observation_update(self):
        # Lưu mảng NumPy từ `[[0.2, 0.3]]` vào `p`.
        p=np.array([[.2,.3]],dtype=np.float32)
        # Lưu mảng NumPy từ `[[0.4, 0.5]]` vào `q`.
        q=np.array([[.4,.5]],dtype=np.float32)
        # Lưu `(p.copy(), q.copy())` vào `oldp`, `oldq`.
        oldp,oldq=p.copy(),q.copy()
        # Lưu `(np.zeros(1, np.float32), np.zeros(1, np.float32))` vào `bu` (độ lệch người dùng), `bi` (độ lệch địa điểm).
        bu,bi=np.zeros(1,np.float32),np.zeros(1,np.float32)
        # Lưu `4 - (3 + float(oldp[0] @ oldq[0]))` vào `error` (sai số).
        error=4-(3+float(oldp[0]@oldq[0]))
        # Gọi `train_epoch()` để thực hiện thao tác tại đây.
        train_epoch(np.array([0],np.int32),np.array([0],np.int32),np.array([4],np.float32),np.array([0],np.int32),p,q,bu,bi,3.,.01,.05)
        # Gọi `assert_allclose()` để thực hiện thao tác tại đây.
        np.testing.assert_allclose(p,oldp+.01*(error*oldq-.05*oldp),rtol=1e-6)
        # Gọi `assert_allclose()` để thực hiện thao tác tại đây.
        np.testing.assert_allclose(q,oldq+.01*(error*oldp-.05*oldq),rtol=1e-6)
        # Gọi `assertAlmostEqual()` để thực hiện thao tác tại đây.
        self.assertAlmostEqual(float(bu[0]),.01*error,places=6)
