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
- Content warning trên trang Itch.io.

## Ngoài phạm vi
- Open world.
- Cảnh đột nhập trường và vụ khủng bố trực tiếp. Vụ du thuyền chỉ xuất hiện qua bài báo trong phòng Kaine.
- Dựng các nơi chỉ kể bằng thoại hoặc màn hình đen (danh sách ở mục C của `docs/locations.md`).

## Hiện trạng
- Cả 23 bối cảnh đã có bản dựng đầu tiên: hình khối, ánh sáng, điểm tương tác.
- Chưa có: hoạt ảnh nhân vật, âm thanh, hội thoại, minigame, biến thể ngày/đêm/mưa.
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

Làm theo thứ tự. Task 1–4 là vertical slice Chương 1 ngày 1 (L02, L04, L08, L01).

### Task 1: Chọn trang phục (L02)
- **Yêu cầu:** Buổi sáng, Beatrice chọn trang phục ở tủ quần áo. Lựa chọn lưu bằng `GameState.record_choice`.
- **Xong khi:** nhấn E ở tủ, chọn được một bộ, và lựa chọn có trong `GameState.choices`. Chạy headless không có dòng `ERROR`.
- **Không làm:** trang phục cho ngày 2 và 3.
- **Còn thiếu:** [chưa chốt: danh sách trang phục và ảnh hưởng của từng bộ]

### Task 2: Hội thoại
- **Yêu cầu:** Đọc hội thoại và lựa chọn từ JSON UTF-8 trong `data/dialogue/`, code đặt trong `scripts/dialogue/`.
- **Xong khi:** một đoạn thoại tiếng Việt hiện đúng dấu, đi hết được, và một lựa chọn được lưu vào `GameState`.
- **Không làm:** hội thoại của các chương khác.
- **Còn thiếu:** [chưa chốt: lời thoại Chương 1 ngày 1]

### Task 3: Xe và Alice (L04, L08)
- **Yêu cầu:** Ác mộng khi Beatrice lái xe, rồi cảnh đón Alice ở lề đường và nói chuyện trên xe, theo Chương 1 ngày 1 trong story bible.
- **Xong khi:** chơi liền từ L04 sang L08 và lên xe nói chuyện với Alice, không phải quay về menu.
- **Không làm:** nhà của Alice, flashback tối ngày 2 và 3.

### Task 4: Minigame văn phòng (L01)
- **Yêu cầu:** Minigame bắt đầu từ máy tính ở L01, code đặt trong `scripts/minigames/`.
- **Xong khi:** bắt đầu, hoàn thành và thoát được minigame, người chơi đi lại được sau khi thoát.
- **Không làm:** bản khó hơn của Chương 2.
- **Còn thiếu:** [chưa chốt: nội dung minigame và vị trí cảnh văn phòng trong Chương 1 ngày 1]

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

## Thứ tự chạy

Chốt ngày 01/01/2027. Thay cho thứ tự theo số của prompt.

| Bước | Việc | Ghi chú |
|---|---|---|
| 1 | Prompt 04: Alice, Kaine | Ba phần (a), (b), (c), dừng chờ K sau mỗi phần |
| 2 | Prompt 05 đợt A: Beatrice | Dùng lại khung của 04 |
| 3 | Task 1–4 ở trên | Vertical slice chạy được |
| 4 | Prompt 06: L06, L18, L10, L13 | |
| 5 | Prompt 08: L15, L17, L14, L16, rồi L05 | L05 làm cuối trong prompt này |
| 6 | Kính trong suốt trong `ps1_spatial.gdshader` | Làm một lần, trước prompt 10. L22, L24 cần, L07 dùng cho lan can |
| 7 | Prompt 10: L24, L25, L19, L21, L22 | |
| 8 | Prompt 07: L11 | |
| 9 | Prompt 09: L07 | |
| 10 | Prompt 05 đợt B, C | |
| 11 | Prompt 05 đợt D: NPC và đặt nhân vật vào cảnh | Cuối cùng, khi bố cục mọi cảnh đã ổn định |

Prompt 03 đã xong, trừ khe tường và cửa L02 (bảng "Việc cần sửa").

## Việc cần sửa

Cập nhật ngày 01/01/2027, sau khi thay đồ vật bằng `props_v2` (commit `ffa6599`). Sửa cảnh xong phải chụp ảnh kiểm tra.

| Việc | Nơi xảy ra | Prompt | Trạng thái |
|---|---|---|---|
| **Khe tường:** tường ghép từ nhiều hộp, chưa dùng `wall()` | L02 (`build_beatrice_room.py`) | 03 | Chưa làm |
| **Cửa mở được** | L02, L05, L06, L13, L15, L22, L24. Đã có: L01, L03 | 03 (L02), 06, 08, 10 | Chưa làm |
| **Chuyển cảnh bằng cửa:** `to_scene` có rồi, chưa có tên spawn | L06, L18 (`door.gd`, `location_scene.gd`) | 06 | Chưa làm |
| **Biên map và đường kéo dài** | L10, L11, L14, L16, L18, L19, L21, L25 và sân L22. Đã có: L08 | 06, 07, 08, 10 | Chưa làm |
| **Hướng ghế:** sofa quay lưng về bàn, ghế quay lưng về giường | Sofa L15 (`locs_ch3.py:70`), ghế L24 (`locs_ch4.py:143`) | 08, 10 | Chưa làm |
| **Đồ còn dựng bằng `C.add_box`** | Ốp chân tường, nẹp chrome, sàn bếp L06; vũng nước L14, L16; kính L22 | 06, 08, 10 | Chưa làm |
| **Chiều cao cửa** hơn 2,1 m | 2,2 m: 3 cửa và 1 ô trống L06. 2,4 m: L16, sẽ bỏ khi dựng lại | 06, 08 | [chưa chốt: giữ hay hạ ở L06] |
| **Ambient riêng:** tự đặt, chưa nhân 0,7 | L02 (`scripts/ch1_b/beatrice_room.gd`), L04 (`scripts/shared/car_interior.gd`) | Không có | Chỉ ghi nhận |
| **Cảnh chính:** đang là `scenes/ch1_b/beatrice_room.tscn`, quyết định là menu | `project.godot` | Không có. K tự xử lý | Chỉ ghi nhận |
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
