# 04. Hai nhân vật mẫu: Alice và Kaine

Theo `docs/prompts/QUY-TAC.md`, `docs/NHAN-VAT.md` và `docs/STYLE-OVERHAUL.md`. Chỉ làm `alice_now` và `kaine_home` để chốt style. **Không làm nhân vật khác.**

Chia 3 phần: (a), (b), (c). **Hết mỗi phần thì dừng**, chờ K kiểm rồi mới sang phần sau.

## (a) Quy trình xương, hoạt ảnh và xuất GLB, trên thân mẫu

Chưa vẽ mặt, tóc, trang phục thật. Mục đích là chứng minh đường đi từ Blender sang Godot chạy được.

1. Xem hàm `person` trong `furniture.py` để lấy tỷ lệ cơ thể, không dùng lại lưới. Viết `blender/scripts/characters.py`:
   - Thân nam và thân nữ cơ sở, tham số: chiều cao, bề ngang, vai, bụng.
   - Một bộ xương dùng chung cho tất cả, đủ ngón cái và khối ngón tay để cầm đồ.
   - Đầu, tóc, trang phục là mô-đun riêng để đổi đồ mà giữ mặt.
2. Hoạt ảnh `walk` lặp liền mạch. Kiểm tra vai, háng, gối không vỡ lưới.
3. Hàm xuất GLB có xương, da và hoạt ảnh, viết riêng. Hàm xuất hiện có trong `common.py` chỉ dùng cho vật tĩnh. Không để `merge_static` gộp lưới của nhân vật.
4. Tạo `scenes/dev/character_viewer.tscn`: chọn nhân vật, hoạt ảnh, xoay; ánh sáng giống trong game.
5. Đo nháy khi thân mẫu đi bộ. Chụp trước, ngang, sau ở 4 thời điểm của bước đi.

**Xong khi:** GLB mở trong Godot có đủ xương và hoạt ảnh, thân mẫu đi bộ trong `character_viewer` không vỡ lưới, không có dòng `ERROR`, có số đo nháy. **Dừng chờ K kiểm.**

## (b) Alice (`alice_now`)

1. Hình khối: thân mềm vừa phải, vai xuôi, tay chân thuôn, bàn tay có hình. Nếp vải ở khuỷu, gối, gấu và giày có cạnh gãy rõ. Không ghép hình hộp. Tóc là khối có lọn, không phải mũ bảo hiểm.
2. Texture vẽ bằng numpy, tách một tờ cho mặt (mắt, mày, miệng, bóng hốc mắt) và một tờ cho trang phục. Mòn có nguyên nhân, tối nách, cổ, gấu váy bằng vertex color, theo `docs/NHAN-VAT.md`.
3. Lớp phủ bật/tắt: máu, quầng thâm, má đỏ, ướt.
4. Hoạt ảnh: `idle`, `walk`, `sit`, `lie`.
5. Chụp: trước, nghiêng 45°, ngang, sau, cận mặt, bóng đen, và một ảnh đứng trong L03. Đặt cạnh ảnh tham chiếu khi so. Đo nháy khi đi bộ.

**Dừng chờ K duyệt khuôn mặt.** Chưa duyệt thì không làm Kaine.

## (c) Kaine (`kaine_home`)

Như phần (b), dùng lại xương, hoạt ảnh và cách làm đã duyệt. Thêm một ảnh Alice và Kaine đứng cạnh nhau cùng tỷ lệ.

**Dừng chờ K duyệt khuôn mặt.**

**Cả prompt xong khi:** nhìn ở khoảng cách 2 m trong L03 nhận ra ngay từng món đồ trong ảnh tham chiếu, và nhân vật cùng một thế giới với đồ vật.
