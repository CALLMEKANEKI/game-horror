# Kịch bản Chương 1, ngày 1

Nhân vật điều khiển: Beatrice. Bản này chép từ code và dữ liệu ngày 02/01/2027, sau tag `slice-v1`, cập nhật sau lô A đến D.

- **Nguồn đúng là file JSON.** K sửa lời trực tiếp ở JSON, file này cập nhật theo sau mỗi lô sửa.
- **Chữ nghiêng trong ngoặc** là độc thoại trong đầu (`"thought": true`).
- **Trạng thái:** [NHÁP] hoặc [ĐÃ DUYỆT]. Trạng thái từng nhịp ở bảng tóm tắt. Cả 11 nhịp đã chơi được.
- **Ai có mặt** chỉ tính người có trong cảnh. Beatrice là góc nhìn thứ nhất nên không thấy model của cô.
- **Thời lượng** là ước tính từ thời gian chờ trong code và tốc độ đọc khoảng 15 chữ cái mỗi giây, chưa đo khi có người chơi thật.

## Tóm tắt

| Nhịp | Cảnh | Nội dung | Ai có mặt | Thời lượng | Trạng thái |
|---|---|---|---|---|---|
| 1 | L02 | Buổi sáng, chọn trang phục | Beatrice | 1–3 phút | [NHÁP] |
| 2 | L01 | Đi làm: đồng nghiệp, hóa đơn, tin nhắn, cuộc họp | Beatrice, Kaine, đồng nghiệp, các NPC | 3–4 phút | [NHÁP] |
| 3 | L04 | Kaine lái xe, Beatrice ngủ gật | Beatrice, Kaine | khoảng 30 giây | [ĐÃ DUYỆT] |
| 4 | L04 | Ác mộng | Beatrice, Kaine, người phụ nữ giống Alice | khoảng 30 giây | [ĐÃ DUYỆT] |
| 5 | L04 | Tỉnh dậy, Kaine chê bộ đồ | Beatrice, Kaine, Alice | khoảng 15 giây | [ĐÃ DUYỆT] |
| 6 | L04 + phố L08 | Alice lên xe | Beatrice, Kaine, Alice | khoảng 6 giây | [ĐÃ DUYỆT] |
| 7 | L04 + phố L08 | Nói chuyện, Kaine nổi nóng | Beatrice, Kaine, Alice | khoảng 1 phút | [ĐÃ DUYỆT] |
| 8 | L05 | Năm người cùng nhau ăn tối, nói chuyện sau đó đi về | Beatrice, Kaine, Alice, bố mẹ của Alice và Beatrice | 2–3 phút | [NHÁP] |
| 9 | L04 + phố L08 | Kaine đưa Alice về. | Beatrice, Kaine, Alice | khoảng 1 phút | [NHÁP] |
| 10 | phố L08 | Kaine đưa Beatrice về nhà, Kaine hôn Beatrice | Beatrice, Kaine | khoảng 1 phút | [NHÁP] |
| 11 | Màn hình đen | "Hết ngày 1", về menu | Không có ai | 3 giây | [ĐÃ DUYỆT] |

Tổng: khoảng 5-10 phút.

**Trình tự** nằm trong `scripts/core/story_flow.gd`. Nút "Chơi Chương 1, ngày 1" ở menu xóa mọi cờ và lựa chọn cũ rồi mở cảnh đầu. Mỗi cảnh kết thúc khi một cờ được đặt:

| Bước | Cảnh Godot | Cờ kết thúc |
|---|---|---|
| `l02_morning` | `scenes/ch1_b/beatrice_room.tscn` | `door_front` |
| `l01_office` | `scenes/ch1_b/office_day.tscn` | `office_done` |
| `l04_drive` | `scenes/ch1_b/evening_drive.tscn` | `drive_done` |
| `l05_dinner` | `scenes/ch1_b/family_dinner.tscn` | `dinner_done` |
| `l04_home` | `scenes/ch1_b/drive_home.tscn` | `home_done` |

F1 bất cứ lúc nào: bỏ dở, về menu.

**Camera khi đối thoại** (`scripts/dialogue/talk_camera.gd`): khóa chuột, ai nói thì quay sang người đó trong 0,4 giây. Từ hai người khác trở lên mà lọt chung trong 80 độ thì giữ một góc rộng thấy tất cả. Câu độc thoại giữ nguyên góc. Cảnh chỉ có độc thoại thì người chơi vẫn nhìn tự do. Ác mộng dùng camera riêng.

**Model khung:** người chưa có model dùng thân mẫu tô màu. Khi có file `assets/models/<tên>.glb` thì game tự dùng model thật (bảng ở `scripts/core/actor.gd`).

---

## Nhịp 1. Buổi sáng ở phòng Beatrice [NHÁP]

- **Ai có mặt:** **Beatrice** (người chơi), một mình. Kaine chỉ được nhắc tới.
- **Cảnh:** L02, `scripts/ch1_b/beatrice_room.gd`.
- **Thời lượng:** 1–3 phút, tùy người chơi khám phá.

**Người chơi làm gì**
1. Xuất hiện giữa phòng. Beatrice nói câu mở đầu.
2. Góc trên bên trái có bảng chỉ dẫn: "Thay đồ và soi gương", "Đi làm". Chọn đồ xong thì dòng đầu được đánh dấu.
3. Ra cửa chính hoặc soi gương đứng khi chưa thay đồ: lời nhắc "Chưa thay đồ".
4. Tới tủ quần áo, bấm E. Beatrice nói một câu, rồi hiện bảng ba bộ. Esc đóng bảng, chưa chọn.
5. Tới gương đứng cạnh tủ, bấm E: góc nhìn thứ ba từ phía trước, Beatrice mặc bộ đã chọn. F cận mặt, chuột hoặc WASD xoay quanh, lăn chuột phóng to thu nhỏ, E hoặc Esc thôi.
6. Thay đồ và soi gương bao nhiêu lần cũng được. Chỉ cần đã thay đồ là ra khỏi cửa được.
7. Ra cửa chính, bấm E. Cửa mở 0,5 giây rồi màn hình tối.

**Lựa chọn `ch1_day1_outfit`**, tiêu đề "Hôm nay mặc gì?". File `data/ch1/outfits.json`:

| `id` | Nhãn | Dòng phụ trong bảng | Câu của Kaine ở nhịp 5 |
|---|---|---|---|
| `lace` | Áo ôm trắng tay ren, quần short đen | Bộ này mình mặc từ hồi mới vào công ty. | Ren mỏng thế này, ai cũng nhìn được. Lần sau em đừng mặc như vậy nữa. |
| `slip_dress` | Váy hai dây đen, ngắn trên gối | Lâu rồi anh không để ý mình mặc gì. | Tối lạnh mà mặc hai dây. Em không biết lạnh à?. |
| `red_top` | Áo đỏ hở vai, chân váy ngắn | Mặc màu này, chắc anh phải nhìn một cái. | Đừng mặc như này nữa. Anh không thích! |

**Model ba bộ đồ:** `beatrice_lace`, `beatrice_slip_dress`, `beatrice_red_top`, đầu thật trên thân mẫu, quần áo là mảng màu (`blender/scripts/char_outfits.py`).

**Thoại.** File `data/dialogue/ch1_day1_morning.json`, phần `start`:

- **Beatrice:** Đến giờ đi làm rồi.

Phần `wardrobe`, mỗi lần mở tủ:

- **Beatrice:** Chọn một bộ đồ khiến anh ấy phải chú ý.

Tùy chọn, khi soi gương phòng tắm:

File `data/dialogue/bathroom.json`, phần `beatrice_room`:

- **Beatrice:** *(Tóc ổn. Mặt cũng ổn. Chắc anh ấy sẽ để ý.)*

**Cờ và lựa chọn:** `choices["ch1_day1_outfit"]`; cờ `door_front` kết thúc nhịp. Mỗi vật bấm E đặt một cờ trùng tên marker.

**Marker và cửa**

| Tên | Tác dụng hiện có |
|---|---|
| `spawn_player` | Chỗ xuất hiện |
| `door_front` | Khóa tới khi chọn đồ, mở ra là sang nhịp 2 |
| `door_bath` | Cửa phòng tắm, mở và đóng tự do |
| `interact_wardrobe` | Chọn trang phục |
| `interact_bath_sink`, `interact_bath_mirror`, `interact_bath_toilet` | Rửa tay, soi gương, xả nước |
| `interact_mirror` | Soi gương, góc nhìn thứ ba |
| `interact_necklace_box`, `interact_window`, `interact_bed`, `interact_sofa`, `interact_fridge`, `interact_bookshelf` | Hiện lời nhắc và đặt cờ, **chưa có phản hồi nào cho người chơi** |

---

## Nhịp 2. Ở công ty [NHÁP]

- **Ai có mặt:** **Beatrice** (người chơi). **Kaine** ngồi ở bàn mình, mặt quay về phía cửa sổ. **Đồng nghiệp** ngồi bên phải Beatrice (dãy bàn không có ghế bên trái cô). 7 NPC khác ngồi làm việc. Đồng nghiệp và NPC dùng model khung.
- **Cảnh:** L01, `scripts/ch1_b/office_day.gd`, minigame `scripts/minigames/office_task.gd`.
- **Thời lượng:** 3–4 phút.

**Người chơi làm gì**
1. Đọc độc thoại mở đầu.
2. Tìm bàn của mình: dãy sát cửa sổ, ghế phía cửa sổ, mặt quay về phía bàn Kaine. Màn hình máy tính hắt sáng xanh để dễ thấy.
3. Tới gần bàn (1,5 m) thì Beatrice tự ngồi xuống ghế, đồng nghiệp bắt chuyện. Từ đây cô ngồi tại bàn tới hết ngày: nhìn quanh được, không đi lại.
4. Bấm E, đối chiếu 8 dòng: "1. Khớp" hoặc "2. Lệch". Sai thì làm lại dòng đó. Không giới hạn giờ. Esc đóng bảng, giữ dòng đang làm.
5. Xong dòng 8, màn hình nhắn tin hiện lên. E để đọc từng tin. Trước mỗi tin có 1 giây đang nhập (bấm E để bỏ qua): tin của Beatrice có tiếng gõ phím rồi tiếng gửi, tin của Kaine có chuông báo.
6. Camera phóng về cửa phòng họp và giữ yên ở đó. Kaine đứng dậy đi vào một mình. Kaine vào rồi Beatrice mới nghĩ, và 5 NPC lần lượt đứng dậy đi vào. Người cuối vào thì cửa đóng, cô quay lại màn hình của mình.
7. Bấm E làm tiếp lượt hai, 5 dòng. Xong thì màn hình đen, chữ "18:00".
8. Độc thoại cuối.

**Thoại mở đầu.** File `data/dialogue/ch1_day1_office.json`, phần `start`:

- **Beatrice:** *(Còn một chồng hóa đơn phải nhập. Bàn mình ở dãy cuối, sát cửa sổ.)*

**Đồng nghiệp bắt chuyện.** Cùng file, phần `conversation`:

- **Đồng nghiệp:** Bạn trai cậu đến sớm lắm đấy. Hôm qua cũng tăng ca về trễ nữa.
- **Beatrice:** *(Anh ấy phải sửa lại phần báo cáo mà mình làm sai sao?)*
  (camera phóng về phía Kaine, câu sau trả lại)
- **Đồng nghiệp:** Nhớ bù đắp cho anh ấy nhiều vào :)
- **Beatrice:** Tớ biết rồi.

**Tin nhắn.** Cùng file, phần `message`:

- **Kaine:** Em nhớ là tối nay ta phải qua nhà bố mẹ em đấy.
- **Beatrice:** Vâng em biết rồi ạ.
- **Kaine:** À. Anh có đón thêm Alice nữa.
- **Beatrice:** Cả Alice nữa ạ?
- **Kaine:** Sao vậy? Bố mẹ em cũng gọi chị ấy về mà.
- **Beatrice:** Vâng em biết rồi ạ.

**Lúc Kaine vào họp.** Cùng file, phần `meeting`:

- **Beatrice:** *(Lại họp à. Dạo này anh ấy bận nhiều thật.)*

**Minigame "ĐỐI CHIẾU HÓA ĐƠN".** File `data/minigames/ch1_day1.json`, cột: Mã, Khách hàng, Số tiền.

| # | Phiếu | Máy | Đáp án | Suy nghĩ sau đó |
|---|---|---|---|---|
| 1 | HD-0417 · Nhà sách số 3 · 1.250.000 | HD-0417 · Nhà sách số 3 · 1.250.000 | Khớp |  |
| 2 | HD-0418 · Xưởng in phía Tây · 4.870.000 | HD-0418 · Xưởng in phía Tây · 4.780.000 | Lệch |  |
| 3 | HD-0423 · Tiệm hoa góc phố · 615.000 | HD-0423 · Tiệm hoa góc phố · 615.000 | Khớp | Lâu rồi anh không mua hoa. |
| 4 | HD-0431 · Kho vật tư · 2.300.000 | HD-0413 · Kho vật tư · 2.300.000 | Lệch |  |
| 5 | HD-0438 · Quán ăn tầng trệt · 96.000 | HD-0438 · Quán ăn tầng trệt · 96.000 | Khớp | Hôm qua anh lại ăn một mình. |
| 6 | Tuần này · Anh nói anh bận · 3 lần | Tuần này · Anh nói anh bận · 5 lần | Lệch | Mình đọc nhầm à? |
| 7 | Tin nhắn · Mình gửi cho anh · 6 | Tin nhắn · Anh trả lời mình · 1 | Lệch | Tập trung nào. |
| 8 | Kaine · vẫn còn · yêu mình | Kaine · vẫn còn · yêu mình | Khớp | Khớp. Chắc chắn là khớp. |

**Lượt hai, sau khi Kaine vào họp.** Cùng file, phần `lines_after_meeting` [NHÁP]:

| # | Phiếu | Máy | Đáp án | Suy nghĩ sau đó |
|---|---|---|---|---|
| 1 | HD-0446 · Tiệm giặt ủi · 180.000 | HD-0446 · Tiệm giặt ủi · 180.000 | Khớp |  |
| 2 | HD-0449 · Công ty vận tải · 3.460.000 | HD-0449 · Công ty vận tải · 3.640.000 | Lệch | Trong kia họp lâu thật. |
| 3 | HD-0452 · Văn phòng phẩm · 275.000 | HD-0425 · Văn phòng phẩm · 275.000 | Lệch |  |
| 4 | Tối nay · Trên xe của Kaine · 2 người | Tối nay · Trên xe của Kaine · 3 người | Lệch | Ừ. Có cả Alice nữa. |
| 5 | Tối nay · Ở nhà bố mẹ · sẽ ổn thôi | Tối nay · Ở nhà bố mẹ · sẽ ổn thôi | Khớp | Khớp. Sẽ ổn thôi mà. |

**Thoại cuối.** File `data/dialogue/ch1_day1_office.json`, phần `end`:

- **Beatrice:** *(Trời tối rồi. Anh đang đợi dưới xe.)*

**Lựa chọn:** không có.

**Cờ:** `office_done` kết thúc nhịp. File dữ liệu hỏng thì cờ này được đặt luôn để không kẹt truyện.

**Marker và cửa**

| Tên | Tác dụng hiện có |
|---|---|
| `spawn_player` | Gần cửa vào |
| `interact_computer`, `interact_desk_beatrice` | Mở minigame, bấm từ phía cửa sổ |
| `interact_desk_kaine`, `interact_lunch`, `interact_sink`, `interact_mirror` | Hiện lời nhắc và đặt cờ, **chưa có phản hồi nào cho người chơi** |
| `door_front` | Luôn khóa |
| `door_meeting`, `door_restroom`, `door_stall1` đến `door_stall4` | Mở và đóng tự do |

---

## Nhịp 3. Kaine lái xe, Beatrice ngủ gật [ĐÃ DUYỆT]

- **Ai có mặt:** **Beatrice** (người chơi) ở ghế phụ. **Kaine** cầm lái.
- **Cảnh:** L04, `scripts/ch1_b/evening_drive.gd`, hàm `_play_story()`. Nhịp 3 đến 7 nằm chung cảnh này.
- **Thời lượng:** khoảng 30 giây.

**Người chơi làm gì:** ngồi ghế phụ, nhìn quanh, bấm E để đọc thoại. Xe chạy trong phố đêm. Hết thoại, màn hình tối dần trong 1,6 giây.

**Thoại.** File `data/dialogue/ch1_day1_drive.json`, phần `drive`:

- **Beatrice:** Hôm nay anh mệt à?
- **Kaine:** Không.
- **Beatrice:** Từ lúc ra khỏi công ty anh chưa nói câu nào.
- **Kaine:** Anh đang lái xe.
- **Beatrice:** *(Anh vẫn còn giận chuyện mình làm sai báo cáo sao?)*
- **Beatrice:** *(Dạo này mình hỏi một câu thì anh trả lời một câu.)*
- **Kaine:** Còn xa. Em ngủ một chút đi.
- **Beatrice:** Vâng...

**Lựa chọn và cờ:** không có.

**Marker:** `cam_passenger` (chỗ ngồi của Beatrice). Mọi điểm bấm E trong xe đang tắt.

---

## Nhịp 4. Ác mộng [ĐÃ DUYỆT]

- **Ai có mặt:** **Beatrice** (người chơi) ở ghế lái, lúc đầu một mình. Từ bước 3 ở ghế sau có **Kaine** và **người phụ nữ giống Alice** (thoại ghi "???", dùng model Alice). Xe tải không thấy người lái.
- **Cảnh:** L04, hàm `_nightmare()`. Ánh đèn xanh, sương dày hơn, tiếng máy trầm xuống.
- **Thời lượng:** khoảng 30 giây, cộng thời gian người chơi chờ trước khi quay lại.

**Diễn biến**
1. Beatrice ngồi ghế lái, Kaine không có trên xe.
2. File `data/dialogue/ch1_day1_drive.json`, phần `dream_start`:

   - **Beatrice:** *(Mình đang lái à? Từ bao giờ?)*
   - **Beatrice:** *(Kaine đâu rồi?)*
3. Tiếng sột soạt ở ghế sau (`seat_rustle`).
4. File `data/dialogue/ch1_day1_drive.json`, phần `dream_noise`:

   - **Beatrice:** *(Có tiếng gì ở ghế sau.)*
5. **Người chơi tự quay ra sau** (quá 105 độ) hoặc bấm E ở ghế sau. Chưa quay thì cảnh chờ.
6. Camera tự quay hẳn ra sau: Kaine đang ôm một người phụ nữ giống Alice.
7. File `data/dialogue/ch1_day1_drive.json`, phần `dream_back`:

   - **Beatrice:** Kaine?
   - **Beatrice:** Anh đang làm gì vậy?
   - **Kaine:** Không phải việc của cô!
   - **???:** Kaine. Hôn em đi. (hai người áp mặt lại và hôn nhau)
8. Tiếng xe tải (`truck_approach`) từ rất nhỏ, to dần, trong 3,5 giây Beatrice vẫn nhìn ra ghế sau. Rồi camera giật lên (0,25 giây), xe tải lao tới trong 1,1 giây. Jumpscare: màn hình trắng 0,9 giây cùng tiếng đâm to hết cỡ (`truck_crash`), rồi đen, chỉ còn ù tai và nhịp tim (`ear_ring`).

**Lựa chọn:** không có. **Cờ:** `interact_rear_seat` nếu bấm E, không ảnh hưởng gì.

**Marker:** `cam_driver`, `interact_rear_seat` (chỉ bật ở bước 5).

---

## Nhịp 5. Tỉnh dậy [ĐÃ DUYỆT]

- **Ai có mặt:** **Beatrice** (người chơi) ở ghế phụ. **Kaine** cầm lái. **Alice** đứng chờ ở lề đường, chưa thoại.
- **Cảnh:** L04, hàm `_wake_up()`. Xe đang chạy vào phố L08.
- **Thời lượng:** khoảng 15 giây, xe dừng ở cạnh Alice.

**Người chơi làm gì:** ngồi ghế phụ, nhìn quanh, đọc thoại. Thấy Alice đứng dưới đèn trước khi xe dừng.

**Thoại.** File `data/dialogue/ch1_day1_drive.json`, phần `wake`:

- **Kaine:** Sao vậy?
- **Beatrice:** Không... em mơ thôi.
- **Kaine:** Sắp tới chỗ Alice rồi.
- **Kaine:** {outfit}
- **Beatrice:** *(Anh vẫn còn giận mình)*

`{outfit}` là câu của Kaine theo bộ đồ ở nhịp 1 (bảng trên).

**Lựa chọn:** không có lựa chọn mới, dùng lại `ch1_day1_outfit`. **Cờ:** không có.

**Marker:** `cam_passenger`. Chỗ Alice đứng là hằng số `ALICE_SPOT` trong script.

---

## Nhịp 6. Alice lên xe [ĐÃ DUYỆT]

- **Ai có mặt:** **Beatrice** (người chơi) ở ghế phụ. **Kaine** ở ghế lái. **Alice** từ lề đường lên ghế sau. Không ai nói.
- **Cảnh:** L04 và phố L08, hàm `_pick_up_alice()`.
- **Thời lượng:** khoảng 6 giây, người chơi không điều khiển.

**Diễn biến:** camera quay sang phải nhìn Alice, Alice đi tới xe, mở cửa sau bên phải, cúi vào ngồi ghế sau, cửa đóng. Camera quay ra sau từ phía giữa xe, rồi trả quyền nhìn cho người chơi.

**Thoại, lựa chọn, cờ:** không có.

**Cửa:** `door_rear_r` trong model xe, do script xoay, người chơi không bấm được. **Âm thanh:** `car_door_open`, `car_door_close`.

---

## Nhịp 7. Kaine nổi nóng [ĐÃ DUYỆT]

- **Ai có mặt:** **Beatrice** (người chơi) ở ghế phụ. **Kaine** ở ghế lái. **Alice** ở ghế sau. Chồng và nhà chồng Alice chỉ được nhắc tới.
- **Cảnh:** L04, xe đang đỗ.
- **Thời lượng:** khoảng 1 phút.

**Người chơi làm gì:** nhìn quanh, đọc thoại, chọn một lần. Esc không bỏ qua được lựa chọn. Hết thoại xe chạy tiếp 2,5 giây rồi màn hình tối.

**Thoại.** File `data/dialogue/ch1_day1_pickup.json`, phần `talk`:

- **Kaine:** Đợi lâu không?
- **Alice:** Mới một lát thôi.
- **Alice:** Beatrice. Lâu rồi không gặp em.
- **Beatrice:** Vâng. Chào chị.
- **Beatrice:** *(Hình như...)*
- **Beatrice:** Vậy chuyện chị với chồng chị...?
- **Alice:** Chị ở chỗ khác mấy hôm rồi.
- **Kaine:** Có chuyện gì xảy ra vậy
- **Alice:** Vẫn vậy.
- **Alice:** Hôm kia họ khóa cửa. Chị đứng ngoài đợi tới sáng.
- **Kaine:** Còn hắn?
- **Alice:** Ngồi trong nhà. Nghe thấy hết.
- **Kaine:** Quá quắt thật. Alice rõ ràng trực ca khuya vậy mà còn dám suy diễn lung tung.
- **Kaine:** Cái nhà đó, chết quách hết đi.
- **Beatrice:** *(Mình chưa bao giờ nghe anh nói bằng giọng đó.)*
- **[LỰA CHỌN `ch1_day1_anger`]** Kaine siết chặt vô lăng.
  - `speak_up`: “Anh đừng nói vậy.” (Lên tiếng.)
    - **Beatrice:** Anh đừng nói vậy.
    - **Kaine:** ...
    - **Alice:** Thôi. Cứ đi đi, kẻo muộn.
  - `stay_silent`: Im lặng (Nhìn ra ngoài cửa kính.)
    - **Alice:** Beatrice ít nói hơn hồi trước nhỉ.
    - **Kaine:** Em mệt à?
    - **Beatrice:** Một chút thôi ạ.
- **Beatrice:** *(Kaine. Anh dạo này khác quá!)*

**Cờ và lựa chọn:** `choices["ch1_day1_anger"]` là `speak_up` hoặc `stay_silent`; cờ `drive_done` kết thúc nhịp. Hiện chưa có chỗ nào khác trong game đọc lựa chọn này.

**Marker:** `cam_passenger`.

---

## Nhịp 8. Bữa tối ở nhà bố mẹ [NHÁP]

> K đã sửa một phần lời trong JSON ngày 02/01/2027, chờ K duyệt cả nhịp.

- **Ai có mặt:** **Beatrice** (người chơi). **Kaine**, **Alice**, **bố** và **mẹ** của Alice và Beatrice. Bố mẹ dùng model khung.
- **Cảnh:** L05, `scripts/ch1_b/family_dinner.gd`. Năm người đã ngồi sẵn quanh bàn tròn, không có đoạn đi vào nhà. Từ trái sang: Kaine, bố, mẹ, Alice.
- **Thời lượng:** 2–3 phút.

**Người chơi làm gì:** ngồi tại bàn, đọc thoại, không đi lại. Không có lựa chọn.

**Camera:** góc rộng cố định thấy cả bốn người. Khi Beatrice nghĩ về Alice hoặc Kaine thì phóng về người đó (`"zoom"` trong JSON), câu sau về góc rộng. Bốn người ngồi yên, không quay đầu. Kaine ngồi đối diện Alice nên ánh mắt anh luôn hướng về cô.

**Thoại.** File `data/dialogue/ch1_day1_dinner.json`, phần `dinner`:

- **Mẹ:** Ăn đi con. Mẹ nấu toàn món con thích đấy, Beatrice.
- **Beatrice:** Con cảm ơn mẹ.
- **Mẹ:** Dạo này con gầy đi phải không? Ở công ty vất vả lắm à?
- **Beatrice:** Không đâu mẹ. Chỉ hơi nhiều việc thôi ạ.
- **Bố:** Có Kaine làm cùng thì bố cũng yên tâm. Công việc của cháu dạo này thế nào?
- **Kaine:** Vẫn ổn ạ. Chỉ là hay phải ở lại muộn.
- **Bố:** Còn trẻ thì cố mà làm. Nhưng nhớ để ý tới con bé nhà bác.
- **Kaine:** Vâng. Cháu nhớ ạ.
- **Beatrice:** *(Anh trả lời bố còn dài hơn trả lời mình.)*
- **Mẹ:** Thế hai đứa tính tới đâu rồi?
- **Kaine:** Dạ... bọn cháu vẫn đang thu xếp.
- **Beatrice:** Mẹ, chuyện đó để sau đi ạ.
- **Mẹ:** Ừ thì mẹ chỉ hỏi vậy thôi.
- **Alice:** Đồ ăn ngon lắm ạ.
- **Mẹ:** Ừ.
- **Beatrice:** *(Từ nãy tới giờ, đây là câu đầu tiên mẹ nói với chị Alice.)*
- **Bố:** Gia đình con sao rồi?
- **Alice:** Con không ở bên đó mấy hôm rồi.
- **Mẹ:** Lại giận dỗi gì nữa? Cố mà nhường nhịn đi. Chuyện nhỏ mà.
- **Alice:** Vâng. Con nhịn quen rồi.
- **Bố:** Ở vài hôm rồi về. Rồi quay về đúng sai gì cũng phải xin lỗi người ta.
- **Kaine:** Hôm kia họ khóa cửa, để Alice đứng ngoài sân tới sáng.
- **Mẹ:** ...
- **Bố:** Ừ.Chuyện thường ngày thôi. ALice không hòa thuận với họ lắm.
- **Kaine:** ...
- **Alice:** Thôi, không sao đâu. Cả nhà ăn đi, nguội hết rồi.
- **Beatrice:** *(Chẳng ai nói gì nữa. Chỉ còn tiếng đũa chạm vào bát.)*
- **Beatrice:** Mẹ ơi, đồ ăn hôm nay ngon lắm ạ.
- **Mẹ:** Ừ. Rảnh thì ghé. Mẹ nấu cho con với Kaine ăn.
- **Beatrice:** *(Không biết Kaine đang nghĩ gì nhỉ.)*
- **Kaine:** Cũng muộn rồi. Cháu xin phép đưa Beatrice và Alice về.
- **Bố:** Ừ. Lái xe cẩn thận nhé cháu.
- **Mẹ:** Beatrice, mang ít đồ ăn về đi con. Mẹ gói sẵn cho hai đứa rồi.
- **Beatrice:** *(Chỉ có phần của mình và Kaine? Vậy phần của Alice đâu?)*
- **Beatrice:** Con cảm ơn ạ. Con chào bố mẹ ạ.
- **Alice:** Con về đây.
- **Kaine:** Cháu xin phép ạ.

**Cờ:** `dinner_done` kết thúc nhịp.

---

## Nhịp 9. Kaine đưa Alice về [NHÁP]

> K đã sửa một phần lời trong JSON ngày 02/01/2027, chờ K duyệt cả nhịp.

- **Ai có mặt:** **Beatrice** (người chơi) ở ghế phụ. **Kaine** cầm lái. **Alice** ở ghế sau, rồi xuống xe.
- **Cảnh:** L04 và phố L08, `scripts/ch1_b/drive_home.gd`, hàm `_drop_alice()`. Đúng chỗ đã đón Alice.
- **Thời lượng:** khoảng 1 phút.

**Diễn biến**
1. Xe chạy vào phố. Thoại phần `drop_alice`, một góc rộng thấy cả Kaine và Alice.
2. Xe dừng, tắt máy. Alice mở cửa sau, xuống xe.
3. Alice đi dọc vỉa hè về phía trước rồi rẽ vào hẻm giữa hai căn nhà. Camera và Kaine nhìn theo.
4. Thoại phần `after_alice`, camera phóng về Kaine. Kaine nổ máy, xe chạy đi, màn hình tối.

**Thoại.** File `data/dialogue/ch1_day1_home.json`, phần `drop_alice`:

- **Beatrice:** Chị cầm lấy đồ ăn mẹ gói này.
- **Alice:** Thôi, mẹ gói cho em mà.
- **Beatrice:** Em ăn không hết đâu.
- **Alice:** Vậy chị cảm ơn em.
- **Beatrice:** Chị ở một mình có ổn không?
- **Alice:** Ổn hơn ở bên kia.
- **Kaine:** Dừng ở đây nhé?
- **Alice:** Ừ, chỗ lúc nãy được rồi. Đi bộ vào một đoạn thôi.
- **Kaine:** Khuya rồi. Vào tới nhà thì nhắn cho mọi người biết.
- **Alice:** Biết rồi. Beatrice, ngủ ngon nhé.
- **Beatrice:** Vâng. Chị ngủ ngon.

Phần `after_alice`:

- **Beatrice:** *(Dạo gần đây anh không bảo mình nhắn tin khi về tới nhà nữa.)*
- **Beatrice:** *(Kaine dạo này hẳn phải căng thẳng lắm.)*
- **Beatrice:** Mình về thôi anh.
- **Kaine:** Ừ.

**Lựa chọn và cờ:** không có.

---

## Nhịp 10. Kaine đưa Beatrice về [NHÁP]

> K đã sửa một phần lời trong JSON ngày 02/01/2027, chờ K duyệt cả nhịp.

- **Ai có mặt:** **Beatrice** (người chơi), **Kaine**.
- **Cảnh:** L04 và phố L08, hàm `_bring_beatrice_home()`. Đoạn phố khác nhịp 9, cạnh gốc cây.
- **Thời lượng:** khoảng 1 phút, người chơi không điều khiển.

**Diễn biến**
1. Xe dừng, tắt máy. Kaine quay sang Beatrice.
2. Thoại phần `goodnight`.
3. Kaine rời tay khỏi vô lăng, nghiêng người lại gần trong 3 giây, Beatrice hơi nhích về phía anh. Màn hình tối dần trước khi chạm, rồi có tiếng hôn (`kiss`).
4. Câu nghĩ cuối hiện trên nền đen.

**Thoại.** File `data/dialogue/ch1_day1_home.json`, phần `goodnight`:

- **Kaine:** Tới nhà em rồi.
- **Beatrice:** Vâng. Hôm nay cảm ơn anh.
- **Kaine:** Bố mẹ em nấu ngon mà.
- **Beatrice:** Anh có ăn mấy đâu.
- **Kaine:** Anh hơi mệt thôi.
- **Beatrice:** Kaine này. Anh còn giận em à?
- **Kaine:** Giận gì cơ?
- **Beatrice:** Báo cáo em làm sai ấy. Anh phải ở lại sửa mà.
- **Kaine:** À. Không sao đâu. Em đừng lo.
- **Beatrice:** *(Có thật không?)*
- **Beatrice:** *(Anh ngủ ngon nhá.)*
- **Beatrice:** *(Mình cũng ngủ ngon nhé anh.)*
- **Beatrice:** *(Anh ấy vẫn yêu mình. Khớp. Chắc chắn là khớp.)*
- **Kaine:** Ừ. Ngủ sớm đi.
- **Beatrice:** *(Mình sẽ không để mất anh đâu.)*
- **Beatrice:** *(Mình sẽ không để mất anh đâu.)*
- **Beatrice:** *(Mình sẽ không để mất anh đâu.)*
- **Beatrice:** *(Mình sẽ không để mất anh đâu.)*
- **Beatrice:** *(Mình sẽ không để mất anh đâu.)*

Kaine hôn Beatrice, màn hình tối. Phần `kiss`, trên nền đen:

- **Beatrice:** *(Anh ấy vẫn yêu mình. Khớp. Chắc chắn là khớp.)*

**Cờ:** `home_done` kết thúc ngày.

---

## Nhịp 11. Hết ngày [ĐÃ DUYỆT]

- **Ai có mặt:** không có ai, chỉ có chữ.

Màn hình đen, chữ "Hết ngày 1" trong 2,5 giây, rồi về menu. Chữ nằm ở `END_TEXT` trong `story_flow.gd`. Chưa lưu game.

**Đã chốt 02/01/2027, chưa làm:** sau ngày 1 chuyển thẳng sang flashback 1 (L05), không về menu. Xem Task 7 trong `docs/SPEC.md`.

---

## Việc còn lại

### Đã chốt 02/01/2027: giữ game, sửa story bible
Ngày 1 có đi làm; Beatrice nghĩ Kaine giận vì báo cáo; Kaine chê bộ đồ trước khi tới chỗ Alice, không còn nhắc áo khoác (K sửa lời); Kaine rủa nhà chồng Alice chết hết; giữ nguyên lời Alice kể. Việc về nhà bố mẹ được nói ra ở tin nhắn của Kaine (nhịp 2).

### Lời thoại
- Chờ K duyệt: `ch1_day1_morning.json`, `ch1_day1_office.json`, `ch1_day1_dinner.json`, `ch1_day1_home.json`.
- Mục `note` trong `ch1_day1_pickup.json` và `data/minigames/ch1_day1.json` vẫn ghi [NHÁP].
- Lỗi gõ còn sót: `outfits.json` "Em không biết lạnh à?." (thừa dấu chấm); `ch1_day1_drive.json` "Anh vẫn còn giận mình" (thiếu dấu câu); `ch1_day1_pickup.json` "Có chuyện gì xảy ra vậy" (thiếu dấu hỏi); `ch1_day1_dinner.json` "Ừ.Chuyện thường ngày thôi. ALice" (thiếu dấu cách, thừa chữ hoa).

### Nội dung và code
- Chưa có gói đồ ăn khi Beatrice đưa cho Alice.
- 6 vật ở L02 và 4 vật ở L01 bấm E chưa có phản hồi.
- Model khung chờ model thật: ba bộ đồ của Beatrice, đồng nghiệp, NPC (prompt 05 đợt D), bố, mẹ.
- Lựa chọn `ch1_day1_anger` chưa có hệ quả về sau.
- Nối ngày 1 sang flashback 1 rồi ngày 2 (Task 7 trong `docs/SPEC.md`).
- L05 dựng lại thì bàn ăn đổi chỗ và đổi hình: phải sửa lại nhịp 8.
- `GameState.save_game()` có sẵn nhưng chưa được gọi. Hết ngày 1 chưa đổi `current_day`.
- Chưa có nhạc. Âm nền và tiếng động tự tạo (`tools/make_sfx.py`) đã gắn cho cả ngày 1, bộ thêm ngày 02/01/2027 chờ K nghe duyệt.
- Trang Itch.io cần cảnh báo thêm: âm thanh rất to đột ngột và màn hình chớp trắng.
- Cần một lần chơi thật từ đầu tới cuối để đo thời lượng.
