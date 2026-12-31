# 04. Hai nhân vật mẫu: Alice và Kaine

Theo `docs/prompts/QUY-TAC.md` và `docs/NHAN-VAT.md`. Chỉ làm `alice_now` và `kaine_home` để chốt style. **Không làm nhân vật khác.**

1. Đọc hàm `person` trong `furniture.py` xem dùng lại được gì. Viết `blender/scripts/characters.py`:
   - Thân nam và thân nữ cơ sở, tham số: chiều cao, bề ngang, vai, bụng.
   - Một bộ xương dùng chung cho tất cả, đủ ngón cái và khối ngón tay để cầm đồ.
   - Đầu, tóc, trang phục là mô-đun riêng để đổi đồ mà giữ mặt.
   - Texture mặt vẽ bằng numpy: mắt, mày, miệng, bóng hốc mắt. Có chỗ gắn lớp phủ (máu, quầng thâm, má đỏ).
2. Hình khối: vai xuôi, tay chân thuôn, bàn tay có hình, nếp gấp vải ở khuỷu, gối, gấu quần. Không ghép hình hộp. Tóc là khối có lọn, không phải mũ bảo hiểm.
3. Hoạt ảnh: `idle`, `walk`, `sit`, `lie`. Kiểm tra vai, háng, gối không vỡ lưới.
4. Tạo `scenes/dev/character_viewer.tscn`: chọn nhân vật, hoạt ảnh, xoay; ánh sáng giống trong game.
5. Chụp mỗi nhân vật: trước, nghiêng 45°, ngang, sau, cận mặt, và một ảnh đứng trong L03. Đặt cạnh ảnh tham chiếu khi so.

**Xong khi:** nhìn ở khoảng cách 2 m trong L03 nhận ra ngay từng món đồ trong ảnh tham chiếu, và nhân vật cùng một thế giới với đồ vật. Dừng lại chờ K duyệt.
