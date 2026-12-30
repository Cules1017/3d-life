// What people say. Facts about real places come from maps, photos and press articles; small talk is invented.
import { STREET } from './jokes.js';
export const NAMES = { m: ['anh Tư', 'chú Bảy', 'anh Út', 'chú Năm', 'anh Hai', 'chú Sáu', 'anh Lâm', 'anh Phước', 'chú Chín', 'anh Đực'], f: ['chị Ba', 'dì Tám', 'chị Diễm', 'cô Sáu', 'chị Hường', 'dì Út', 'chị Mai', 'cô Tư', 'chị Lành'], k: ['bé Na', 'bé Tí', 'cu Bi', 'bé Ngân', 'cu Tèo'] };
export const FACTS = {
  'Trung tâm thương mại An Phú': 'Chợ cũ cháy năm 2006, sau đó mới dời vô trung tâm thương mại này. Sáng sớm là đông nhất đó.',
  'Chợ An Phú': 'Chợ cũ hồi xưa ở ngay bờ sông, cháy năm 2006 rồi, giờ chỗ đó thành công viên.',
  'Công viên An Phú': 'Chiều mát bà con ra công viên đi bộ, tối thì lên đèn trái tim với bông mai đẹp lắm.',
  'Thánh thất An Phú': 'Thánh thất này xây từ năm 2012, khánh thành năm 2018. Hai cái tháp cao đứng ngoài đường là thấy.',
  'Chùa Hưng Sơn': 'Chùa có tượng Phật màu xanh ngọc, nghe nói nặng 15 tấn lận.',
  'Cầu An Phú': 'Qua cầu là tới bên kia nhánh sông, xe tải chạy nhiều, bạn chạy sát lề nghen.',
  'Nhà Vườn Văn Nhân': 'Nhà vườn có mấy cây xoài với hàng chậu kiểng dọc hàng rào lưới, con chó giữ nhà hiền khô à.',
  'Bến đò An Phú': 'Đò gỗ sơn xanh chạy qua lại miết, xe máy cứ chạy thẳng xuống sàn ván.',
};
const pick = a => a[Math.random() * a.length | 0];
export const HELLO = {
  local: h => pick([h < 10 ? 'Chào buổi sáng! Đi đâu sớm vậy?' : h < 15 ? 'Trưa nắng dữ thần, vô mát ngồi chút hông?' : h < 19 ? 'Chiều rồi, đi hóng gió hả?' : 'Tối rồi còn đi đâu đó?', 'Ủa, nhìn lạ quá, bạn mới tới An Phú hả?', 'Có gì hông bạn ơi?']),
  vendor: () => pick(['Mua gì hông bạn ơi? Đồ mới dọn ra đó!', 'Ghé vô ủng hộ nha, bán rẻ cho!', 'Ăn gì, uống gì nói nghen!']),
  guard: () => 'Chào bạn. Công viên mở cả ngày, xe nhớ để đúng chỗ nha.', monk: () => 'Chào thí chủ. Mời vô trong nghỉ chân, uống miếng nước.', police: s => s ? 'Đứng lại! Bạn vừa gây chuyện ngoài đường phải không?' : 'Chào bạn. Chạy xe nhớ đội nón bảo hiểm nghen.',
  host: () => 'Chào mừng tới Nhà Vườn Văn Nhân! Cứ tự nhiên dạo một vòng, coi chừng gạch trơn nha.', cook: () => 'Đang nướng mẻ thịt nè, thơm hông? Ăn thử một xiên nghen!', ferry: () => 'Lên đò hông? Cứ chạy xe thẳng xuống sàn, chút xíu là qua tới bờ bên kia.', xeom: () => 'Xe ôm đây! Muốn đi đâu nói, chở cái vèo là tới.', kid: () => pick(['Dạ con chào ạ!', 'Chú ơi, chạy xe cho con đi ké với!', 'Tan học rồi, con đi chơi nè!']),
};
export const CHAT = {
  local: ['Mùa này sen với bông điên điển đang rộ, nấu canh chua cá linh là hết sảy.', 'Mấy bữa nay lúa vàng rực ngoài đồng Vĩnh Lộc, chiều ra đó coi mặt trời lặn đẹp lắm.', 'Nước lên thì chèo xuồng, nước rút thì làm ruộng, dân ở đây quen rồi.', 'Đường Thoại Ngọc Hầu là đường lớn nhất trong thị trấn, muốn mua gì cứ ra đó.', 'Qua mùa nước nổi, đồng ngập trắng xoá, vỏ lãi chạy tắt ngang ruộng luôn.', 'Qua Vĩnh Trường, Đa Phước là có xóm bà con người Chăm, thổ cẩm dệt tay đẹp lắm.'],
  vendor: ['Bán từ bốn giờ sáng tới giờ đó, đông khách thì vui.', 'Hôm nay xoài ngon, ngọt lịm hà.', 'Trời nắng vầy bán nước là chạy nhất.'], kid: ['Con học trường gần đây nè.', 'Ba con chạy vỏ lãi nhanh lắm!'], police: ['Đường đông xe tải, chạy chậm thôi.', 'Tối nay có tuần tra, đừng chạy ẩu nha.'], guard: ['Khoảng sáu giờ rưỡi tối là đèn trang trí lên hết.', 'Cuối tuần sân gạch đỏ hay có văn nghệ.'], monk: ['Tâm an thì đi đâu cũng thấy đường.', 'Ngày rằm bà con về lễ đông lắm.'], host: ['Mấy cây xoài này trồng lâu rồi, trái mùa thì khỏi nói.', 'Sau nhà có sàn ván để phơi đồ với dựng xe đạp cũ.'], cook: ['Nướng than mới thơm, nướng điện hông ra mùi.'], ferry: ['Đò chở học trò với xe máy là chính. Coi chừng khe ván nghen.'], xeom: ['Chạy xe ở đây hai chục năm, hẻm nào cũng biết.'],
};
export const FOOD = [['Bún cá An Giang', 25000, 60], ['Nước mía', 8000, 20], ['Bánh mì thịt', 15000, 40], ['Xoài cắt', 10000, 25], ['Nước sâm lạnh', 8000, 20], ['Bánh bò thốt nốt', 10000, 30]];
export const OUCH = ['Trời ơi, chạy kiểu gì vậy!', 'Úi da! Coi chừng chớ!', 'Đau quá, bắt đền đó nghen!', 'Tui đang trong phim hành động hả trời?', 'Xu cà na dữ vậy nè!'], DODGE = ['Ê ê, coi chừng!', 'Chạy chậm lại coi!', 'Hết hồn hà!'], HONK = ['Tránh đường chút coi!', 'Đứng giữa đường chi vậy?', 'Cho qua cái bạn ơi!', 'Bấm còi như bán cà rem vậy cha!', 'Đường này của ông nội tui hả? Cho đi ké chút!'], STOLEN = ['Ê! Trả xe đây!', 'Ăn cướp! Bớ người ta!', 'Xe tui mà, đứng lại!'], SCARED = ['Chạy lẹ đi!', 'Trời đất ơi!', 'Gọi công an đi!'], HI = ['Chào nghen!', 'Đi đâu đó?', 'Khoẻ hông?', 'Trời nóng ghê ha!', ...STREET];
