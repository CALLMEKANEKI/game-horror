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
Việc của từng cảnh: `docs/CANH-DOT-2.md`. Thứ tự làm: `docs/prompts/01` đến `10`, quy tắc chung ở `docs/prompts/QUY-TAC.md`.
- Bạn cảnh sát của Kaine tên là Kai.
- L09 đã bỏ. Mọi cảnh uống rượu giữa Kaine và Kai diễn ra ở nhà Kaine (L03).
- L23 đã gộp vào L22 "Đồn cảnh sát". Các cảnh khác giữ nguyên số.
- Gia đình kẻ bắt nạt gồm 3 người, tính cả kẻ bắt nạt.
- Sinh đường ngẫu nhiên chỉ dùng cho L11. L10 là cảnh lái xe, tuyến cố định.
- Tên cửa hàng, trường, đồn trong game đều hư cấu.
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

## Việc cần sửa

Đo ngày 31/12/2026, cập nhật sau prompt 02 (01/01/2027). Sửa cảnh xong phải chụp ảnh kiểm tra.

| Việc | Nơi xảy ra | Prompt đề xuất | Trạng thái |
|---|---|---|---|
| **Import texture:** kit yêu cầu tắt mipmap và đặt `detect_3d/compress_to=0`. Trong 987 file `.png.import`: 469 bật mipmap, 351 nén VRAM, 636 chưa đặt `compress_to=0`. Nay cả ba về 0. Import thêm asset thì chạy lại `tools/fix_texture_import.ps1` | `assets/models/`, `assets/textures/` | 02 | Xong |
| **Chú thích sai:** ghi "vertex lighting", shader tính theo pixel | `scripts/core/ps1_material.gd:4` | 02 | Xong |
| **Ambient riêng:** tự đặt, chưa nhân 0,7 | L02 (`scripts/ch1_b/beatrice_room.gd`), L04 (`scripts/shared/car_interior.gd`) | Không có. L04 giữ nguyên | Chỉ ghi nhận |
| **Đồ vật còn dựng bằng `C.add_box`:** kệ TV L03 không còn, đã là `P.media_unit` | Kệ sách treo tường L03, vách và cửa buồng vệ sinh L01, bếp nướng L06 | 03 (L01, L03), 06 (L06) | Chỉ ghi nhận |
| **Cảnh chính:** đang là `scenes/ch1_b/beatrice_room.tscn`, quyết định là menu | `project.godot` | Không có. K tự xử lý | Chỉ ghi nhận |
| **Texture bẩn:** `wall_dirty` trên tường ngoài trời. Tạm giữ, K quyết khi xem ảnh từng cảnh | L08, L10, L11, L12, L16, L18, L19 | 03 (L08), 06 (L10, L18), 07 (L11), 08 (L16), 10 (L19); L12 không có | [chưa chốt] |
| **Hướng ghế:** sofa quay lưng về bàn, ghế quay lưng về giường | Sofa L15 (`locs_ch3.py:70`), ghế L24 (`locs_ch4.py:154`) | 08, 10 | Chưa làm |
| **Chiều cao cửa:** kit ghi khoảng 2,0–2,1 m. Có 4 cửa 2,2 m và 2 cửa 2,4 m | 2,2 m: nhà vệ sinh L01, 3 cửa L06. 2,4 m: cửa chính L01, L16 | 03, 06, 08 | [chưa chốt: giữ hay hạ] |

### Lỗi nháy (z-fighting) còn lại

Hai mặt nằm quá sát nhau, vertex snap làm chúng xuyên nhau. Phase 3 của prompt 02 mới sửa ở L01 và L03.

| Món | Cảnh | Khe | Prompt đề xuất |
|---|---|---|---|
| Thảm trên sàn: khai `inlays` cho `P.room` | L05, L15 | 15,5 mm | 08 |
| Sàn bếp: khai `inlays` | L06 | 20 mm | 06 |
| Sàn và trần nhà vệ sinh: sàn khai `inlays` | L06 | 0 mm | 06 |
| Menu, dải neon, máy hát | L06 | 6–20 mm | 06 |
| Mặt tiền cửa hàng | L07 | 0–10 mm | 09 |
| Vạch kẻ đường (đoạn kéo dài của L08 không bị) | L08, L18 | 20 mm | 03 (L08), 06 (L18) |
| Vũng nước | L08, L14, L16 | 0–12 mm | 03 (L08), 08 (L14, L16) |
| Nắp cống rãnh, biển báo | L08 | 4–16 mm | 03 |
| Lưới tản nhiệt, đèn, bánh xe ô tô | L08, L13 | 0,8–15 mm | 03 (L08), 06 (L13) |
| Màn hình theo dõi | L24 | 20 mm | 10 |
| Giấy trên sàn, trên bàn. Đã thử nâng 1 cm ở L03, không hết | L01, L03, L05, L06, L08 | 3 mm | 03 (L01, L03, L08), 06 (L06), 08 (L05) |
| Poster, TV, bếp, tủ lạnh, chậu rửa, màn hình máy tính: hàm dùng chung đã sửa, chỉ cần dựng lại cảnh | L05, L06, L13, L15 | – | 06 (L06, L13), 08 (L05, L15) |

### Lỗi khác đã biết

| Lỗi | Cảnh | Prompt đề xuất |
|---|---|---|
| Vách kính phòng họp lòi thành sọc xanh trong nhà vệ sinh | L01 | 03 |
| Gạch tường lấn qua khung cửa nhà vệ sinh, bên bản lề. Kiểm lại sau khi dựng bằng `wall()` mới | L01 | 03 |
| Ghế ăn đâm xuyên tường phòng ngủ | L03 | 03 |
| Chưa quét lỗi nháy và chồng lấn, vì có script riêng, `check_overlap.py` không đọc được | L02, L04 | 03 (L02). L04 giữ nguyên |
| `check_overlap.py` còn 56 lỗi (trước prompt 02: 62) | 03: 11 lỗi (L01, L03, L08). 06: 28 (L06, L10, L13). 07: 1 (L11). 08: 11 (L05, L14, L15, L16, L17). 10: 5 (L19, L21, L24) | Theo cột bên |

### Dựng lại bằng `wall()` mới

Cảnh nào dựng lại bằng `wall()` mới ở prompt nào: 02: L03, L12, L20 (xong); 03: L01; 06: L06, L13; 08: L05, L14, L15, L16, L17; 09: L07; 10: L19, L22, L24.

- L08, L10, L11, L18, L21, L25 không dùng `wall()`, nên không có lỗi nứt tường.
- L02 có script riêng, chạy prompt 03 không tự nhận `wall()` mới. L04 giữ nguyên.
