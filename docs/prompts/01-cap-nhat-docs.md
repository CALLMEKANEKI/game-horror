# 01. Cập nhật docs, chưa đụng model

Theo `docs/prompts/QUY-TAC.md`. Nhiệm vụ này không dựng cảnh nên bỏ qua phần chụp ảnh.

1. `git status` phải sạch, trừ các file mới trong `docs/`. Nếu không, dừng.
2. Thêm vào `.gitignore`: `/docs/ref/nhan-vat/` và `/docs/ref/canh/`. Kiểm tra bằng `git status --ignored`. `docs/ref/mat-bang/` được commit.
3. **Bạn cảnh sát của Kaine từ nay tên là Kai.** Tìm mọi cách gọi ("bạn cảnh sát", "người bạn làm cảnh sát", "anh bạn"…) trong `CLAUDE.md`, `docs/`, `data/`, `blender/scripts/` và đổi thành Kai. Đọc từng chỗ, không thay hàng loạt: không đổi `Kaine`, không đổi cảnh sát khác. Sửa dòng "Các nhân vật khác gọi danh từ chung" trong `CLAUDE.md`.
4. Ghi các mục trong "Quyết định đã chốt" của `docs/CANH-DOT-2.md` vào `story-bible.md`, `timeline.md`, `locations.md`, `SPEC.md`:
   - L09 bị bỏ, hai cảnh uống rượu (cuối Chương 1 ngày 3, Chương 3 ngày 5) chuyển sang L03.
   - L23 gộp vào L22 "Đồn cảnh sát".
   - **Giữ nguyên số của các cảnh khác**, không đánh số lại.
5. Xóa L09 và L23: hàm trong `locs_*.py`, JSON, `.tscn`, GLB cùng file `.import`, mục trong menu. Liệt kê file sẽ xóa trước khi xóa. Sau đó mở menu, không lỗi.
6. Thêm `docs/NHAN-VAT.md` và `docs/CANH-DOT-2.md` vào mục "Đọc trước khi làm" của `CLAUDE.md`.
7. Trong hội thoại, "Kai" và "Kaine" dễ đọc nhầm. Ghi vào `ART-BIBLE.md`: tên người nói trong hộp thoại có màu riêng, Kai khác màu với Kaine.

**Xong khi:** tìm "bạn cảnh sát" không còn kết quả chỉ Kai; tìm L09 và L23 chỉ còn dòng ghi "đã bỏ" hoặc "đã gộp"; menu chạy được. In bảng file và số chỗ đã đổi.
