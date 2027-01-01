# Quy tắc chung cho mọi prompt trong thư mục này

**Đọc trước:** `CLAUDE.md`, `docs/ART-BIBLE.md`, `docs/CANH-DOT-2.md`. Prompt nhân vật đọc thêm `docs/NHAN-VAT.md`. Mở xem ảnh trong `docs/ref/` của đúng phần đang làm, không chỉ đọc tên file.

**Skill:** nạp `ps1-modeling`, `ps1-scene-qa`, `godot-3d-ps1`, `godot-patterns` (plugin kit-game) khi làm phần tương ứng. Không thấy skill thì báo, rồi làm tiếp theo ART-BIBLE.

**Cách dựng:**
- Đọc `docs/STYLE-OVERHAUL.md` trước khi dựng. Chỗ nào khác ART-BIBLE về hình khối và texture thì theo STYLE-OVERHAUL.
- Đồ vật lấy từ `props_v2.py`, không dùng bản cũ trong `props.py` và `furniture.py`. Hai file cũ chỉ còn dùng cho phần nền: tường, sàn, đường, biên map, marker, hệ thống cửa.
- Thiếu món thì viết hàm mới trong file `v2_*.py` đúng nhóm, theo mục (e) của STYLE-OVERHAUL, và thêm vào `prop_gallery`. Không dựng tạm trong file cảnh.
- Cảnh đã duyệt: giữ nguyên vị trí và kích thước, chỉ thay đồ vật. Prompt nào yêu cầu đổi bố cục một cảnh thì làm theo prompt đó.
- Tường, cửa, biên map: được **gọi** `wall()`, `room()`, hàm cửa, `boundary()`, `street_extend()` trong file cảnh với tham số mới. Không sửa **code** của các hàm đó, của `door.gd` và của shader. Ngoại lệ duy nhất: thêm kính trong suốt vào shader, làm ngay trước prompt 10.
- Nhân vật (prompt 04, 05) theo STYLE-OVERHAUL về texture, độ mòn, vertex color và cách kiểm tra. Ngoại hình và số tam giác theo `docs/NHAN-VAT.md`.
- Không tải model, texture hay ảnh từ mạng vào repo.
- Bề mặt lớn không được là một màu phẳng.

**Kiểm tra trước khi báo xong:**
1. Dựng lại cảnh đã sửa, chạy `--headless --import`, không có lỗi.
2. `tools/check_overlap.py <id>` sạch (có từ prompt 02). L02 và L04 có script riêng nên công cụ này không quét, phải xem bằng ảnh.
3. Chụp trong Godot bằng `--write-movie`, ít nhất 4 góc mỗi cảnh: từ spawn, từ góc đối diện, và cận cảnh chỗ vừa sửa. **Mở ảnh ra xem**, so với mặt bằng và ảnh tham chiếu, sửa rồi chụp lại.
4. Gộp ảnh vào `blender/previews/review_<prompt>.png` để K duyệt.

**Dừng và hỏi K khi:**
- Spec mâu thuẫn với cốt truyện hoặc với chính nó.
- Một lệnh lỗi hai lần cùng nguyên nhân.
- Cần xóa thứ không có trong prompt.

**Không** tự commit, không push, không làm sang prompt kế tiếp.

**Báo cáo cuối, ngắn gọn:** đã làm gì theo từng cảnh · đường dẫn ảnh review · chỗ làm khác spec và lý do · phần chưa làm được · các bước K tự kiểm tra trong game kèm kết quả mong đợi.
