# Đặc tả: Game Horror (tên tạm)

## Mục tiêu
Game horror tâm lý góc nhìn thứ nhất, nặng về kể chuyện, phong cách PS1 low-poly, phát hành trên Itch.io. Làm solo, 4–7 giờ/tuần.

Cốt truyện: `docs/story-bible.md`. Thứ tự sự kiện: `docs/timeline.md`. Bối cảnh: `docs/locations.md`. Hình ảnh: `docs/ART-BIBLE.md`.

## Tính năng chính
- 4 chương, kể không theo thứ tự thời gian, có flashback. Số ngày của Chương 2: [chưa chốt: 5–7 ngày].
- Người chơi điều khiển Beatrice và Kaine.
- Khám phá nhiều khu vực nhỏ có vật tương tác.
- Chọn trang phục mỗi sáng ở Chương 1.
- Minigame ban ngày ở Chương 1 và 2, Chương 2 khó hơn. Có minigame riêng trong flashback và ở Chương 4.
- Hai ending, tùy Beatrice bắn hay không bắn Alice:
  - Bắn: "Cừu Đen Im Lặng".
  - Không bắn: [chưa chốt: tên ending].
- Content warning trên trang Itch.io. Phải ghi rõ: tự làm hại bản thân, tự sát, bạo lực, máu, hù dọa bất ngờ. Trước ác mộng Chương 1 có màn cảnh báo và nút bỏ qua.

## Ngoài phạm vi
- Open world.
- Cảnh đột nhập trường và vụ khủng bố trực tiếp. Vụ du thuyền chỉ xuất hiện qua bài báo trong phòng Kaine.
- Dựng các nơi chỉ kể bằng thoại hoặc màn hình đen (danh sách ở mục C của `docs/locations.md`).

## Hiện trạng
- Cả 23 bối cảnh đã có bản dựng đầu tiên: hình khối, ánh sáng, điểm tương tác.
- Mới có ở Chương 1 ngày 1: hoạt ảnh nhân vật, hội thoại, minigame, tiếng động và âm nền tự tạo (`tools/make_sfx.py`). Các phần khác chưa có. Chưa có biến thể ngày/đêm/mưa.
- Nhấn E hiện chỉ đặt cờ trong `GameState` và in log.

## Quyết định đợt 2 (31/12/2026)
Việc của từng cảnh: `docs/CANH-DOT-2.md`. Prompt: `docs/prompts/01` đến `10`, làm theo mục "Thứ tự chạy" bên dưới. Quy tắc chung ở `docs/prompts/QUY-TAC.md`.
- Bạn cảnh sát của Kaine tên là Kai.
- L09 đã bỏ. Mọi cảnh uống rượu giữa Kaine và Kai diễn ra ở nhà Kaine (L03).
- L23 đã gộp vào L22 "Đồn cảnh sát". Các cảnh khác giữ nguyên số.
- Gia đình kẻ bắt nạt gồm 3 người, tính cả kẻ bắt nạt.
- Sinh đường ngẫu nhiên chỉ dùng cho L11. L10 là cảnh lái xe, tuyến cố định.
- Tên cửa hàng, trường, đồn trong game đều hư cấu.
- L07: cửa hàng sâu 3 m, theo `docs/CANH-DOT-2.md`. Mặt bằng vẽ sâu 10 m thì không theo.
- L16 là rừng đêm mưa, không phải ngõ.
- Giữ độ phân giải nội bộ 640×360.
- L01 nằm trong vertical slice.
- Cảnh chính là menu chọn cảnh (`scenes/location_menu.tscn`).
- L03 là cảnh chuẩn để so các cảnh khác.
- Căn hộ Kaine (L03) ở tầng 9 (chọn ở prompt 03 phase 1b vì story bible và `docs/locations.md` không ghi). Mặt đường thấp hơn sàn căn hộ 29,6 m: 8 tầng × 3,7 m. Cảnh nền dựng bằng `P.backdrop_city(floor=9, ...)`.
- Cảnh không có ngân sách tam giác, chỉ ghi số hiện có. Nhân vật theo `docs/NHAN-VAT.md`.

## Task

Làm theo thứ tự. Task 1–4 là vertical slice Chương 1 ngày 1. Thứ tự cảnh khi chơi (chốt 02/01/2027): L02 (sáng) → L01 (đi làm) → L04 (tối) → L05 (ăn tối) → L04 (đưa về). Ác mộng, phố L08 và lúc Alice lên xe nằm chung trong một cảnh L04 (`scenes/ch1_b/evening_drive.tscn`).

### Task 1: Chọn trang phục (L02)
- **Yêu cầu:** Buổi sáng, Beatrice chọn trang phục ở tủ quần áo. Lựa chọn lưu bằng `GameState.record_choice`.
- **Xong khi:** nhấn E ở tủ, chọn được một bộ, và lựa chọn có trong `GameState.choices`. Chạy headless không có dòng `ERROR`.
- **Không làm:** trang phục cho ngày 2 và 3 (xem Task 7).
- **Còn thiếu:** K duyệt lời. Chốt 02/01/2027: 3 bộ phong cách thoáng, chọn bằng chữ, xem được khi soi gương đứng (model tạm), mỗi bộ đổi một câu Kaine chê bộ đồ. Dữ liệu: `data/ch1/outfits.json` (bản nháp). Trong truyện, cửa L02 khóa tới khi đã chọn.

### Task 2: Hội thoại
- **Yêu cầu:** Đọc hội thoại và lựa chọn từ JSON UTF-8 trong `data/dialogue/`, code đặt trong `scripts/dialogue/`.
- **Xong khi:** một đoạn thoại tiếng Việt hiện đúng dấu, đi hết được, và một lựa chọn được lưu vào `GameState`.
- **Không làm:** hội thoại của các chương khác.
- **Còn thiếu:** [chưa chốt: lời thoại Chương 1 ngày 1]

### Task 3: Xe và Alice (L04, L08)
- **Yêu cầu:** Kaine (`kaine_out`) lái, Beatrice (người chơi) ngồi ghế phụ rồi ngủ gật. Ác mộng: cô cầm lái, nhìn ra sau thấy Kaine hôn Alice, xe tải lao tới, tỉnh dậy. Xe chạy trong phố L08, dừng đón Alice, Alice mở cửa lên ghế sau và nói chuyện. Theo Chương 1 ngày 1 trong story bible.
- **Xong khi:** chơi liền từ lúc lên xe tới lúc nói chuyện với Alice, không phải quay về menu.
- **Đã dựng (02/01/2027), chờ K duyệt:** `scripts/ch1_b/evening_drive.gd`. Xe đứng yên, phố chạy ngược lại. Lời thoại: `data/dialogue/ch1_day1_drive.json`, `ch1_day1_pickup.json` [NHÁP].
- **Không làm:** nhà của Alice, flashback 1 và 2 (xem Task 7).

### Task 4: Minigame văn phòng (L01)
- **Yêu cầu:** Minigame bắt đầu từ máy tính ở L01, code đặt trong `scripts/minigames/`.
- **Xong khi:** bắt đầu, hoàn thành và thoát được minigame, người chơi đi lại được sau khi thoát.
- **Đã dựng (02/01/2027), chờ K duyệt:** `scripts/minigames/office_task.gd`, nội dung ở `data/minigames/ch1_day1.json` [NHÁP], cảnh `scenes/ch1_b/office_day.tscn`.
- **Không làm:** bản khó hơn của Chương 2.
- **Còn thiếu:** không. Chốt 02/01/2027: L01 nằm giữa L02 và L04. Minigame nhập liệu: đối chiếu từng dòng rồi chọn "khớp" hoặc "lệch", 8 dòng rồi thêm 5 dòng sau khi Kaine vào họp, không giới hạn giờ, các dòng cuối dần thành suy nghĩ về Kaine; sai thì làm lại dòng đó, thoát giữa chừng được.

### Task 5: Âm thanh
- **Yêu cầu:** Thêm âm thanh cho các cảnh trong slice, file đặt trong `assets/audio/`.
- **Xong khi:** các cảnh trong slice phát được âm thanh, mỗi file có nguồn và license được phép dùng.
- **Không làm:** đưa nhạc có bản quyền vào repo. "Cries and Whispers" và "The Last Waltz" chỉ là nhạc tham chiếu.
- **Còn thiếu:** [chưa chốt: danh sách âm thanh]

### Task 6: Biến thể ngày/đêm
- **Yêu cầu:** Thêm các trạng thái còn thiếu, theo cột ghi chú ở "Trạng thái dựng" trong `docs/locations.md`.
- **Xong khi:** mỗi biến thể có ảnh chụp đủ 4 góc theo `docs/ART-BIBLE.md` và không có dòng `ERROR`.
- **Không làm:** dựng lại hình khối. Phân biệt bằng ánh sáng và màu.
- **Còn thiếu:** [chưa chốt: thứ tự các biến thể]

### Task 7: Phần còn lại của Chương 1
Chốt 02/01/2027. Luồng chơi: ngày 1 → flashback 1 → ngày 2 → flashback 2 → ác mộng (L26) → ngày 3 → cảnh uống rượu (góc nhìn Kaine) → hết Chương 1.
- **Sáng ngày 2 và 3 (L02):** ba bộ của ngày 1 vẫn hiện nhưng bị khóa, bấm vào thì hiện "anh ấy bảo không thích mình mang như thế này". Chỉ chọn được `beatrice_modest`. Cửa ra khóa tới khi chọn xong.
- **Ban ngày ngày 2 và 3:** chỉ làm khung, một màn hình chuyển ngắn với chữ "[CHỜ K THIẾT KẾ]". Không viết nội dung.
- **Flashback 1 và 2 (L05):** nội dung trong `docs/story-bible.md`. Alice mặc `alice_diner`.
- **Cảnh uống rượu (L03):** người chơi là Kaine, ngồi ở marker `seat_kaine`; Kai (`kai_casual`) ngồi ở `seat_kai`.
- **Xong khi:** chơi liền từ sáng ngày 1 tới hết Chương 1, không phải quay về menu.
- **Không làm:** nội dung ban ngày ngày 2 và 3.
- **Còn thiếu:** ban ngày ngày 2 và 3 (K thiết kế). Lời của hai flashback và cảnh uống rượu là nháp, chờ K sửa

## Thứ tự chạy

Chốt ngày 01/01/2027. Thay cho thứ tự theo số của prompt.

| Bước | Việc | Ghi chú |
|---|---|---|
| 1 | Prompt 04: Alice, Kaine | Ba phần (a), (b), (c), dừng chờ K sau mỗi phần |
| 2 | Prompt 05 đợt A: Beatrice | Dùng lại khung của 04 |
| 3 | Task 1–4 ở trên | Vertical slice chạy được |
| 4 | Prompt 06: L06, L18, L10, L13 | |
| 5 | Prompt 08: L15, L17, L14, L16 | L05 đã tách ra, làm ở C6 |
| 6 | Kính trong suốt trong `ps1_spatial.gdshader` | Làm một lần, trước prompt 10. L22, L24 cần, L07 dùng cho lan can |
| 7 | Prompt 10: L24, L25, L19, L21, L22 | |
| 8 | Prompt 07: L11 | |
| 9 | Prompt 09: L07 | |
| 10 | Prompt 05 đợt B, C, phần còn lại | Phần Chương 1 cần đã làm trước, ở C5 |
| 11 | Prompt 05 đợt D: NPC và đặt nhân vật vào cảnh | Cuối cùng, khi bố cục mọi cảnh đã ổn định |

Prompt 03 đã xong.

### Thứ tự cho phần còn lại của Chương 1
K duyệt ngày 02/01/2027. Chèn sau bước 3, trước bước 4 của bảng trên. Nhân vật và L05 làm ở đây thì không làm lại sau. Các đợt 05B, 05C cần cho Chương 1 chạy trước L05 mới.

| Bước | Việc | Ghi chú |
|---|---|---|
| C1 | Lưu mốc ngày 1, commit theo nhóm | Chỉ commit khi K gõ "commit nhóm <tên>". Không push |
| C2 | K chốt nội dung ngày 2, 3 | Chưa chốt thì giữ màn hình "[CHỜ K THIẾT KẾ]" |
| C3 | Mạch nhiều ngày: `StoryFlow` chạy ngày 1–3, gọi thật `save_game()`, `load_game()` và `current_day`, hệ quả của lựa chọn `ch1_day1_anger` | Xong. Lựa chọn đã lưu và đổi một câu độc thoại sáng ngày 2; hệ quả thật K thiết kế sau |
| C4 | Ngày 2 và 3: sáng ở L02 (khóa 3 bộ đồ), ban ngày là màn hình giữ chỗ | Xong |
| C5 | Nhân vật: `alice_diner` và `kai_casual` (05B), `father` và `mother` hai bản (05C), rồi `beatrice_young` (05A) | `alice_diner`, `father`, `mother` cần trước flashback 1; `beatrice_young` trước flashback 2; `kai_casual` trước cảnh uống rượu. Đã dựng đủ 7 model (`char_cast.py`), chờ K duyệt |
| C6 | L05 mới (tách từ prompt 08). Dựng khung nhà và cầu thang trước, **dừng chờ K duyệt**, rồi mới đặt đồ | Spawn theo tên. Sửa `family_dinner.gd` theo bàn mới, chạy lại test chơi trọn ngày 1. Xong: K duyệt khung ngày 02/01/2027, đã đặt đồ vào `l05_parents_house`, test `test_stairs`. Đồ đạc chờ K xem |
| C7 | Flashback 1 | Xong, lời nháp: `scenes/ch1_b/flashback_1.tscn`, `ch1_flashback_1.json` |
| C8 | Flashback 2 | Làm thử động tác tát, đạp, ngã trước, K duyệt rồi mới ráp. Xong, lời nháp: K duyệt động tác ngày 02/01/2027; `scenes/ch1_b/flashback_2.tscn`, `ch1_flashback_2.json`, code động tác `scripts/core/blows.gd` |
| C9 | Cảnh uống rượu ở L03, góc nhìn Kaine | Xong, lời nháp: `scenes/ch1_b/kai_drinks.tscn`, `ch1_day3_drinks.json` |
| C10 | Chơi liền cả Chương 1, test, cập nhật kịch bản | Test tự động đạt. Chờ K chơi tay một lượt |

## Việc cần sửa

Cập nhật ngày 01/01/2027, sau khi thay đồ vật bằng `props_v2` (commit `ffa6599`). Sửa cảnh xong phải chụp ảnh kiểm tra.

| Việc | Nơi xảy ra | Prompt | Trạng thái |
|---|---|---|---|
| **Khe tường:** tường ghép từ nhiều hộp. Nay cả phòng là một lưới (`wall_shell` trong `build_beatrice_room.py`) | L02 | 03 | Xong |
| **Cửa mở được** | L05, L06, L13, L15, L22, L24. Đã có: L01, L02, L03 | 06, 08, 10 | Chưa làm |
| **Chuyển cảnh bằng cửa:** `to_scene` có rồi, chưa có tên spawn | L06, L18 (`door.gd`, `location_scene.gd`) | 06 | Chưa làm |
| **Biên map và đường kéo dài** | L10, L11, L14, L16, L18, L19, L21, L25 và sân L22. Đã có: L08 | 06, 07, 08, 10 | Chưa làm |
| **Hướng ghế:** sofa quay lưng về bàn, ghế quay lưng về giường | Sofa L15 (`locs_ch3.py:70`), ghế L24 (`locs_ch4.py:143`) | 08, 10 | Chưa làm |
| **Đồ còn dựng bằng `C.add_box`** | Ốp chân tường, nẹp chrome, sàn bếp L06; vũng nước L14, L16; kính L22 | 06, 08, 10 | Chưa làm |
| **Chiều cao cửa** hơn 2,1 m | 2,2 m: 3 cửa và 1 ô trống L06. 2,4 m: L16, sẽ bỏ khi dựng lại | 06, 08 | [chưa chốt: giữ hay hạ ở L06] |
| **Ambient riêng:** tự đặt, chưa nhân 0,7 | L02 (`scripts/ch1_b/beatrice_room.gd`), L04 (`scripts/shared/car_interior.gd`) | Không có | Chỉ ghi nhận |
| **Cảnh chính:** đã đổi sang menu (`scenes/location_menu.tscn`) | `project.godot` | Task 1–4, phase 1 | Xong |
| **Texture bẩn:** `wall_dirty` ngoài trời giữ theo `docs/ART-BIBLE.md`: L08 đã chốt giữ, cảnh khác tạm giữ, K quyết khi xem ảnh | L10, L11, L12, L16, L18, L19 | 06, 07, 08, 10 | L08 xong |

Đã xong: import texture (0 file bật mipmap, nén VRAM hoặc thiếu `compress_to=0`), bồn rửa và khung tranh L02, tường L01 dựng bằng `wall()`, đồ vật của 23 cảnh đổi sang `props_v2`.

### Nháy

Nguyên nhân chính đã sửa trong shader: độ sâu tính lại theo từng pixel, texture lấy mẫu 4×4. Số điểm nháy khi camera đi chậm, trung bình 24 cảnh: 2,7 xuống 1,1 trên 10.000 điểm ảnh. Camera đi nhanh: 51,1 xuống 25,5.

Các góc còn cao nhất khi đi chậm:

| Cảnh | Góc | Số đo (phần vạn) | Prompt |
|---|---|---|---|
| L04 | Cửa, radio, ghế phụ, gương | 5,9–8,2 | Không có |
| L13 | Tranh, quầy, tủ lạnh | 4,7–5,1 | 06 |
| L03 | Ảnh trên bảng ghim | 3,6 | Không có |
| L06 | Góc nhìn ngược | 3,5 | 06 |
| L24 | Rèm, góc nhìn ngược | 3,1–3,4 | 10 |

### Chồng lấn và lối đi

`tools/check_overlap.py` ngày 01/01/2027: 37 lỗi trong 21 cảnh. L02 và L04 có script riêng nên không quét được.

| Prompt | Cảnh | Số lỗi |
|---|---|---|
| 06 | L06 | 20, gồm cửa vách bếp bị ốp tường chặn, hai điểm bấm E ngoài tầm với |
| 06 | L10, L13 | 1 và 3 |
| 07 | L11 | 1 |
| 08 | L05, L14, L15, L16 | 1 mỗi cảnh |
| 08 | L17 | 3, trong đó dao trong tay là cố ý |
| 10 | L19 | 1, cổng đóng, cố ý |
| 10 | L21, L24 | 1 và 3 |
