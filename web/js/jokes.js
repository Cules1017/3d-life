// Light relief: failed-mission quips, prank texts, silly posts and street talk. Everything is made up; no real person or shop is named.
export const LOSE = {
  time: ['Hết giờ. Trễ vậy là khách ăn sáng thành ăn khuya luôn.', 'Hết giờ. Đồng hồ nó hổng biết nể nang ai đâu.', 'Hết giờ. Rùa đi ngang còn bấm còi xin đường.'],
  busted: ['Bị bắt rồi. Đúng nhận, sai cãi, mà cãi là phạt thêm.', 'Về đồn uống trà rồi. Trà ngon, có điều hơi mắc.'],
  hurt: ['Xỉu ngang. Bác sĩ dặn bớt làm phim hành động lại.', 'Nằm luôn. Cơm nước gì chưa mà ra gió vậy?'],
  tail: ['Theo dõi kiểu này là gửi luôn lời mời kết bạn rồi.', 'Lộ rồi. Bám đuôi chứ đâu phải xin đi ké.'],
  lost: ['Mất dấu. Còn đúng cái nịt.', 'Người ta về tới nhà ăn cơm rồi, bạn còn đứng đây.'],
  any: ['Ét o ét! Làm lại nghen.', 'Thôi coi như diễn thử, giờ mới quay thiệt.', 'Mười điểm cho nỗ lực, còn kết quả thì để tính sau.'] };
export const quip = why => { const k = /Hết giờ/.test(why) ? 'time' : /bắt|còng/.test(why) ? 'busted' : /xỉu|kiệt|bệnh|thương/.test(why) ? 'hurt' : /phát hiện|quay lại thấy/.test(why) ? 'tail' : /Mất dấu|chạy thoát/.test(why) ? 'lost' : 'any'; return LOSE[k][Math.random() * LOSE[k].length | 0]; };
export const PRANK = [
  ['Út Lẹ', 'Bữa giờ anh sống chill quá, chủ nợ kiếm hổng ra luôn.'],
  ['Hội xe ôm An Phú', 'Hội mình có quy định mới: ai chạy xe một tay để tạo dáng thì phải bao nước mía cả hội.'],
  ['Tư Vỏ Lãi', 'Bán vỏ lãi còn mới 99%. 1% kia đang ở dưới đáy sông.'],
  ['Bé Mận', 'Anh ơi con vịt nhà em nó bỏ đi chữa lành rồi, thấy nó thì kêu nó về ăn cơm nha.'],
  ['Anh Hậu sửa xe', 'Xe em anh sửa xong rồi. Dư ra ba con ốc, chắc nhà sản xuất gắn dư.'],
  ['Năm Lúa', 'Tính nghỉ làm ruộng đi làm nhà sáng tạo nội dung. Quay con trâu ba tiếng, nó hổng thèm nhìn ống kính.'],
  ['Số lạ', 'Shop báo đơn hàng của bạn đã giao cho hàng xóm. Hàng xóm khen ngon.'],
  ['Chú Bảy Đò', 'Qua đò nhớ đem tiền lẻ. Hôm qua có người đưa tờ 500, chú thối lại nguyên con cá lóc.'] ];
export const POSTS = ['Ai lấy đôi dép tổ ong trước cửa nhà tui thì quay lại lấy luôn chiếc kia, để vầy hai đứa mình khổ.', 'Nhà có hai con gà mà nó lập nhóm chat nói xấu tui. Sáng nào cũng họp từ 4 giờ.', 'Tìm người yêu biết lội ruộng. Hổng biết lội thì biết nấu cơm. Hổng biết nấu thì thôi, biết ăn là được.', 'U là trời, hôm nay cá linh rẻ mà người ta mua như flex.', 'Con chó nhà ai đứng giữa đường ngó tui như ngó người yêu cũ vậy?', 'Sống ở An Phú chill lắm, chỉ có muỗi là làm việc quá chỉ tiêu.', 'Tui đi chợ mua một bó rau, về tới nhà có một bó rau với ba cái tin đồn.', 'Hỏi thiệt: ăn xoài chấm mắm đường xong ăn cơm nổi hông? Đúng nhận sai cãi.'];
export const STREET = ['Cơm nước gì chưa người đẹp?', 'Ủa alo? Đi bộ mà cũng vượt ẩu nữa hả?', 'Nhìn mặt là biết còn thiếu tiền trà đá rồi.', 'Đẹp trai mà đi lạc hả?', 'Đi đâu mà đẹp dữ thần vậy? Đỉnh nóc kịch trần luôn!', 'Tui đang giảm cân. Từ mai.', 'Bữa nay tui chill, ai chọc tui mai tui giận.', 'Nghe nói bên kia sông có bán người yêu. À lộn, bán bánh bò.', 'Đừng nhìn tui vậy, tui mắc cỡ á.', 'Nắng vầy mà hổng đội nón, chắc da chống nắng đời mới.'];
