# Quy tắc chung cho mọi prompt trong thư mục này

**Đọc trước:** `CLAUDE.md`, `docs/ART-BIBLE.md`, `docs/CANH-DOT-2.md`. Prompt nhân vật đọc thêm `docs/NHAN-VAT.md`. Mở xem ảnh trong `docs/ref/` của đúng phần đang làm, không chỉ đọc tên file.

**Skill:** nạp `ps1-modeling`, `ps1-scene-qa`, `godot-3d-ps1`, `godot-patterns` (plugin kit-game) khi làm phần tương ứng. Không thấy skill thì báo, rồi làm tiếp theo ART-BIBLE.

**Cách dựng:**
- Dùng lại `shapes.py`, `furniture.py`, `props.py`, `common.py`. Hình mới viết thành hàm trong các file này, không chép vào từng cảnh.
- Art style đồ vật đã duyệt. Không đổi hình đồ vật ngoài những gì spec ghi.
- Không tải model, texture hay ảnh từ mạng vào repo.
- Bề mặt lớn không được là một màu phẳng.

**Kiểm tra trước khi báo xong:**
1. Dựng lại cảnh đã sửa, chạy `--headless --import`, không có lỗi.
2. `tools/check_overlap.py <id>` sạch (có từ prompt 02).
3. Chụp trong Godot bằng `--write-movie`, ít nhất 4 góc mỗi cảnh: từ spawn, từ góc đối diện, và cận cảnh chỗ vừa sửa. **Mở ảnh ra xem**, so với mặt bằng và ảnh tham chiếu, sửa rồi chụp lại.
4. Gộp ảnh vào `blender/previews/review_<prompt>.png` để K duyệt.

**Dừng và hỏi K khi:**
- Spec mâu thuẫn với cốt truyện hoặc với chính nó.
- Một lệnh lỗi hai lần cùng nguyên nhân.
- Cần xóa thứ không có trong prompt.

**Không** tự commit, không push, không làm sang prompt kế tiếp.

**Báo cáo cuối, ngắn gọn:** đã làm gì theo từng cảnh · đường dẫn ảnh review · chỗ làm khác spec và lý do · phần chưa làm được · các bước K tự kiểm tra trong game kèm kết quả mong đợi.
