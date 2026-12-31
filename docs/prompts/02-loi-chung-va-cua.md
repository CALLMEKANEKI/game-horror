# 02. Lỗi chung và cửa mở được

Theo `docs/prompts/QUY-TAC.md`. Làm mục "Lỗi chung mọi cảnh" (E1–E6), "Cửa dùng chung" và "Đường phố bán mở" trong `docs/CANH-DOT-2.md`, ở mức **hàm dùng chung**. Chưa sửa bố cục từng cảnh.

1. Tái hiện E1 trước: quay 30 khung hình khi camera đi ngang TV ở L03, xem khung nào nhòe. Giữ lại để so sau khi sửa.
2. Sửa E1–E3 tại `furniture.py`, `props.py`.
3. Viết `tools/check_overlap.py` (E4), chạy trên mọi cảnh. Ghi kết quả vào `blender/previews/overlap_truoc.txt`. Chưa cần sửa hết, các prompt sau sẽ dùng.
4. Làm cửa dùng chung: hàm trong `props.py`, scene và script Godot, đọc cấu hình từ JSON. Lưu ý `merge_static` không được gộp cánh cửa.
5. Viết hàm `boundary()` (tường vô hình) và `street_extend()` (đường kéo dài).
6. Gắn thử: cửa phòng ngủ L03, cửa nhà vệ sinh L01, biên và đường kéo dài ở L08. Dựng lại **tất cả** cảnh để không cảnh nào hỏng.
7. Tắt mipmap (`mipmaps/generate=false`), bỏ nén VRAM (`compress/mode=0`) và đặt `detect_3d/compress_to=0` cho mọi `.png.import` trong `assets/`. Đo lại trước và sau khi sửa. Số đo ngày 31/12/2026: 987 file, trong đó 469 bật mipmap, 351 nén VRAM, 636 chưa đặt `compress_to=0`. Sửa xong chạy `& "C:\Tools\Godot\godot_console.exe" --headless --path . --import`, rồi báo số trước và sau.
8. Sửa chú thích "vertex lighting" ở `scripts/core/ps1_material.gd:4` thành tính ánh sáng theo pixel.

**Xong khi:** TV, tranh không nhòe trong chuỗi 30 khung; cửa mở, đóng, khóa đúng, người chơi đi qua được và không kẹt khi đứng sát cửa; chạy hết tốc độ vào biên L08 không rơi; mọi cảnh mở không lỗi; sau khi import lại, cả ba số ở mục 7 bằng 0.
