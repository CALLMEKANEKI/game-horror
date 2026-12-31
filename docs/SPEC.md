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
Việc của từng cảnh: `docs/CANH-DOT-2.md`.
- Bạn cảnh sát của Kaine tên là Kai.
- L09 đã bỏ. Mọi cảnh uống rượu giữa Kaine và Kai diễn ra ở nhà Kaine (L03).
- L23 đã gộp vào L22 "Đồn cảnh sát". Các cảnh khác giữ nguyên số.
- Gia đình kẻ bắt nạt gồm 3 người, tính cả kẻ bắt nạt.
- Sinh đường ngẫu nhiên chỉ dùng cho L11. L10 là cảnh lái xe, tuyến cố định.
- Tên cửa hàng, trường, đồn trong game đều hư cấu.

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
- **Xong khi:** mỗi biến thể có ảnh chụp đủ 3 góc theo `docs/ART-BIBLE.md` và không có dòng `ERROR`.
- **Không làm:** dựng lại hình khối. Phân biệt bằng ánh sáng và màu.
- **Còn thiếu:** [chưa chốt: thứ tự các biến thể]

## Việc cần sửa

Ghi nhận ngày 31/12/2026, chưa sửa code. Sửa cảnh xong phải chụp ảnh kiểm tra.

- [ ] **Ambient:** hệ số 0,7 chỉ có trong `scripts/core/location_scene.gd`. L02 (`scripts/ch1_b/beatrice_room.gd`) và L04 (`scripts/shared/car_interior.gd`) tự đặt ambient, chưa nhân 0,7. Cần kiểm tra bằng ảnh khi áp dụng.
- [x] **Bo cạnh:** đã thay bằng bộ đồ vật mới trong `furniture.py` (31/12/2026). Còn vài hộp viết thẳng trong cảnh: vách và cửa buồng vệ sinh L01, bếp nướng L06.
- [ ] **Texture bẩn:** không cảnh nào gọi `grime`, `stain`, `wall_stain`, nhưng `wall_dirty` vẫn dùng cho tường ngoài trời ở 7 cảnh: L08, L10, L11, L12, L16, L18, L19. [chưa chốt: giữ hay thay]
- [ ] **Hướng ghế:** sofa L15 quay lưng về bàn (`locs_ch3.py:70`); ghế L24 quay lưng về giường (`locs_ch4.py:154`).
- [ ] **Import texture:** kit yêu cầu tắt mipmap và đặt `detect_3d/compress_to=0`. Trong 889 file `.png.import`, 427 file bật mipmap và 376 file nén VRAM.
- [ ] **Chiều cao cửa:** kit ghi khoảng 2,0–2,1 m. Có 4 cửa 2,2 m (nhà vệ sinh L01, 3 cửa ở L06) và 2 cửa 2,4 m (cửa chính L01, L16). [chưa chốt: giữ hay hạ]
