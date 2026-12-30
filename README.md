# Thế giới An Phú

Game thế giới mở 3D chạy trên trình duyệt, dựng từ bản đồ thật trong bán kính 5 km quanh Nhà Vườn Văn Nhân (10.803557, 105.093603), An Phú, An Giang.

## Chạy thử

```bash
python3 -m http.server 8080 -d web
```

Mở <http://localhost:8080>. Không cần cài đặt hay build. Mở thẳng file `index.html` sẽ không chạy vì trình duyệt chặn đọc dữ liệu.

## Có gì trong game

- **Hai chế độ.** "Chơi cốt truyện": đi theo nhiệm vụ, tự tìm xe tìm ghe, không có flycam. "Khám phá": tự do đổi cách đi, bay, đổi giờ, đổi mùa, nhảy tới nơi muốn xem. Đổi qua lại trong điện thoại, tiến độ được giữ
- **Cốt truyện 13 nhiệm vụ, 3 chương**, "Sổ nợ mùa nước nổi": gia đình, hàng xóm, đua vỏ lãi, bám đuôi, đêm mưa, bốn chữ ký. Có điểm dừng giữa nhiệm vụ, huy chương Vàng, Bạc, Đồng, và nhiều đoạn chọc cười. Nhân vật và sự việc đều hư cấu
- **6 nghề miền Tây, mỗi nghề 3 ca**: lái máy gặt lúa, giăng lưới cá linh, đưa học trò qua sông, chạy ba gác, xe ôm, bán chợ. Ca đầu học việc, ca hai gặp khó, ca ba có một lựa chọn mà truyện sẽ nhớ. Giữa các chương phải tự kiếm sống mới đi tiếp, chọn nghề nào cũng được
- **5 cái kết** tuỳ việc đã làm và người đã giúp
- Góc nhìn thứ ba. F lên bất cứ xe hay ghe nào, E nói chuyện hoặc check-in, P mở điện thoại, M bản đồ lớn, K chọn nhân vật (có hình, chọn được từ màn hình đầu), X đánh, L gọi xe, Q đổi đài, Y làm lại nhiệm vụ, H xem đủ các phím. Chơi được trên điện thoại
- Gọi xe ôm hoặc taxi tới đón: chọn nơi đến, ngồi xem đường hoặc bỏ qua. Bản đồ chỉ đường theo đường thật, tự tính cả chuyến đò
- Đánh tay không: người ta né, đỡ, bỏ chạy hoặc đánh lại, có người gọi công an. Không đánh được trẻ em
- Rớt xuống sông thì bơi được vào bờ. Có nút chơi lại từ đầu ở màn hình đầu và trong điện thoại
- 76 địa điểm có tên thật, mỗi trường, chùa, chợ, tiệm một kiểu riêng, bảng chỉ đường cho nơi nằm khuất
- 18 loại xe hay gặp ở Việt Nam (có VinFast VF 3, VF 5, MPV 7, xe khách Hùng Cường, Huệ Nghĩa, Phương Trang, xe đầu kéo công-ten-nơ), máy gặt đập liên hợp và 3 loại ghe. Chín tuyến đò và phà qua sông, hai đầu đều có lối đổ bê tông ra đường. Phà sắt có cầu dẫn, nhà khách và buồng lái, chở được người và xe
- Đèn giao thông xanh, vàng, đỏ có đếm giây, vạch dừng, vạch qua đường, biển báo. Xe trên đường dừng đèn đỏ
- Hai lực lượng: CSGT (áo vàng, mũ vàng, xe trắng có thùng, đèn ưu tiên) lo lỗi giao thông; công an xã (áo xanh rêu, xe số trắng, bán tải trắng sọc xanh) lo vụ giật xe. Từ ba sao thì cả hai cùng ra. G để đầu hàng
- Vượt đèn đỏ, chạy quá tốc độ hay đi ngược chiều trước mặt CSGT thì bị thổi còi: dừng lại thì đóng phạt, chạy thì bị đuổi. Có 6 chốt trên đường lớn, số km/h hiện đỏ khi quá mức
- Lấy trộm xe đang đậu hay cướp xe đang chạy đều bị báo công an, xe tải chở hàng bị hai sao. CSGT nhận ra xe đã báo mất
- Truyện ma "Chuyến đò không khách": nửa đêm ở bến đò An Phú, sương dày, một cú lật ở cuối và một lựa chọn
- Nhân vật chính nói thành tiếng, giọng nam hoặc nữ theo nhân vật đang chọn. Người dẫn chuyện đọc phần mở đầu, thẻ chương, giấy tờ và các đoạn kết. Space để bỏ qua câu đang nói
- Tiếng máy từng loại xe, còi, chợ, sông, ếch nhái, mưa, nhạc và đài tự tổng hợp bằng code. 807 câu thoại, 41 vai, đều có giọng riêng (giọng AI SaydiVoice, chủ dự án thu)
- Phụ nữ Chăm đội khăn chỉ gặp ở Vĩnh Trường, Hà Bao (Đa Phước) và Châu Phong; ranh giới từng xóm là ước chừng
- Mua đồ ăn, hỏi đường, đi xe ôm, chở hàng, ngày đêm, mưa, mùa lúa và mùa nước nổi

## Thật và phỏng dựng

| Nguồn | Phần trong game |
|---|---|
| Ảnh thật | Nhà Vườn Văn Nhân, Trung tâm thương mại An Phú, công viên huyện, Thánh thất An Phú, Trường THPT An Phú (vị trí do người chơi chỉ trên bản đồ), đò AG-12172, phà sắt (không chép tên chủ và số hiệu trong ảnh), máy gặt đập liên hợp (hai ảnh Báo An Giang, bỏ tên hãng), trụ sở màu vàng, Hồng trà Ngô Gia, cầu gỗ bè nổi, đường đồng Vĩnh Lộc và Thoại Ngọc Hầu, quân phục và xe của CSGT, công an xã (ảnh báo chụp ở An Giang) |
| Dữ liệu bản đồ | Sông, kinh, 147 km đường, 27 cầu, vị trí và kích thước hơn 21.000 căn nhà, chiều cao nhà ước tính từ vệ tinh, màu đồng hai mùa, tên và vị trí địa điểm |
| Phỏng dựng | Cổng các trường khác, mặt tiền tiệm và cơ quan, các chùa và đình khác, chợ An Phú, bến đò, bến bên kia sông không có trên bản đồ, việc gán trụ sở vàng cho Công an An Phú, cây cối, người, lời thoại |
| Người chơi chỉ trên ảnh vệ tinh | Sân, nhà, lò sấy lúa và kho của Nhà Vườn Văn Nhân. Vị trí và cỡ theo ảnh, đồ đạc trong lò và kho là đoán theo lò sấy vỉ ngang hay gặp ở miền Tây |
| Đoán, chưa có nguồn | Vị trí chính xác của vài bến đò (Cỏ Túc, Vĩnh Trường và bờ bên kia của Chợt 3, xã Vĩnh Lộc, Phú Hội), tên trường trên đường Thoại Ngọc Hầu, mọi vị trí đèn giao thông (đặt ở nơi các trục chính gặp nhau), biển số xe, số đo máy gặt (theo cỡ máy 70 mã lực), loại xe hơi (mẫu 3D có sẵn, không đúng đời xe trong ảnh) |

## Tiêu chí và kết quả

Mục nào đo được thì ghi số đo. Mục "bằng mắt" là người làm tự so với ảnh, không phải phép đo.

| Tiêu chí | Cách chấm | Kết quả |
|---|---|---|
| Bảng hiệu đúng | Mọi tên trên bảng phải có trên bản đồ hoặc trong ảnh | Đạt: không còn tên tiệm tự đặt |
| Tìm được địa điểm | Chụp 71 nơi từ mặt đường (chưa chụp lại sau khi thêm nơi mới); tính đường từ nhà vườn tới cả 76 nơi | Khoảng 60 nơi thấy thẳng bảng tên, còn lại khuất sau nhà khác, có bảng chỉ đường. Cả 76 nơi đều có đường tới, 6 nơi phải đi bộ hơn 150 m từ mặt đường |
| Nơi có ảnh giống thật | So với ảnh, bằng mắt | Gần giống về hình khối, màu, bảng tên; chi tiết nhỏ còn đơn giản |
| Nơi không có ảnh | Không chấm | Chưa thể nói giống bao nhiêu |
| Công an | So 26 ảnh báo, bằng mắt | Đạt: đúng màu áo, mũ, dây đeo, mũ bảo hiểm, sọc xe, đèn. Chưa có cấp hiệu chi tiết, dùi cui |
| Giao thông | Mô phỏng 144 giây tại ngã ba chính | 50 lượt qua đúng đèn, 1 lượt vượt đỏ |
| Cốt truyện | Chạy tự động từ đầu tới cuối | 13/13 nhiệm vụ, 18/18 ca nghề (cả hai hướng chọn), 5/5 cái kết, truyện ma cả hai hướng chọn |
| Đò và phà | Đi bộ lên, qua sông, đi bộ xuống, cả hai chiều | 14/14 chuyến |
| Gọi xe | Gọi rồi ngồi tới nơi | Xe ôm 1,6 km và taxi 0,5 km tới đúng chỗ. Chuyến 6,8 km có qua đò chạy hơn 15 phút, nên có nút bỏ qua |
| Máy gặt | So với hai ảnh chụp ở An Giang, bằng mắt | Gần giống: guồng gạt, dao cắt, trục cuốn, bánh xích chạy, buồng lái lệch phải, két lúa đỏ, ống xả. Chưa có bùn đất bám, dây điện, tem nhỏ |
| Phà sắt | So với ảnh người chơi gửi, bằng mắt | Gần giống: cầu dẫn sọc đỏ trắng, hai trụ kéo cáp, bảng xanh, nhà khách lam gió, buồng lái mái xanh |
| Âm thanh | Đo mức tiếng ở 21 tình huống | 21/21 trong ngưỡng, không vỡ tiếng |
| Dung lượng | Đo file | Mẫu 3D 20,1 MB xuống 14,6 MB, hình không đổi khi nhìn gần |
| Công vẽ một hình | Đo bằng máy vẽ phần mềm, HD 1280 x 720, ở chợ và ở nhà vườn, đơn vị phần nghìn giây; chỉ để so trước với sau, không phải tốc độ trên máy thật | Đẹp: 1516 và 2244 xuống 795 và 1020. Vừa: 1595 và 1529 xuống 743 và 956. Nhẹ: 1412 và 1277 xuống 585 và 650. Siêu nhẹ (mức mới): 387 và 469 |
| Số hình phải vẽ | Như trên, triệu tam giác | Đẹp: 2,99 và 2,78 xuống 1,37 và 1,32. Vừa: 2,50 và 2,30 xuống 0,99 và 0,90. Nhẹ: 2,33 và 1,93 xuống 0,66 và 0,57. Siêu nhẹ: 0,47 và 0,38 |
| Bộ nhớ | Đo sau khi dọn, đứng ở thị trấn, mức Nhẹ | 452 MB xuống 205 MB |
| Thời gian tải | Mức Nhẹ, cùng một máy | 18,7 giây xuống khoảng 7 giây |
| Độ mượt và độ nóng | Cần máy thật có card đồ hoạ | Chưa đo. Mức hình tự hạ khi máy chậm |

### Tiêu chí cho lối chơi và cốt truyện

Lấy cách kể của các game thế giới mở lớn làm mốc, tự chấm. Đây không phải mức của GTA 6: đó là sản phẩm của hàng nghìn người, chạy trên máy chơi game, còn đây là một trang web.

| Tiêu chí | Điểm tự chấm | Vì sao |
|---|---|---|
| Mỗi nhiệm vụ có việc làm khác nhau | 9/10 | Lái, đua, bám đuôi, trốn, chụp hình, hỏi chuyện, chạy đua thời gian, sáu nghề có cách chơi riêng |
| Có mở đầu, cao trào, cú lật, kết | 9/10 | Mỗi chương có cú lật được gài manh mối từ trước, năm cái kết |
| Người chơi được chọn đường | 7/10 | Chọn nghề, thứ tự nghề, các lựa chọn ảnh hưởng đoạn kết. Trục chính vẫn đi theo một thứ tự |
| Hài, bắt trend, có tình cảm | 8/10 | Tự đánh giá, cần người chơi thật cho ý kiến |
| Làm lại nhanh khi thua | 9/10 | Điểm dừng giữa nhiệm vụ, kiểm tra tự động trên 8 nhiệm vụ |
| Diễn xuất nhân vật | 5/10 | Có góc máy thoại, giọng đọc máy và cử chỉ, chưa có cử động miệng và nét mặt |
| Va chạm, vật lý | 6/10 | Xe đụng, ngã, nghiêng, chìm nước; chưa có biến dạng xe |

## Đưa lên Vercel miễn phí

Gói Hobby đủ cho game này nếu dùng cá nhân, không kiếm tiền (kể cả quảng cáo hay nhận ủng hộ). Mỗi tháng có 100 GB truyền tải, một người chơi lần đầu tải tối đa khoảng 27 MB.

1. Đăng nhập [vercel.com](https://vercel.com), chọn Add New, Project, nối GitLab rồi chọn repo này
2. Giữ nguyên mọi mục. `vercel.json` đã khai báo thư mục `web` và không cần build
3. Bấm Deploy

Hoặc từ máy đã có Node, trong thư mục dự án:

```bash
npx vercel --prod
```

## Xe mới và giờ giấc giao thông

- VF 3, VF 5, MPV 7 dựng bằng code theo ảnh báo chụp từng góc (`tools/evs.py`). Đuôi VF 5 không có ảnh rõ nên dựng theo trí nhớ. Xe khách và công-ten-nơ ở `tools/coaches.py`, cả hai dùng chung thư viện `tools/loft.py`. Ảnh chỉ để so, không nằm trong game.
- Khuya (22 giờ tới gần 5 giờ) công-ten-nơ chạy nhiều, ban ngày hiếm. Xe khách thưa, đông hơn chút vào sáng sớm và tối. 6 giờ 20, 11 giờ và 17 giờ học sinh đông quanh trường. Khuya đường vắng còn chừng bốn phần mười. Số chuyến là ước lượng, chưa tìm được giờ xe chạy thật của An Phú.
- Xe điện chỉ sạc được ở một nơi: trạm trên đường Nguyễn Hữu Cảnh, theo vị trí trên Google Maps. Hình dáng trạm là phỏng dựng.
- 66 địa điểm thêm theo Google Maps (`tools/gmap.py`, chạy sau `bridges.py`): cây xăng, ngân hàng, nhà thuốc, nhà nghỉ, trường, chùa, bến đò. Mỗi nơi gắn vào căn nhà có thật gần điểm ghim nhất, mặt tiền là phỏng dựng.

## Xăng, điện thoại, lấy xe

- Mỗi xe máy và ô tô có bình riêng, hiện dưới đồng hồ tốc độ. Đầy bình chạy khoảng 12 tới 17 km (rút ngắn cho hợp với bản đồ, không phải số thật). Hết xăng thì xe đứng. Đổ ở các cây xăng có trên Google Maps, mua xăng chai ở tiệm tạp hoá và tiệm sửa xe, hoặc gọi anh Hậu đem tới. Ghe, máy gặt không tính xăng. Mã ở `js/fuel.js`.
- Có cuộc gọi thì điện thoại mở lên và reo, bấm Nghe (Enter) mới nghe nói. Từ chối hoặc không nghe thì người gọi nhắn tin lại, nên không mất nội dung. Lời gọi ở `js/calls.js`.
- Lấy xe máy khi quanh đó 34 m không có ai thì không bị báo công an. Có người thấy thì bị báo. Ô tô và xe chở hàng thì chủ vẫn báo mất sau một lúc.

## Đồ hoạ và máy yếu

Nút Đồ hoạ có bốn mức: Đẹp, Vừa, Nhẹ, Siêu nhẹ, và hai tốc độ hình: tối đa 60 hoặc 30 hình mỗi giây. Để tự động thì máy có card rời bắt đầu ở Đẹp, máy khác ở Vừa, máy rất yếu ở Siêu nhẹ; chạy không kịp thì tự hạ và nhớ mức đó cho lần sau.

- **Nhịp hình** (`pace` trong `game.js`): màn hình 120 hoặc 144 Hz không bị vẽ gấp đôi; mở bảng, hoặc chuyển sang cửa sổ khác thì còn 20 hình mỗi giây.
- **Đứng yên**: không ai chạm phím hay chuột 8 giây thì còn 30 hình mỗi giây. Bóng đổ vẽ lại mỗi hai hình.
- **Vết nứt trên nền**: tính sẵn một lần thành ảnh trên card đồ hoạ, thay vì tính lại từng điểm mỗi hình.
- **Nhà** (`world.js`): chia ô 250 m, chỉ dựng ô quanh người chơi, mỗi hình dựng vài căn, đi xa thì bỏ. Nhà ở xa chỉ vẽ tường và mái. Công trình lớn cắt thành ô 125 m (`Soup.chop`).
- **Bóng đổ**: chỉ nhà nào đổ bóng được vào khung hình mới vẽ vào bản đồ bóng.
- **Bớt lần gọi vẽ**: chữ trên bảng, cột điện, dây, mặt đất, đường ở quá xa thì ẩn. Trời vẽ sau cùng, chỉ phần không bị che.
- **Tô màu**: Nhẹ và Siêu nhẹ dùng nhiễu từ một ảnh nhỏ, bóng 4 mẫu, một bước hoàn thiện duy nhất. Siêu nhẹ dùng ánh sáng đơn giản, độ nét tối đa HD 1280 x 720, chỉ hạ thấp hơn khi máy vẫn không kịp.
- **Bộ nhớ**: dữ liệu đã đưa sang card đồ hoạ thì xoá bản trong RAM. Nếu trình duyệt lấy lại card đồ hoạ, trang tự tải lại; tiến trình đã lưu.
- **Lúc tải**: mạng đường tính theo ô, toàn bộ hiệu ứng được nạp trước khi vào chơi.

## Cấu trúc

- `web/`: game. `js/core.js` dữ liệu và va chạm, `js/world.js` dựng thế giới, `js/landmarks.js` các nơi dựng theo ảnh, `js/nav.js` chỉ đường, `js/hail.js` gọi xe, `js/city.js` người, giao thông, công an, đò, `js/talk.js` lời thoại, `js/actors.js` vẽ người, xe, cây, `js/materials.js` vật liệu, `js/houses.js` nhà dân, `js/places.js` trường, chợ, cơ quan, tiệm, `js/ferry.js` bến và đò, `js/bigferry.js` phà sắt, `js/harvester.js` máy gặt, `js/trades.js` sáu nghề, `js/endings.js` các cái kết, `js/jokes.js` câu chọc cười, `js/voice.js` phát giọng đọc, `js/plates.js` biển số, `js/lights.js` đèn giao thông và biển báo, `js/police.js` quân phục và xe công an, `js/map.js` bản đồ, `js/story.js` cốt truyện, `js/audio.js` âm thanh, `js/phone.js` điện thoại, `js/calls.js` lời gọi, `js/fuel.js` xăng, `js/bridges.js` cầu, `js/game.js` điều khiển
- `voices/`: từng câu thoại, `tools/voice.py` gom lại thành `web/a/vo.mp3`
- `web/a/`: mẫu người, xe, cây và vật liệu, gói trong `all.bin` bằng `tools/pack.py` và `tools/lod.mjs` (mẫu nhìn xa, nén), nguồn ở [CREDITS.md](CREDITS.md)
- `tools/`: tạo lại `web/data` từ dữ liệu mở

```bash
python3 -m venv .venv && .venv/bin/pip install -r tools/requirements.txt
.venv/bin/python tools/fetch_raw.py
sh tools/build_map.sh
```

`tools/voice.py` tạo giọng đọc bằng VieNeu-TTS ngay trên máy, không cần khoá. Có API key SaydiVoice (gói có quyền API) thì thêm `--saydi`. Khoá chỉ đọc từ biến môi trường, đừng ghi vào repo.

### Thay giọng máy bằng giọng thu

`loi-thoai-an-phu.xlsx` có đủ 807 câu thoại. Mỗi câu kèm tên file, cảnh và cách nói. Thu xong, để file vào một thư mục hoặc file zip rồi chạy (cần ffmpeg):

```bash
python3 tools/voice_import.py giong-thu.zip
```

File được nhận theo ba số đầu của tên. Câu nào chưa thu thì vẫn dùng giọng máy. Làm lại bảng còn thiếu: `tools/voice_sheet.py loi-thoai-an-phu-con-thieu.xlsx --new`. Sửa lời thoại cũ thì sửa luôn `tools/voice_notes.txt` (mỗi câu một dòng) rồi chạy `tools/voice_sheet.py` để làm lại bảng.

`tools/build_map.sh` chạy ba bước: `bake.py` (nền đất, đường, nhà từ dữ liệu mở), `align/merge.py` (giữ số thứ tự nhà, dời nhà theo đường mới, xếp khu Nhà Vườn Văn Nhân theo ảnh vệ tinh, thêm địa điểm), `bridges.py` (chiều dài, độ dốc và kiểu của từng cây cầu). Máy phải có sẵn các gói trong `tools/requirements.txt`.

Đường đã được nắn theo Google Maps ngày 29/12/2026: `align/fit.py` đo 14.600 điểm, lệch còn lại ở giữa là 0,2 m. `align/lanes.json` là các hẻm có trên Google Maps mà OpenStreetMap chưa có. Hai file `road_fix.json` và `lanes.json` là kết quả có sẵn, không cần chạy lại. Muốn thêm địa điểm thì sửa bảng `G` trong `align/merge.py`; `tools/places.py` là danh sách của bản đầu tiên.

### Các cây cầu

| Cầu | Nguồn |
|---|---|
| An Phú - Vĩnh Trường | 157,12 m, rộng 5,5 m, 8 tấn: [Báo An Giang](https://baoangiang.com.vn/khanh-thanh-cau-an-phu-vinh-truong-a386969.html) |
| Đa Phước - Vĩnh Trường | 158,22 m, rộng 7 m, 13 tấn: [Báo An Giang](https://baoangiang.com.vn/ubnd-huyen-an-phu-khanh-thanh-cau-da-phuoc-vinh-truong-a413729.html) |
| Tôn Đức Thắng | 42,71 m, rộng 4,5 m, 8 tấn, có cầu dây cũ kế bên: [Báo An Giang](https://baoangiang.com.vn/khanh-thanh-cau-ton-duc-thang-o-an-phu-a371859.html) |
| Cầu ĐT.957 và QL.91C qua Kênh Mới, cầu qua Phú Hội, các cầu nhỏ | Vị trí theo bản đồ, dáng cầu là đoán theo kiểu hay gặp, chưa có ảnh |

## Nguồn dữ liệu

© OpenStreetMap contributors (ODbL), Overture Maps Foundation, Microsoft Building Footprints (ODbL), Google Open Buildings và Open Buildings 2.5D Temporal (CC BY 4.0). Chứa dữ liệu Copernicus Sentinel đã chỉnh sửa, 2026. Three.js (MIT). Cách dựng cảnh 3D bằng code tham khảo từ [doorlessai/explainer-video](https://github.com/doorlessai/explainer-video) (MIT).
