# Kịch bản Chương 1, từ hết ngày 1 tới hết chương

Chép từ code và dữ liệu ngày 02/01/2027. Nguồn đúng là file JSON, quy ước như `CH1-DAY1.md`. Mọi lời ở đây là [NHÁP], trừ câu của ba bộ đồ bị khóa (K viết).

| Bước (`story_flow.gd`) | Ngày | Nội dung | Trạng thái |
|---|---|---|---|
| `flashback_1` | 1 | Nghe lén dưới bếp L05 | Đã dựng, lời [NHÁP] |
| `day2_morning` | 2 | Sáng ở L02 | [NHÁP] |
| `day2_work` | 2 | Chữ "[CHỜ K THIẾT KẾ]" | Chờ K |
| `flashback_2` | 2 | Cái tát ở phòng khách L05 | Đã dựng, lời [NHÁP] |
| `nightmare` | 2 | Ác mộng ở L26 | Đã dựng, lời của K |
| `day3_morning` | 3 | Tỉnh dậy, sáng ở L02 | [NHÁP] |
| `day3_work` | 3 | Chữ "[CHỜ K THIẾT KẾ]" | Chờ K |
| `l03_drinks` | 3 | Uống rượu với Kai, góc nhìn Kaine | [NHÁP] |

## Flashback 1: nghe lén dưới bếp [NHÁP]

- **Ở:** L05, khuya, hầu hết đèn đã tắt, chỉ góc ăn sáng còn sáng. Người chơi là Beatrice hồi trước khi du học.
- **Ai có mặt:** bố (`father_past`), mẹ (`mother_past`), Alice (`alice_diner`, không tạp dề).
- **File:** `scripts/ch1_b/flashback_1.gd`, `data/dialogue/ch1_flashback_1.json`.

Màn hình đen hiện "Trước kia", rồi Beatrice đứng trong phòng mình ở tầng 2.

- **Beatrice:** *(Khát quá. Xuống bếp lấy cốc nước vậy.)*

Người chơi tự đi xuống cầu thang. Xuống gần tới tầng 1:

- **Beatrice:** *(Khuya thế này mà dưới bếp vẫn sáng đèn.)*

Bước vào bếp thì Beatrice tự nấp sau góc tường, camera phóng về ba người quanh bàn:

- **Mẹ:** Con ăn thêm đi, Alice. Đứng quán cả ngày rồi.
- **Alice:** Con no rồi ạ.
- **Bố:** Tháng này con đưa được từng này, bố mẹ mừng lắm.
- **Alice:** Con chỉ giữ lại một ít tiền đi xe thôi.
- **Mẹ:** Ừ. Mẹ cất cho con cả. Nhà này có ai thương con bằng mẹ đâu.
- **Alice:** Thế còn chuyện đi học của con...
- **Bố:** Sang năm. Quán đang khó, con ráng thêm một năm nữa.
- **Mẹ:** Tiền vẫn là của con, mất đi đâu mà sợ. Đủ là con đi học ngay.
- **Alice:** Vâng. Con tin bố mẹ.
- **Beatrice:** *(Tiền đó đâu phải để dành cho chị.)*
- **Beatrice:** *(Tiền đó là để mình đi du học.)*

Màn hình tối rồi sáng lại, bố mẹ đã đi, Alice ngồi lại một mình.

- **Beatrice:** *(Bố mẹ về phòng rồi. Lấy nước rồi lên thôi.)*

Người chơi lấy cốc nước cạnh bồn rửa (E). Alice quay sang:

- **Alice:** Beatrice? Em chưa ngủ à?
- **Beatrice:** Em khát nước.
- **Alice:** Uống rồi ngủ sớm đi, mai em còn đi học.
- **Alice:** Bố mẹ bảo sang năm chị được đi học lại đấy.
- **Beatrice:** Vậy à. Mừng cho chị.
- **Beatrice:** *(Ngu thật. Người ta nói gì cũng tin.)*
- **Beatrice:** *(Mày hy sinh vì tao là đúng rồi.)*
- **Beatrice:** *(Nhà này chỉ cần một đứa được đi thôi. Và đứa đó không phải mày.)*
- **Beatrice:** Chị ngủ ngon.

Bấm E thêm, không bắt buộc. Ảnh gia đình trên lò sưởi:

- **Beatrice:** *(Ảnh cả nhà. Chị Alice đứng sát mép, bị khung cắt mất một nửa.)*

Tủ lạnh:

- **Beatrice:** *(Phần cơm của mình mẹ để riêng. Mình chỉ muốn uống nước thôi.)*

**Cờ:** `flashback_1_done`.

Lời chửi của Beatrice để dạng suy nghĩ: nếu nói ra thì Alice biết chuyện tiền ngay đêm đó, không khớp flashback 2.

## Sáng ngày 2 [NHÁP]

- **Beatrice:** *(Lại tới giờ đi làm rồi.)*

Nếu ngày 1 chọn "Anh đừng nói vậy":

- **Beatrice:** *(Hôm qua mình bảo anh đừng nói vậy. Anh chẳng trả lời.)*

Nếu ngày 1 im lặng:

- **Beatrice:** *(Hôm qua mình chỉ biết im lặng. Chắc anh cũng không để ý.)*

Mở tủ quần áo:

- **Beatrice:** *(Mặc gì để anh khỏi phiền lòng đây?)*

Bảng có 4 bộ. Ba bộ của ngày 1 hiện nhưng khóa, bấm vào thì hiện: "anh ấy bảo không thích mình mang như thế này". Chỉ chọn được bộ kín đáo, chọn xong cửa mới mở.

## Flashback 2: cái tát [NHÁP]

- **Ở:** L05, phòng khách, buổi tối, một tuần trước khi Beatrice đi. Người chơi là Beatrice, đứng yên, chỉ xoay đầu được ở đoạn đầu.
- **File:** `scripts/ch1_b/flashback_2.gd`, `scripts/core/blows.gd` (tát, ngã), `data/dialogue/ch1_flashback_2.json`.

- **Beatrice:** *(Tuần sau mình đi rồi. Cuối cùng cũng ra khỏi cái nhà này.)*

Alice đi từ hành lang vào, đứng trước mặt Beatrice:

- **Alice:** Em biết từ bao giờ?
- **Beatrice:** Biết gì cơ?
- **Alice:** Tiền của chị. Bố mẹ không để dành đồng nào. Đóng học cho em hết rồi.
- **Beatrice:** À. Chuyện đó.
- **Alice:** Chị hỏi em biết từ bao giờ.
- **Beatrice:** Từ cái đêm chị ngồi dưới bếp ấy.
- **Alice:** Em biết, mà em không nói với chị một câu?
- **Beatrice:** Nói làm gì? Chị tự đưa đấy chứ, có ai ép chị đâu.

*Alice bước tới tát Beatrice. Màn hình chớp trắng, đầu quay sang phải, tai ù. Alice lùi lại.*

- **Beatrice:** Mày dám đánh tao à?
- **Alice:** Chị...
- **Beatrice:** Mày tưởng mày là ai? Cả đời mày chỉ biết bưng bê cho người ta.
- **Beatrice:** Mày hy sinh vì tao là đúng rồi. Không kiếm ra tiền thì nhà này nuôi mày làm gì?
- **Beatrice:** Khóc đi. Khóc xong thì ra quán mà làm tiếp.

*Cửa trước mở, bố vào, mẹ theo sau.*

- **Bố:** Hai đứa làm cái gì đấy?
- **Beatrice:** Bố ơi, chị ấy đánh con!

*Bố đi thẳng tới tát Alice một cái rất to, Alice ngã xuống sàn.*

- **Mẹ:** Mày đánh em mày à? Nuôi mày từng ấy năm để mày trả ơn thế này à?
- **Alice:** Tiền đó... là của con...
- **Bố:** Tiền nào của mày? Ăn cơm nhà này thì phải làm cho nhà này.
- **Mẹ:** Em nó sắp đi rồi mà mày còn muốn phá. Đồ ích kỷ.

*Cắt sang mắt Alice, nhìn từ dưới sàn lên.*

- **Mẹ:** Beatrice, có đau không con? Đưa mẹ xem nào.
- **Beatrice:** Con không sao. Mẹ đừng mắng chị ấy nữa.

*Mẹ quay sang Beatrice. Beatrice nhìn xuống Alice và cười.*

- **Alice:** *(Nó đang cười.)*

**Cờ:** `flashback_2_done`.

## Ác mộng đêm ngày 2

- **Ở:** L26, ngay sau flashback 2. Là bước riêng, tự lưu, nên thua hay chơi tiếp không phải xem lại cái tát.
- **File:** `scripts/ch1_b/nightmare.gd`, `data/dialogue/ch1_nightmare.json`, cảnh `l26_nightmare_corridor` trong `blender/scripts/locs_ch1.py`.

**Cảnh báo nội dung** trên nền đen: "Tiếp tục" hoặc "Bỏ qua, sang sáng ngày 3".

*Camera lùi từ nụ cười ở flashback 2 ra sau lưng Beatrice hiện tại (`beatrice_night`), đang đứng trong phòng tối nhìn quá khứ qua khung cửa sổ.*

- **Beatrice:** Không phải thế. Đừng làm thế với chị ấy.
- **Beatrice:** Tôi là một kẻ ích kỷ.
- **Beatrice:** Tôi là một con quái vật.

*Cửa sổ tối dần. Hành lang tối, đèn chập chờn. Beatrice đưa cánh tay đầy sẹo đang chảy máu lên (`night_arm`, chỉ có trong mơ). Mỗi lần nhấn [E] màn hình tối đi rồi trên tay có thêm một chữ, đủ bốn lần ra DEAD.*

*Bóng đen cầm dao ở phía sau (`alice_diner` tô đen):*

- **???:** Tao ghét mày.
- **???:** Mày đã lấy đi tất cả mọi thứ.
- **???:** Tao chỉ muốn sống yên ổn thôi không được sao.
- **???:** Kể cả tia sáng cuối cùng của tao.
- **???:** MÀY CŨNG ĐÒI LẤY ĐI. *(chữ rung)*
- **???:** TAO KHÔNG CHO PHÉP. *(chữ rung)*

**Rượt đuổi:** giữ Shift để chạy, bóng đen đuổi phía sau. Trên tường có mũi tên và chữ, chữ hiện cả ở phụ đề. Bị bắt hoặc rẽ sai: bị túm từ phía sau, đâm vào ngực, GAME OVER, nhấn [E] chạy lại từ đầu đoạn.

| Lần rẽ | Hướng | Nội dung |
|---|---|---|
| 1 | Phải | Mình không đáng được tha thứ |
| 2 | Phải | Mình không thể đối mặt với chị ấy |
| 3 | Trái | Mình không xứng đáng làm người |
| 4 | Phải | Tại sao họ lại cứu mình. Mình không xứng. |
| 5 | Phải | Mình cần trả ơn. Mình phải dành cả cuộc đời này để xin lỗi chị ấy |
| 6 | Trái | Tại sao khi gặp lại, chị lại không oán trách em? |
| 7 | Phải | Chị phải trừng phạt em cơ chứ! |
| 8 | Phải | Đừng tha thứ! |
| 9 | Trái | Tôi muốn chết! |

*Căn phòng mờ tối, một cái ghế và sợi dây treo trên trần. Người chơi tự đi vào, lối quay lại bị chặn. Tới gần: "Nhấn [E] để kết thúc". Beatrice bước tới, chưa chạm dây thì có giọng nói phía sau:*

- **???:** Trước giờ tôi là con người của công việc thôi.

*Beatrice quay lại, thấy bóng đen ở cửa (`kaine_home` tô đen).*

- **Beatrice:** ...
- **???:** Không ngờ tôi với cô có nhiều điểm chung thật đấy.
- **Beatrice:** ...
- **???:** Beatrice. Anh thích nụ cười của em.
- **Beatrice:** Kaine?

*Camera phóng sát mặt, mặt Kaine hiện dần ra, rồi bóng đen lao tới, tiếng thét, màn hình đen.*

**Cờ:** `nightmare_done`.

## Sáng ngày 3 [NHÁP]
*Beatrice nằm trên giường, giật mình tỉnh khỏi cơn ác mộng.*

- **Beatrice:** *(Lại là cơn ác mộng này.)*
- **Beatrice:** *(Mình đã ổn rồi. Chỉ cần có Kaine thì mọi chuyện với mình sẽ ổn.)*

*Cô ngồi dậy, ra khỏi giường.*

- **Beatrice:** *(Ngày nào cũng như ngày nào.)*

Mở tủ quần áo:

- **Beatrice:** *(Cứ mặc như hôm qua là được.)*

## Uống rượu với Kai [NHÁP]

- **Ở:** L03, buổi tối. Người chơi là Kaine, ngồi trên sofa. Kai (`kai_casual`) ngồi bên trái, tay cầm ly.
- Kẻ giết người trong bản tin là một người khác, không phải Alice. Cảnh này nằm trước án mạng đầu tiên của Alice. Ở Chương 3, khi dọn hiện trường cho Alice, Kaine lợi dụng vụ này để đổ tội cho hắn.

- **Kai:** Nhà mày vẫn lạnh như cũ. Được cái có rượu.
- **Kaine:** Mày tới vì rượu chứ có tới vì tao đâu.
- **Kai:** Thì cũng như nhau cả.

*Kai uống một ngụm.*

- **Kai:** Hôm trước tao gặp Beatrice ngoài phố. Suýt nữa không nhận ra.
- **Kaine:** Sao?
- **Kai:** Khác hẳn hồi mày mới dẫn ra mắt. Hồi đó váy ngắn, cười to, nói không ai chen vào được câu nào.
- **Kai:** Giờ thì kín cổng cao tường. Chào tao một câu rồi cúi mặt đi thẳng.
- **Kaine:** Người ta lớn lên thì khác đi thôi.

*Kai uống một ngụm.*

- **Kai:** Mày nhớ hồi trước mày say, mày tả cho tao nghe mẫu vợ lý tưởng của mày không?
- **Kaine:** Không nhớ.
- **Kai:** Dịu dàng, ít nói, ăn mặc kín đáo, nấu ăn ngon. Tao còn cười, bảo thời này kiếm đâu ra.
- **Kai:** Giờ nhìn Beatrice, tao thấy giống y như mày tả. Từng chút một.
- **Kaine:** ...
- **Kai:** Mày may mắn đấy. Mà cũng lạ. Có ai tự dưng biến thành người khác đâu.

*Kai uống một ngụm.*

*Tivi đang chiếu phim thì bị cắt ngang bởi bản tin đêm. Cả hai nhìn lên.*

- **Bản tin:** Cảnh sát vẫn chưa tìm ra kẻ đứng sau loạt án mạng đang gây hoang mang cho cả thành phố.
- **Bản tin:** Các nạn nhân không quen biết nhau. Hiện trường gần như không để lại dấu vết nào.
- **Bản tin:** Người dân được khuyên không nên ra đường một mình vào ban đêm.

*Kai quay lại nhìn Kaine.*

- **Kai:** Vụ của đội tao đấy.
- **Kaine:** Mày nằm trong đội điều tra à?
- **Kai:** Ừ. Mãi không phá được. Họp suốt ngày mà toàn đi lòng vòng.
- **Kai:** Nói thật, hôm nay tao tới là vì chuyện này. Mày rành tâm lý tội phạm. Mày nhìn vụ này kiểu gì?
- **Kaine:** Tao làm IT.
- **Kai:** IT mà trong nhà có cả kệ sách tội phạm. Nói đi.

*Kai uống một ngụm.*

- **Kaine:** Bọn mày đang tìm người có thù với nạn nhân?
- **Kai:** Ừ. Không ra ai cả.
- **Kaine:** Vậy thì đừng hỏi ai ghét họ. Hỏi xem họ giống ai.
- **Kai:** Giống ai là sao?
- **Kaine:** Loại người này không giết người lạ. Trong đầu họ chỉ có một người, và họ giết đi giết lại người đó.
- **Kaine:** Hiện trường sạch là vì họ không hoảng. Sáng hôm sau họ vẫn đi làm, vẫn chào hàng xóm.
- **Kai:** Tức là có khi ngồi ngay cạnh mà mình cũng không biết.
- **Kaine:** Ừ.

*Kai uống một ngụm.*

- **Kai:** Nghe mày nói mà tao lạnh cả sống lưng. Để mai tao thử lật lại theo hướng đó.
- **Kaine:** Uống đi. Muộn rồi.

*Camera rời mắt Kaine, quay mặt Kaine đang uống rượu, đưa sát dần.*

- **Kaine:** *(Người tôi tả hôm đó không phải là một mẫu người. Là một người có thật.)*

**Cờ:** `drinks_done`. Sau đó hiện "Hết Chương 1", về menu.
