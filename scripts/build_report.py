"""Create report artifacts exclusively from the completed full-source evaluation."""
# Nạp `json` để dùng trong tệp này.
import json
# Nạp `re` để dùng trong tệp này.
import re
# Lấy `Path` từ mô-đun `pathlib`.
from pathlib import Path
# Lấy `Document` từ mô-đun `docx`.
from docx import Document
# Lấy `Pt`, `Inches` từ mô-đun `docx.shared`.
from docx.shared import Pt, Inches as DocInches
# Lấy `Presentation` từ mô-đun `pptx`.
from pptx import Presentation
# Lấy `Inches`, `Pt` từ mô-đun `pptx.util`.
from pptx.util import Inches, Pt as SlidePt
# Nạp `matplotlib` để dùng trong tệp này.
import matplotlib
# Gọi `use()` để thực hiện thao tác tại đây.
matplotlib.use('Agg')
# Nạp `matplotlib.pyplot` với tên `plt` để dùng trong tệp này.
import matplotlib.pyplot as plt

# Lưu `Path(__file__).resolve().parents[1]` vào `ROOT`.
ROOT=Path(__file__).resolve().parents[1]


# Đưa nội dung Markdown vào tài liệu báo cáo.
def add_markdown(doc,path):
    # Lưu `None` vào `table`.
    table=None
    # Lưu `False` vào `code`.
    code=False
    # Duyệt kết quả của `splitlines()` và nhận `line` ở mỗi lượt.
    for line in path.read_text(encoding='utf-8').splitlines():
        # Xét trường hợp `line.startswith('```')` trước khi chạy nhánh này.
        if line.startswith('```'):code=not code;continue
        # Xử lý trường hợp kết quả của `strip()` rỗng hoặc có giá trị sai.
        if not line.strip():continue
        # Xét trường hợp `line.startswith('|')` trước khi chạy nhánh này.
        if line.startswith('|'):
            # Xét trường hợp `set(line.replace('|', '').strip()) <= set('-: ')` trước khi chạy nhánh này.
            if set(line.replace('|','').strip())<=set('-: '):continue
            # Lưu danh sách tạo bằng cách duyệt nguồn dữ liệu vào `cells`.
            cells=[s.strip() for s in line.strip('|').split('|')]
            # Xét trường hợp `table is None` trước khi chạy nhánh này.
            if table is None:table=doc.add_table(rows=0,cols=len(cells));table.style='Table Grid'
            # Duyệt kết quả của `zip()` và nhận `cell`, `text` ở mỗi lượt.
            for cell,text in zip(table.add_row().cells,cells):cell.text=text
            # Bỏ qua phần còn lại của lượt này và chuyển sang lượt kế tiếp.
            continue
        # Lưu `None` vào `table`.
        table=None
        # Lưu kết quả của `replace()` vào `text`.
        text=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',r'\1 (\2)',line).replace('**','').replace('`','')
        # Xét trường hợp `line.startswith('#')` trước khi chạy nhánh này.
        if line.startswith('#'):doc.add_heading(text.lstrip('# '),min(len(line)-len(line.lstrip('#')),3))
        # Xét trường hợp `line.startswith('- ')` trước khi chạy nhánh này.
        elif line.startswith('- '):doc.add_paragraph(text[2:],style='List Bullet')
        # Gọi `add_paragraph()` để thực hiện thao tác tại đây.
        else:doc.add_paragraph(text)


# Tạo tài liệu và slide từ kết quả thực nghiệm.
def main():
    # Lưu `ROOT / 'results/full_evaluation/experiment.json'` vào `source` (nguồn).
    source=ROOT/'results/full_evaluation/experiment.json'
    # Xử lý trường hợp kết quả của `exists()` rỗng hoặc có giá trị sai.
    if not source.exists():raise SystemExit('Run python -m scripts.evaluate_full first; no sampled results will be substituted.')
    # Lưu dữ liệu đọc từ chuỗi JSON từ `source.read_text(encoding='utf-8')` vào `result`.
    result=json.loads(source.read_text(encoding='utf-8'))
    # Lưu `(result['setup'], result['summary'])` vào `setup`, `summary`.
    setup,summary=result['setup'],result['summary']
    # Xét trường hợp `'runtime' not in setup` trước khi chạy nhánh này.
    if 'runtime' not in setup:
        # Nạp `numba`, `numpy`, `platform` để dùng trong tệp này.
        import numba,numpy,platform
        # Lưu bảng tra cứu vào `setup['runtime']`.
        setup['runtime']=dict(python=platform.python_version(),numpy=numpy.__version__,numba=numba.__version__)
        # Ghi nội dung văn bản trên `source` với `json.dumps(result, indent=2)`.
        source.write_text(json.dumps(result,indent=2),encoding='utf-8')
    # Lưu `result['runs'][0]['counts']` vào `counts` (các bộ đếm).
    counts=result['runs'][0]['counts']
    # Lưu `counts.get('covered', 0) / counts['eligible']` vào `coverage`.
    coverage=counts.get('covered',0)/counts['eligible']
    # Lưu giá trị lớn nhất từ `summary` vào `winner`.
    winner=max(summary,key=lambda n:summary[n]['ndcg_at_10']['mean'])
    # Lưu `setup['selected_geo']` vào `geo` (điểm địa lý).
    geo=setup['selected_geo']
    # Lưu giá trị tính từ biểu thức bên dưới vào `lines`.
    lines=['# Kết quả đánh giá theo thời gian trên nguồn Yelp đầy đủ','',f"Nguồn: {setup['total_reviews']:,} review. Dữ liệu huấn luyện không lấy mẫu; nhóm người đánh giá có lấy mẫu cố định.",'',f"- Bắt đầu validation: {setup['validation_start']}; bắt đầu test: {setup['test_start']}.",f"- Review học validation: {setup['validation_train_rows']:,}; học test (train + validation): {setup['test_train_rows']:,}.",f"- Nhóm user dương validation/test trước loại trừ: {setup['validation_panel']['sampled_positive_users']:,} / {setup['test_panel']['sampled_positive_users']:,}.",f"- Nhóm test đủ điều kiện: {counts['eligible']:,}; target thuộc catalog: {counts.get('covered',0):,} ({coverage:.2%}).",'- Target ngoài catalog vẫn đóng góp 0. Cold user và target đã xem được loại và công bố.',f"- MF: 10 factors, 15 epoch, lr=0,01, L2=0,05. GeoHybrid chọn alpha={geo['geo_weight']}, bandwidth={geo['bandwidth_km']} km.",'- Seed MF: 42,43,44. ± là độ lệch chuẩn khởi tạo, không phải khoảng tin cậy. Popularity/UserCF tính một lần vì xác định.','','| Mô hình | K | Precision | Recall | NDCG |','|---|---:|---:|---:|---:|']
    # Duyệt kết quả của `items()` và nhận `model` (mô hình), `metrics` (chỉ số đánh giá) ở mỗi lượt.
    for model,metrics in summary.items():
        # Duyệt `(5, 10, 20)` và nhận `k` ở mỗi lượt.
        for k in (5,10,20):
            # Lưu danh sách tạo bằng cách duyệt nguồn dữ liệu vào `values`.
            values=[f"{metrics[f'{m}_at_{k}']['mean']:.6f} ± {metrics[f'{m}_at_{k}']['std']:.6f}" for m in ('precision','recall','ndcg')]
            # Thêm phần tử vào cuối danh sách trên `lines` với `f'| {model} | {k} | ' + ' | '.join(values) + ' |'`.
            lines.append(f'| {model} | {k} | '+' | '.join(values)+' |')
    # Cộng thêm giá trị tính từ biểu thức bên dưới vào `lines`.
    lines+=['',f'Quan sát: **{winner}** có NDCG@10 trung bình cao nhất trong lần chạy này. Chưa kiểm định ý nghĩa thống kê; không kết luận mô hình này tốt nhất mọi tình huống.',f"",f"- Môi trường chạy: Python {setup['runtime']['python']}, NumPy {setup['runtime']['numpy']}, Numba {setup['runtime']['numba']}.",'','## Số hit thực tế tại K=10','','| Seed | Mô hình | User trúng target |','|---:|---|---:|']
    # Duyệt `result['runs']` và nhận `run` ở mỗi lượt.
    for run in result['runs']:
        # Duyệt kết quả của `items()` và nhận `model` (mô hình), `metrics` (chỉ số đánh giá) ở mỗi lượt.
        for model,metrics in run['metrics'].items():lines.append(f"| {run['seed']} | {model} | {round(metrics['recall_at_10']*run['counts']['eligible'])} |")
    # Cộng thêm giá trị tính từ biểu thức bên dưới vào `lines`.
    lines+=['','## Phân tích', '',f"Có {counts.get('cold_user',0):,}/{counts['panel_users']:,} user trong nhóm chọn trước không có review học. Kết quả chính chỉ áp dụng nhóm warm-start còn lại, không mô tả chất lượng cho người dùng mới.", 'Nếu số hit của MF/GeoHybrid rất ít, một thay đổi vài thứ hạng có thể làm chỉ số biến động đáng kể; không nên diễn giải chênh lệch nhỏ thành ưu thế chắc chắn.', 'MF đang tối ưu dự đoán sao, không tối ưu trực tiếp tìm lại target trong top-K. Địa lý chỉ bổ sung mức gần lịch sử, chưa dùng danh mục hoặc ý định hiện tại. Đây là các giả thuyết cần kiểm chứng thêm khi giải thích vì sao mô hình phức tạp chưa thắng baseline.']
    # Cộng thêm giá trị tính từ biểu thức bên dưới vào `lines`.
    lines+=['',f"- Lượt test Popularity trúng {round(summary['Popularity']['recall_at_10']['mean']*counts['eligible'])}/{counts['eligible']} user ở Top 10. So sánh ở đây chỉ với nhóm test này.",f"- MF có {', '.join(str(round(r['metrics']['MatrixFactorization']['recall_at_10']*r['counts']['eligible'])) for r in result['runs'])} hit theo các seed; GeoHybrid có {', '.join(str(round(r['metrics']['GeoHybrid']['recall_at_10']*r['counts']['eligible'])) for r in result['runs'])}. Số hit nhỏ khiến độ biến động thứ hạng đáng chú ý."]
    # Lưu giá trị tính từ biểu thức bên dưới vào `trials`.
    trials=json.loads((source.parent/'validation.json').read_text(encoding='utf-8'))['trials']
    # Cộng thêm giá trị tính từ biểu thức bên dưới vào `lines`.
    lines+=['','## Chọn cấu hình trên validation','','| Alpha | Bandwidth (km) | NDCG@10 |','|---:|---:|---:|']
    # Duyệt `trials` và nhận `trial` ở mỗi lượt.
    for trial in trials:lines.append(f"| {trial['geo_weight']} | {trial['bandwidth_km']} | {trial['ndcg_at_10']:.6f} |")
    # Cộng thêm giá trị tính từ biểu thức bên dưới vào `lines`.
    lines+=['','## Loại trừ và giới hạn','','```json',json.dumps(counts,indent=2),'```','',f"- Cửa sổ test có {setup['test_panel']['positive_users']:,} user với review cuối dương, nhưng chỉ chọn {setup['test_panel']['sampled_positive_users']:,} user trước loại trừ. Không gọi đây là chấm mọi user test.",'- Review cuối >=4 sao chỉ là một target; các sở thích chưa quan sát không được biết.', '- Metadata là ảnh chụp tĩnh; thành phố chính có thể không phải điểm đến tiếp theo.', '- Mô hình demo học tất cả review, khác mô hình này. Không dùng checkpoint demo để tính các metric trên.', '- Kết quả cũ trong results/report thuộc giao thức lấy mẫu review khác, không so chênh lệch trực tiếp.', '', '## Tái lập', '', '`python -m scripts.evaluate_full` rồi `python -m scripts.build_report`.']
    # Lưu `source.parent / 'ket_qua.md'` vào `results_path`.
    results_path=source.parent/'ket_qua.md';results_path.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    # Lưu `ROOT / 'file_thua/deliverables'` vào `out`.
    out=ROOT/'file_thua/deliverables';out.mkdir(exist_ok=True)
    # Lưu danh sách từ `summary` vào `names`.
    names=list(summary)
    # Lưu kết quả của `subplots()` vào `fig`, `axes`.
    fig,axes=plt.subplots(1,2,figsize=(10,4))
    # Duyệt kết quả của `zip()` và nhận `ax`, `metric` ở mỗi lượt.
    for ax,metric in zip(axes,('ndcg','recall')):
        # Gọi `bar()` để thực hiện thao tác tại đây.
        ax.bar(names,[summary[n][metric+'_at_10']['mean'] for n in names],yerr=[summary[n][metric+'_at_10']['std'] for n in names],capsize=4,color=['#64748b','#0d9488','#2563eb','#f97316'])
        # Gọi `set_title()` để thực hiện thao tác tại đây.
        ax.set_title(metric.upper()+'@10');ax.tick_params(axis='x',rotation=20,labelsize=8);ax.set_ylim(bottom=0);ax.grid(axis='y',alpha=.2)
    # Gọi `suptitle()` để thực hiện thao tác tại đây.
    fig.suptitle(f"Full-source temporal training | {counts['eligible']} eligible test-panel users")
    # Gọi `tight_layout()` để thực hiện thao tác tại đây.
    fig.tight_layout();fig.savefig(out/'so_sanh.png',dpi=200);plt.close(fig)
    # Lưu kết quả của `Document()` vào `doc`.
    doc=Document();doc.styles['Normal'].font.name='Times New Roman';doc.styles['Normal'].font.size=Pt(12)
    # Gọi `add_heading()` để thực hiện thao tác tại đây.
    doc.add_heading('BÁO CÁO THỰC TẬP CƠ SỞ',0);doc.add_paragraph('Hệ khuyến nghị địa điểm ưa thích trên dữ liệu Yelp\nNhóm 6 — VLVH')
    # Gọi `add_paragraph()` để thực hiện thao tác tại đây.
    doc.add_paragraph('Thành viên: ........................................\nLớp: ........................................\nGiảng viên: ........................................')
    # Gọi `add_page_break()` để thực hiện thao tác tại đây.
    doc.add_page_break();add_markdown(doc,ROOT/'file_thua/docs/bao_cao_tong_hop.md');doc.add_page_break();add_markdown(doc,results_path);doc.add_picture(str(out/'so_sanh.png'),width=DocInches(6))
    # Gọi `add_page_break()` để thực hiện thao tác tại đây.
    doc.add_page_break();doc.add_heading('Phụ lục — Quy trình demo',1);add_markdown(doc,ROOT/'file_thua/docs/bao_ve.md');doc.save(out/'bao_cao.docx')
    # Lưu kết quả của `Presentation()` vào `prs`.
    prs=Presentation();prs.slide_width=Inches(13.333);prs.slide_height=Inches(7.5)
    # Định nghĩa hàm `slide` cho bước xử lý bên dưới.
    def slide(title,bullets,note=''):
        # Lưu kết quả của `add_slide()` vào `s`.
        s=prs.slides.add_slide(prs.slide_layouts[1]);s.shapes.title.text=title;s.shapes.title.text_frame.paragraphs[0].font.size=SlidePt(29)
        # Lưu `s.placeholders[1].text_frame` vào `frame`.
        frame=s.placeholders[1].text_frame;frame.clear()
        # Duyệt kết quả của `enumerate()` và nhận `i`, `text` ở mỗi lượt.
        for i,text in enumerate(bullets):
            # Lưu giá trị được chọn theo điều kiện trên dòng này vào `p`.
            p=frame.paragraphs[0] if not i else frame.add_paragraph();p.text=text;p.font.size=SlidePt(22);p.space_after=SlidePt(15)
        # Lưu `note` vào `s.notes_slide.notes_text_frame.text`.
        s.notes_slide.notes_text_frame.text=note;return s
    # Gọi `slide()` để thực hiện thao tác tại đây.
    slide('HỆ KHUYẾN NGHỊ ĐỊA ĐIỂM YELP',['Nhóm 6 — Thực tập Cơ sở — VLVH','Dữ liệu đầy đủ · Bốn mô hình · Demo tương tác'])
    # Gọi `slide()` để thực hiện thao tác tại đây.
    slide('Bài toán',['Top-K địa điểm chưa có trong lịch sử học.','Ứng viên thuộc thành phố chính suy ra từ lịch sử.','Review là tín hiệu gián tiếp về sở thích, không phải check-in.','Không có GPS hiện tại hoặc xác minh danh tính ngoài đời.'])
    # Gọi `slide()` để thực hiện thao tác tại đây.
    slide('Dữ liệu và xử lý',[f"{setup['total_reviews']:,} review hợp lệ từ toàn bộ JSON.",'SQLite và chỉ mục: người dùng, địa điểm, thời gian.','Giữ review trùng cặp khi học MF; UserCF lấy trung bình theo cặp.','Mảng số gọn + Numba; checkpoint demo lưu trên đĩa.'])
    # Gọi `slide()` để thực hiện thao tác tại đây.
    slide('Hai phạm vi mô hình',['Demo: học tất cả review, phục vụ gợi ý trực tiếp.','Đánh giá: học dữ liệu trước mốc, test ở phía sau.',f"Validation: {setup['validation_start']}; test: {setup['test_start']}.",'Không dùng checkpoint demo để tính metric test.'])
    # Gọi `slide()` để thực hiện thao tác tại đây.
    slide('Popularity và UserCF',['Popularity: đếm review trong dữ liệu học.','UserCF: cosine trên tập giao × hệ số co theo số POI chung.','200 ứng viên hàng xóm → tối đa 10 hàng xóm.','Dự đoán từ chênh rating của hàng xóm; có thể trả thiếu K.'])
    # Gọi `slide()` để thực hiện thao tác tại đây.
    slide('Matrix Factorization',['r̂(u,i) = μ + bᵤ + bᵢ + pᵤᵀqᵢ','10 nhân tố; 15 epoch; learning rate 0,01; L2=0,05.','Cập nhật SGD trên mọi review thuộc phạm vi học.','Tối ưu sao chưa đồng nghĩa tối ưu trực tiếp ranking.'])
    # Gọi `slide()` để thực hiện thao tác tại đây.
    slide('GeoHybrid',['g(u,i) = trung bình exp(−distance / bandwidth).','score = (1−α) × MF chuẩn hóa + α × g.',f"Validation chọn α={geo['geo_weight']}, bandwidth={geo['bandwidth_km']} km.",'Phương pháp lai tự cài, không tuyên bố tái hiện GeoMF.'])
    # Gọi `slide()` để thực hiện thao tác tại đây.
    slide('Phạm vi đánh giá',[f"Học test từ {setup['test_train_rows']:,} review trước mốc.",f"Chọn trước {setup['test_panel']['sampled_positive_users']:,} user test dương; còn {counts['eligible']:,} đủ điều kiện.",f"Coverage: {coverage:.2%}; ngoài catalog vẫn nhận điểm 0.",'K=5/10/20; ba seed MF. Nhóm đánh giá có lấy mẫu.'])
    # Gọi `slide()` để thực hiện thao tác tại đây.
    slide('Chỉ số',['Mỗi user: một target dương cuối cửa sổ.','Precision@K=hit/K; Recall@K=hit.','NDCG thưởng cao hơn nếu target đứng đầu.','Độ lệch chuẩn seed không phải khoảng tin cậy.'])
    # Lưu kết quả của `slide()` vào `s`.
    s=slide('Kết quả thực nghiệm',[]);s.shapes.add_picture(str(out/'so_sanh.png'),Inches(.8),Inches(1.6),width=Inches(11.6))
    # Gọi `slide()` để thực hiện thao tác tại đây.
    slide('Diễn giải',[f'{winner} có NDCG@10 trung bình cao nhất trong lần chạy này.','Đối chiếu số hit và coverage, không chỉ thứ hạng mô hình.','Chưa có kiểm định thống kê hoặc nhiều mẫu user độc lập.','Không suy rộng thành hiệu quả với mọi người dùng Yelp.'])
    # Gọi `slide()` để thực hiện thao tác tại đây.
    slide('Demo so sánh A/B',['python run.py → chọn tình huống → hai mô hình → So sánh.','Xem review thật, điểm và thành phần giải thích.','Bấm địa điểm để xem trên bản đồ; bật/tắt lịch sử.','Đổi lựa chọn phải cập nhật kết quả.'], 'Dùng ba nút tình huống; không chọn người vì mô hình thắng. Cấu hình địa lý được đọc từ validation cùng nguồn, checkpoint MF demo học mọi review.')
    # Gọi `slide()` để thực hiện thao tác tại đây.
    slide('Giới hạn và hướng phát triển',['Review không phải toàn bộ sở thích; cold-start chưa giải quyết.','Chưa dùng danh mục để học, có thể gợi ý dịch vụ khác sở thích.','Nhóm đánh giá hữu hạn; metadata tĩnh; một thành phố chính.','Tiếp theo: ranking loss, danh mục và nhiều cửa sổ thời gian.'])
    # Gọi `slide()` để thực hiện thao tác tại đây.
    slide('Tài liệu tham khảo',['Yelp Open Dataset.','Koren, Bell, Volinsky (2009) — Matrix Factorization Techniques.','Wang và cộng sự (2018) — POI-Specific Geographical Influence.'],'Liên kết và DOI đầy đủ trong báo cáo Word.')
    # Lưu tệp kết quả trên `prs` với `out / 'thuyet_trinh.pptx'`.
    prs.save(out/'thuyet_trinh.pptx')
    # In thông tin tiến độ hoặc kết quả với `'Generated full-source evaluation report, Word, 14 slides and chart.'`.
    print('Generated full-source evaluation report, Word, 14 slides and chart.',flush=True)


# Xét trường hợp `__name__ == '__main__'` trước khi chạy nhánh này.
if __name__=='__main__':main()
