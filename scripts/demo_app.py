"""Chạy demo gợi ý địa điểm Yelp trong terminal."""
import argparse
from pathlib import Path
import sys


def choose_user(engine):
    while True:
        query = input('Nhập tên hoặc ID người dùng (Enter để xem hồ sơ mẫu, q để thoát): ').strip()
        if query.casefold() == 'q':
            return None

        if not query and hasattr(engine, 'presets'):
            users = engine.presets()
        else:
            users = engine.search_users(query)['users']
        if not users:
            print('Không tìm thấy người dùng.')
            continue

        users = users[:10]
        for number, user in enumerate(users, 1):
            label = f"{user['label']} | " if 'label' in user else ''
            print(f"{number}. {label}{user['name']} ({user['user_id']}) | {user['history_count']} lượt đánh giá")

        selection = input('Chọn số thứ tự (Enter để tìm lại): ').strip()
        if selection.isascii() and selection.isdecimal() and len(selection) <= 2:
            number = int(selection)
            if 1 <= number <= len(users):
                return users[number - 1]['user_id']
        if selection:
            print('Số thứ tự không hợp lệ.')


def show_results(results):
    first = results[0]
    user = first['user']
    history = first['history']
    city = first.get('city_display', first['city'])
    print(f"\nNgười dùng {user['name']} ({user['user_id']})")
    print(f"Khu vực gợi ý {city} | {first['candidate_count']} địa điểm ứng viên")
    print(f"\nLịch sử ({min(5, len(history))}/{len(history)} lượt đánh giá gần nhất)")
    for place in history[:5]:
        print(f"  {place['date']} | {place['stars']} sao | {place.get('name') or place['business_id']}")

    for result in results:
        print(f"\n{result['model']} | Top {result['k']}")
        if not result['recommendations']:
            print('  Không có địa điểm phù hợp.')
        for place in result['recommendations']:
            name = place.get('name') or place['business_id']
            print(f"  {place['rank']}. {name} | Điểm {place['score']:.4f}")
            evidence = place.get('evidence', {})
            if 'geo_component' in evidence:
                print(f"     MF {evidence['mf_component']:.4f} + địa lý {evidence['geo_component']:.4f}")


def main():
    for stream in (sys.stdout, sys.stderr):
        if not stream.isatty() and hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8')

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sample', action='store_true', help='Dùng mô hình thí nghiệm trên dữ liệu mẫu.')
    parser.add_argument('--data-dir', type=Path, help='Thư mục dữ liệu từ scripts.prepare_full.')
    parser.add_argument('--user', help='ID người dùng. Nếu bỏ qua, tìm và chọn hồ sơ trong terminal.')
    parser.add_argument('--top-k', type=int, choices=range(1, 21), metavar='1-20', default=5)
    parser.add_argument('--models', nargs='+',
                        choices=('Popularity', 'UserBasedCF', 'MatrixFactorization', 'GeoHybrid'),
                        default=('MatrixFactorization', 'GeoHybrid'))
    args = parser.parse_args()

    try:
        if args.sample:
            from src.poi_recommender.demo import DemoEngine
            engine = DemoEngine()
        else:
            from src.poi_recommender.full_demo import FullDemoEngine
            engine = FullDemoEngine(args.data_dir / 'yelp.sqlite') if args.data_dir else FullDemoEngine()
    except (ValueError, FileNotFoundError) as error:
        parser.error(str(error))

    try:
        if args.user is not None:
            show_results([engine.recommend(args.user, model, args.top_k) for model in args.models])
            return

        print('Demo gợi ý địa điểm Yelp\n')
        while user_id := choose_user(engine):
            try:
                show_results([engine.recommend(user_id, model, args.top_k) for model in args.models])
            except ValueError as error:
                print(error)
            print()
    except ValueError as error:
        parser.error(str(error))
    except (EOFError, KeyboardInterrupt):
        print()


if __name__ == '__main__':
    main()
