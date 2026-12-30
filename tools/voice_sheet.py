"""Write the script for voice actors (loi-thoai.xlsx) and the list that ties file numbers to lines (voice_ids.json).

    python tools/voice_sheet.py loi-thoai.xlsx
    python tools/voice_sheet.py loi-thoai-moi.xlsx --new     only what nobody has recorded yet
"""
import json, re, sys, unicodedata
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation
sys.path.insert(0, str(Path(__file__).parent))
import voice as v

HERE = Path(__file__).parent
SAME = {'khoa': 'anh khoa', 'anh dũng': 'anh dũng công an', 'khách': 'khách đi xe'}
# who: name shown, sex, age, part, character, voice to look for
WHO = {
 'bạn': ('Bạn (nhân vật chính, nam)', 'Nam', '27-30', 'Người chơi, cháu ông Năm, làm văn phòng ở Sài Gòn mới về quê', 'Hiền, lễ phép, hay nói đùa tỉnh bơ; sau này day dứt vì từng ký giấy mà không đọc', 'Nam trẻ, giọng miền Tây nhẹ, sáng, gần gũi'),
 'bạn nữ': ('Bạn (nhân vật chính, nữ)', 'Nữ', '25-28', 'Như trên, dùng khi người chơi chọn nhân vật nữ', 'Như trên', 'Nữ trẻ, giọng miền Tây nhẹ, sáng, gần gũi'),
 'người dẫn chuyện': ('Người dẫn chuyện', 'Tuỳ bạn', '40-55', 'Giọng kể mở đầu, thẻ chương, giấy tờ và các đoạn kết', 'Điềm đạm, thương người, không phán xét', 'Trầm ấm, chậm, rõ chữ, miền Tây nhẹ; nam hay nữ đều được'),
 'ông nội': ('Ông nội', 'Nam', '75-80', 'Ông Năm, đã mất; chỉ nghe qua sổ gạo và lá thư', 'Hiền, rộng lượng, hài nhẹ', 'Ông cụ miền Tây, chậm, ấm, đừng giống Ông Sáu'),
 'ông tư canh đèn': ('Ông Tư Canh Đèn', 'Nam', '75-80', 'Ông già giữ cây đèn dầu ở bến đò (chuyện ma)', 'Hiền, buồn, như từ đâu xa vọng lại', 'Ông cụ miền Tây, khàn, chậm, hơi thều thào'),
 'cô áo trắng': ('Cô áo trắng (cô Lụa)', 'Nữ', '40-45, giọng nghe trẻ', 'Người kêu đò lúc nửa đêm (chuyện ma)', 'Đầu truyện lạnh, đều đều, rợn; cuối truyện là người thường, xúc động', 'Nữ, nhỏ, trong, kéo dài được chữ'),
 'con vịt': ('Con vịt Xếp', 'Vịt', '', 'Vịt của chú Bảy Đò', 'Oai', 'Tiếng vịt kêu'),
 'dì út sen': ('Dì Út Sen', 'Nữ', '50-55', 'Dì ruột, chủ Nhà Vườn Văn Nhân, nuôi bé Na', 'Thương người, hay hỏi dồn, hay đếm xoài; giấu một bí mật lớn', 'Nữ trung niên, ấm, đặc miền Tây, lúc vui lúc nghẹn đều được'),
 'bé na': ('Bé Na', 'Nữ', '8-9', 'Em nhỏ dì Út nuôi', 'Hồn nhiên, lém, nói câu nào thấm câu đó', 'Bé gái, trong, đừng quá điệu'),
 'ba thế': ('Ba Thế', 'Nam', '45-50', 'Trùm cho vay, người giành miếng ruộng', 'Ngoài dữ, hay ra oai rồi bị quê; trong lòng cô đơn, cuối truyện khóc', 'Nam trầm, khàn, có uy, diễn được cả hài lẫn khóc'),
 'anh khoa': ('Khoa', 'Nam', '27-30', 'Bạn thuở nhỏ, người báo tin cho Ba Thế', 'Lanh, hay giỡn, nói nhanh; giấu tội nên có lúc ấp úng', 'Nam trẻ, hơi mỏng, nhanh, lầy'),
 'chị diễm': ('Chị Diễm', 'Nữ', '32-36', 'Bán hàng ăn ở chợ An Phú', 'Xởi lởi, chọc ghẹo, mà tinh ý và nghĩa khí', 'Nữ trẻ trung niên, tươi, nhanh, giọng chợ'),
 'chú bảy đò': ('Chú Bảy Đò', 'Nam', '60-65', 'Lái đò, bạn già của ông nội, nuôi con vịt tên Xếp', 'Tếu táo, tỉnh bơ, kể chuyện xưa rất hay', 'Nam lớn tuổi, khàn nhẹ, cười khà'),
 'cô thu': ('Cô Thu', 'Nữ', '45-50', 'Hàng xóm miếng ruộng bên Vĩnh Lộc', 'Thật thà, lo cho người khác', 'Nữ trung niên, chân chất'),
 'tèo canh ruộng': ('Tèo canh ruộng', 'Nam', '22-25', 'Đàn em Ba Thế, mê chụp hình sống ảo', 'Nóng tính mà ngây ngô, điệu', 'Nam trẻ, cao, lanh lảnh, hài'),
 'đàn em ba thế': ('Đàn em Ba Thế', 'Nam', '25-30', 'Đám đi theo Ba Thế', 'Làm dữ mà nhát, vụng', 'Nam, hơi ngố'),
 'tài xế xe tải': ('Tài xế xe tải', 'Nam', '30-35', 'Chở đồ cho Ba Thế', 'Tự tin quá mức', 'Nam, thản nhiên'),
 'anh dũng công an': ('Anh Dũng công an', 'Nam', '35-40', 'Công an xã, giúp bạn làm rõ cuốn sổ', 'Nghiêm mà thân, thẳng thắn', 'Nam, rõ, chắc, miền Tây nhẹ'),
 'bộ đàm công an': ('Bộ đàm công an', 'Nam', '35-45', 'Giọng qua bộ đàm lúc rượt ba gác', 'Càng nghiêm càng mắc cười', 'Nam, đọc như thông báo (mình tự thêm tiếng rè)'),
 'bác sĩ trực': ('Bác sĩ trực', 'Nữ', '35-40', 'Trung tâm Y tế An Phú', 'Gấp mà bình tĩnh', 'Nữ, rõ, dứt khoát'),
 'bà tám vé số': ('Bà Tám vé số', 'Nữ', '68-75', 'Bán vé số ở công viên', 'Nghèo mà nghĩa tình, tự trọng', 'Bà cụ miền Tây, run nhẹ'),
 'chú tư nuôi bệnh': ('Chú Tư nuôi bệnh', 'Nam', '55-60', 'Nuôi vợ ở Trung tâm Y tế', 'Mệt, sợ, mà cuối cùng dám nói', 'Nam lớn tuổi, nhỏ, mệt'),
 'chú chín máy gặt': ('Chú Chín Máy Gặt', 'Nam', '55-60', 'Chủ máy gặt, dạy bạn cắt lúa', 'Tếu, cộc, thương ruộng', 'Nam lớn tuổi, to, rổn rảng'),
 'anh tư lưới': ('Anh Tư Lưới', 'Nam', '38-43', 'Giăng lưới cá linh', 'Hiền, triết lý kiểu sông nước', 'Nam trung niên, trầm ấm'),
 'thầy tâm': ('Thầy Tâm', 'Nam', '40-45', 'Thầy giáo đưa học trò qua sông', 'Nhẹ nhàng, có duyên', 'Nam, ấm, rõ chữ'),
 'bé tí': ('Bé Tí', 'Nữ', '11-12', 'Học trò qua đò, sắp phải nghỉ học', 'Lanh, giỏi toán, biết nghĩ', 'Bé gái lớn hơn bé Na một chút'),
 'bé ngân': ('Bé Ngân', 'Nữ', '9-10', 'Học trò qua đò', 'Hay lo', 'Bé gái'),
 'cu bi': ('Cu Bi', 'Nam', '8-9', 'Học trò hay viện cớ; lần khác lấy bánh mì cho bà ngoại', 'Lém lỉnh; cảnh ở chợ thì sợ và thương bà', 'Bé trai'),
 'anh năm ba gác': ('Anh Năm Ba Gác', 'Nam', '40-45', 'Chạy ba gác, con nằm viện', 'Vui miệng, khổ mà không than', 'Nam, khàn nhẹ, bình dân'),
 'người gởi hàng': ('Người gởi hàng', 'Nam', '35-45', 'Thuê chở hàng lậu', 'Lạnh, gấp', 'Nam, trầm, lạ mặt'),
 'chú hai xe ôm': ('Chú Hai Xe Ôm', 'Nam', '55-60', 'Chạy xe ôm ở trạm xe', 'Từng trải, thích nghe chuyện', 'Nam lớn tuổi, thân'),
 'khách đi xe': ('Khách đi xe', 'Nữ', '40-45', 'Khách xe ôm mới làm tóc', 'Nhiều chuyện, điệu', 'Nữ, cao, hài'),
 'chị lành': ('Chị Lành', 'Nữ', '26-30', 'Bà bầu sắp sinh trên xe ôm', 'Đau mà vẫn cãi được', 'Nữ trẻ, diễn được thở dốc'),
 'ông sáu': ('Ông Sáu', 'Nam', '70-75', 'Vợ mới mất', 'Lặng, nhớ vợ, hài nhẹ', 'Ông cụ, chậm, run nhẹ'),
 'chị hường xoài': ('Chị Hường Xoài', 'Nữ', '35-40', 'Sạp trái cây ở chợ', 'Nóng, thẳng, tốt bụng', 'Nữ, lớn tiếng, giọng chợ'),
 'người trên ghe lạ': ('Người trên ghe lạ', 'Nam', '30-40', 'Đi kích điện, rủ bạn hùn', 'Gian, dụ dỗ', 'Nam, nhỏ giọng, trơn'),
 'chị công nhân': ('Chị công nhân', 'Nữ', '25-30', 'Khách ở sạp', 'Vội', 'Nữ trẻ'), 'chị nội trợ': ('Chị nội trợ', 'Nữ', '35-40', 'Khách ở sạp', 'Vui', 'Nữ'),
 'dì bảy đi chợ': ('Dì Bảy đi chợ', 'Nữ', '50-55', 'Khách ở sạp', 'Nói một lèo', 'Nữ trung niên'), 'bà hai khó tánh': ('Bà Hai khó tánh', 'Nữ', '60-65', 'Khách ở sạp', 'Kỹ, khó', 'Bà lớn tuổi, chua'), 'anh nấu quán': ('Anh nấu quán', 'Nam', '35-40', 'Khách ở sạp', 'Nhanh, vui', 'Nam'),
}
M = [('Về An Phú', 'Sáng, sân Nhà Vườn Văn Nhân; sau đó chạy Dream đỏ chở xoài ra chợ An Phú'), ('Ba mối giao sáng', 'Buổi sáng, chạy giao đồ ăn: chợ, công viên, Trung tâm Y tế, bến đò An Phú'), ('Qua đò', 'Trên bến và trên đò qua Vĩnh Lộc'), ('Tấm hình ngoài đồng', 'Miếng ruộng của ông nội bị đổ đất; Tèo bắt gặp rồi rượt'),
     ('Lời mời của Ba Thế', 'Đình Giao Khẩu, Ba Thế và đàn em chờ sẵn; sau đó bị rượt'), ('Đua vỏ lãi', 'Đua trên sông Hậu, tiếng máy lớn'), ('Bám đuôi', 'Theo xe tải trắng từ cầu Vĩnh Trường, nói qua điện thoại'), ('Sổ nợ bên Vĩnh Trường', 'Qua đò lấy cuốn sổ trong chòi rồi bỏ chạy'),
     ('Chiếc ba gác', 'Giành lại ba gác, công an rượt vì hiểu lầm'), ('Kẻ mách nước', 'Tối, đi bộ theo người đội nón lá; phát hiện là Khoa'), ('Đêm mưa', 'Đêm mưa lớn, chở bé Na sốt cao đi cấp cứu; trong bệnh viện'), ('Bốn chữ ký', 'Đi xin bà con ký làm chứng, rồi tới trụ sở công an'), ('Trắng nợ', 'Rượt Ba Thế, sự thật lộ ra; về nhà vườn, bữa cơm cuối truyện')]
T = {'harvest': ('Nghề: máy gặt', 'Ngoài đồng Vĩnh Lộc'), 'nets': ('Nghề: giăng lưới', 'Trên sông Hậu'), 'pupils': ('Nghề: đưa học trò', 'Trên vỏ lãi qua sông'), 'cargo': ('Nghề: ba gác', 'Trước Trung tâm thương mại và trên đường'), 'rider': ('Nghề: xe ôm', 'Trạm xe Hùng Cường và trên xe máy'), 'stall': ('Nghề: bán hàng', 'Sạp ở chợ An Phú')}
BY = {'chú chín máy gặt': 'harvest', 'anh tư lưới': 'nets', 'thầy tâm': 'pupils', 'anh năm ba gác': 'cargo', 'chú hai xe ôm': 'rider', 'chị hường xoài': 'stall', 'người trên ghe lạ': 'nets'}

def slug(s): return re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFD', s.lower().replace('đ', 'd')).encode('ascii', 'ignore').decode()).strip('-')

def rows():
    src = {n: (v.ROOT / 'js' / n).read_text() for n in ('story.js', 'trades.js')}; g0 = src['story.js'].count('\n', 0, src['story.js'].index('const G = [')) + 2
    notes = (HERE / 'voice_notes.txt').read_text().splitlines(); L = v.lines(False); assert len(L) == len(notes), 'voice_notes.txt must have one note for each line'
    out = []
    for (n, t, _), note in zip(L, notes):
        if not v.spoken(t): continue
        k = t.replace(' Em thối nhiêu?', '').replace("'", "\\'")
        for f, s in src.items():
            i = s.find("'" + k)
            if i >= 0: break
        else: sys.exit('not found: ' + t)
        ans = re.match(r"'(?:\\.|[^'\\])*', '((?:\\.|[^'\\])*)'", s[i:]); ans = ans[1] if ans and '[' + s[i:i + 3] == s[i - 1:i + 3] else ''
        if f == 'story.js': m = s.count('\n', 0, i) + 1 - g0; name, sc = M[m]; name = f'Nhiệm vụ {m + 1}: {name}'; o = (m, i)
        else: w = re.findall(r'function\* (\w+)\(', s[:i]); h = BY.get(n) if i > s.index('const RUN = {') else w[-1]; name, sc = T[h]; o = (20 + list(T).index(h), i)
        out.append((o, n, t, name, sc, note, ans if n not in ('bạn',) else ''))
    out.sort(key=lambda r: r[0]); return out + [(r[0], 'bạn nữ', *r[2:]) for r in out if r[1] == 'bạn'] + added({(r[1], r[2]) for r in out}, out)

GHOST = ['Ngạc nhiên, run, như lâu lắm mới có người trả lời', 'Kể chậm, thì thầm', 'Rùng rợn, hạ giọng', 'Van xin nhẹ, buồn', 'Ấm, dặn dò', 'Kể chậm, lạnh, ma mị', 'Qua điện thoại, giỡn mà hơi lo', 'Tự tin, chưa sợ', 'Qua điện thoại, ngập ngừng rồi giỡn', 'Kêu xa, kéo dài, rợn người', 'Sợ, lắp bắp', 'Kêu gần hơn, kéo dài, buồn', 'Hoảng', 'Tiếng vịt', 'Thở phào, bực mà mắc cười', 'Nhỏ, lạnh, đều đều', 'Nhỏ, nhớ nhà', 'Đều đều, mệt', 'Đếm chậm, thì thầm, rợn', 'Run, dè chừng', 'Nhớ lại, xa xăm', 'Dè chừng', 'Bình thản', 'Tính nhẩm rồi khựng lại', 'Bình thản tới lạnh người', 'Hoảng, la lên', 'Thì thầm, gấp', 'Lo, gọi nhỏ', 'Khẽ, gấp', 'Giật mình, la', 'Khó hiểu', 'Nghiêm, hạ giọng', 'Kể chậm, buồn', 'Từ khó hiểu tới sững sờ, nghẹn, mừng muốn khóc', 'Kể lại, giọng người thường, hết lạnh', 'Kể, dần xúc động', 'Chắc chắn, nhỏ', 'Ngập ngừng, sợ nghe câu trả lời', 'Cười trong nước mắt', 'Buồn, chưa tin', 'Ấm, xúc động', 'Chậm, ấm', 'Rất chậm, để lắng, câu chốt', 'Chậm, buồn', 'Buồn, nhẹ', 'Ấm, hiếu khách']
def added(have, old):  # what came after the first script: narrator, ghost story, answers of the player, lines that change for a woman
    H = v.her(); A = [((99, 0), n, t, 'Dẫn chuyện: ' + w.split(':')[0], w, how, '') for n, t, w, how in v.narr()]
    g = list(dict.fromkeys((n, t) for n, t, _ in v.ghost())); assert len(g) == len(GHOST); A += [((99, 1), n, t, 'Chuyện ma: Chuyến đò không khách', 'Nửa đêm, bến đò An Phú và trên vỏ lãi giữa sông Hậu, sương dày', how, '') for (n, t), how in zip(g, GHOST)]
    R = [((99, 2), 'bạn', t, 'Câu trả lời của nhân vật bạn', 'Đáp lại câu: ' + q if q else {'Để em nói lại': 'Lỡ lời, xin nói lại'}.get(t, 'Tính nhầm tiền ở sạp, xin tính lại'), v.how(t), '') for t, q in v.replies()]; A += R
    L = [r for r in A if v.spoken(r[2]) and not ((r[1], r[2]) in have or have.add((r[1], r[2])))]
    W = [((99, 3), 'bạn nữ', H.get(r[2], r[2]), *r[3:]) for r in L if r[1] == 'bạn'] + [((99, 4), 'bạn nữ' if r[1] == 'bạn' else r[1], H[r[2]], r[3], r[4] + ' (khi người chơi là nữ)', r[5], '') for r in old if r[2] in H and r[1] != 'bạn nữ']
    return L + W

def main():
    new = '--new' in sys.argv; mine = set(json.loads((HERE / 'voice_mine.json').read_text())) if new else set(); R = rows(); p = HERE / 'voice_ids.json'; ids = json.loads(p.read_text()) if p.exists() else {}; back = {k: i for i, k in ids.items()}; nx = max(map(int, ids), default=0) + 1
    wb = Workbook(); F = 'Arial'; head = PatternFill('solid', fgColor='0F3A30'); yel = PatternFill('solid', fgColor='FFF6D6'); thin = Border(bottom=Side(style='thin', color='D9D9D9')); wrap = Alignment(wrap_text=True, vertical='top')
    def table(ws, H, W, data, r0=1):
        for j, (h, w) in enumerate(zip(H, W)): c = ws.cell(r0, j + 1, h); c.font = Font(name=F, bold=True, color='FFFFFF'); c.fill = head; c.alignment = Alignment(vertical='center', wrap_text=True); ws.column_dimensions[c.column_letter].width = w
        ws.row_dimensions[r0].height = 30
        for i, d in enumerate(data):
            for j, x in enumerate(d): c = ws.cell(r0 + 1 + i, j + 1, x); c.font = Font(name=F, size=11); c.alignment = wrap; c.border = thin
        ws.freeze_panes = ws.cell(r0 + 1, 1); ws.auto_filter.ref = f'A{r0}:{ws.cell(r0, len(H)).column_letter}{r0 + len(data)}'
    data, count = [], {}
    for _, n, t, name, sc, note, ans in R:
        k = n + '|' + t; i = back.get(v.fnv(k)) or f'{nx:03d}'
        if v.fnv(k) not in back: back[v.fnv(k)] = i; ids[i] = v.fnv(k); nx += 1
        if new and v.fnv(k) in mine: continue
        w = SAME.get(n, n); count[w] = count.get(w, 0) + 1; data.append((f'{i}-{slug(w)}.mp3', WHO[w][0], re.sub(r'\([^)]*\)', '', t).strip(' '), note, name, sc, ans, ''))
    ws = wb.active; ws.title = 'Hướng dẫn'; ws.column_dimensions['A'].width = 110
    for i, x in enumerate(['Lời thoại game Thế giới An Phú', 'Cách làm',
      '1. Mở trang "Nhân vật", chọn cho mỗi người một giọng. Ghi tên giọng vào cột màu vàng để cả vai dùng đúng một giọng.', '2. Mở trang "Lời thoại", lọc theo cột Nhân vật, thu từng câu ở cột "Câu cần thu". Cột "Cách nói" là cảm xúc của câu đó.', '3. Lưu mỗi câu thành một file, đặt đúng tên ở cột "Tên file". Ví dụ câu đầu tiên lưu thành ' + data[0][0] + '.', '4. Đánh dấu x vào cột "Đã thu" để khỏi sót. Trang "Nhân vật" tự đếm còn thiếu bao nhiêu câu.', '5. Nén các file thành một file zip rồi gửi vào cuộc trò chuyện. Gửi từng phần cũng được, câu nào chưa có thì game tạm dùng giọng máy.',
      'Lưu ý', 'Chỉ cần đúng 3 số đầu của tên file (' + data[0][0][:3] + '...) là game nhận ra; phần chữ phía sau để bạn dễ nhìn.', 'Dạng mp3, wav hay m4a đều được. Không chèn nhạc nền. Khoảng lặng đầu cuối và độ to nhỏ sẽ được chỉnh tự động.', 'Không cần đọc tên nhân vật. Cột "Người chơi trả lời" chỉ để hiểu ngữ cảnh, không cần thu.', 'Hai vai "Bạn" nam và nữ nói cùng nội dung; game chọn theo nhân vật người chơi đang dùng.', 'Tuổi, tính cách và cách nói là gợi ý, bạn đổi theo ý mình được.', *(['Muốn thu trước phần quan trọng: Người dẫn chuyện, Ông nội, Ông Tư Canh Đèn, Cô áo trắng, Chú Bảy Đò, Khoa, rồi vai Bạn mà bạn hay chơi (nam hoặc nữ).', 'Mấy vai đã thu lần trước (Bé Na, Bé Tí, Chú Bảy Đò...) nên dùng lại đúng giọng cũ.'] if new else []), 'Chưa có trong bảng: mấy câu chào ngẫu nhiên của người đi đường và tin nhắn trên điện thoại trong game.'])\
      : c = ws.cell(i + 1, 1, x); c.font = Font(name=F, size=16 if not i else 12, bold=i in (0, 1, 7)); c.alignment = wrap
    n = len(data) + 1; W2 = wb.create_sheet('Nhân vật'); order = [w for w in WHO if w in count]
    table(W2, ['Nhân vật', 'Giới tính', 'Tuổi', 'Là ai', 'Tính cách', 'Nên tìm giọng', 'Số câu', 'Đã thu', 'Còn thiếu', 'Giọng bạn chọn'], [30, 10, 9, 40, 46, 40, 9, 9, 10, 26], [(*WHO[w], f"=COUNTIF('Lời thoại'!$B$2:$B${n},A{i + 2})", f"=COUNTIFS('Lời thoại'!$B$2:$B${n},A{i + 2},'Lời thoại'!$H$2:$H${n},\"x\")", f'=G{i + 2}-H{i + 2}', '') for i, w in enumerate(order)])
    for i in range(len(order)): W2.cell(i + 2, 10).fill = yel
    e = len(order) + 2; W2.cell(e, 1, 'Tổng')
    for j in (7, 8, 9): L = W2.cell(1, j).column_letter; W2.cell(e, j, f'=SUM({L}2:{L}{e - 1})')
    for j in range(1, 11): W2.cell(e, j).font = Font(name=F, bold=True)
    ws = wb.create_sheet('Lời thoại'); table(ws, ['Tên file', 'Nhân vật', 'Câu cần thu', 'Cách nói', 'Cảnh', 'Bối cảnh', 'Người chơi trả lời', 'Đã thu'], [30, 30, 66, 32, 32, 60 if new else 42, 36, 9], data)
    dv = DataValidation(type='list', formula1='"x"', allow_blank=True); ws.add_data_validation(dv); dv.add(f'H2:H{n}')
    for i in range(2, n + 1): ws.cell(i, 8).fill = yel; ws.cell(i, 8).alignment = Alignment(horizontal='center', vertical='top'); ws.cell(i, 3).font = Font(name=F, size=12)
    for q, land in ((W2, 1), (ws, 1)): q.page_setup.orientation = 'landscape'; q.page_setup.fitToWidth = 1; q.page_setup.fitToHeight = 0; q.sheet_properties.pageSetUpPr.fitToPage = True; q.print_title_rows = '1:1'
    wb.save(sys.argv[1]); p.write_text(json.dumps(ids, indent=0)); print(len(data), 'lines', len(order), 'characters')

if __name__ == '__main__': main()
