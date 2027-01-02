# Art bible

Quy ước hình ảnh của game. Claude đọc file này trước khi dựng model, cảnh, ánh sáng. Chỉ ghi điều đã chốt. Điều chưa chắc ghi ở "Câu hỏi mở". Chỗ code chưa theo đúng file này nằm ở mục "Việc cần sửa" trong `docs/SPEC.md`.

## Cảm giác chung

- Phong cách: PS1 low-poly. Đồ vật theo `docs/STYLE-OVERHAUL.md`: cạnh sắc, vát chọn lọc, mòn có chủ đích. Tường và sàn: hình khối phẳng, không lồi lõm; texture có biến thiên nhẹ (vân gỗ, hạt sơn, đường ron), không một màu trơn, không mảng loang ngẫu nhiên. Không làm kiểu hộp vuông Minecraft.
- Tham chiếu: Fears to Fathom, lấy phong cách hình ảnh PS1 low-poly.
- Không khí: horror tâm lý.
- Hộp thoại: tên người nói có màu riêng. Kai phải khác màu với Kaine vì hai tên dễ đọc nhầm. Mã màu (chốt 02/01/2027): Beatrice `#E8A0B4`, Kaine `#8FB8DE`, Alice `#E05A4E`, Kai `#E6C35C`, người khác xám. Tên luôn viết ra bằng chữ, màu chỉ để hỗ trợ.

## Độ phân giải và hậu kỳ

| Mục | Giá trị |
|---|---|
| Độ phân giải nội bộ | 640×360, stretch mode `viewport` |
| Cỡ cửa sổ | 1280×720 |
| Số mức màu | `color_levels = 32`: mỗi kênh màu làm tròn theo bước 1/32. Đây không phải palette 32 màu |
| Dither, grain, vignette | Bayer 4×4 `0.04`, grain `0.04` (cộng sau khi giảm màu), vignette `0.45` |
| Vertex snap | `snap_resolution = 160`, số càng thấp rung càng mạnh |
| Shading | Tính theo pixel, không phải vertex lighting. Chưa có affine warping |
| Lọc texture | nearest |

Nguồn: `project.godot`, `shaders/ps1_post.gdshader`, `shaders/ps1_spatial.gdshader`.

## Hình khối

- **Chọn cách dựng theo cách vật thật được làm ra**, không ghép hộp rồi bo cạnh. Công cụ ở `blender/scripts/shapes.py`, gọi qua `f.add(...)`:

| Hàm | Dùng cho |
|---|---|
| `lathe` | Đồ tròn xoay: cốc, đèn, chai, thùng phuy, chân đế |
| `tube` | Chân ghế, tay nắm, cành cây, ống, dây |
| `cushion`, `pillow` | Đồ mềm: đệm sofa, nệm, gối, mặt ghế |
| `sheet` | Vải và tấm cong mỏng: chăn, rèm, lưng ghế, lá |
| `prism` | Vật có dáng nhìn ngang đặc trưng: tay sofa, táp lô, thùng rác lớn |
| `loft` | Thân có tiết diện thay đổi: người, xe, bồn cầu |
| `box`, `f.box` | Chỉ cho thứ thật sự là hộp: tường, ván kệ, khung cửa |

- Đồ vật dùng chung nằm ở `blender/scripts/props_v2.py` (các nhóm đồ tách ra file `v2_*.py`). Cảnh khai `v2=True` rồi gọi qua `P.<tên>(...)`. Sửa một chỗ là mọi cảnh đổi theo sau khi dựng lại. `furniture.py` là bản cũ, chỉ còn dùng cho phần nền và hình người tạm `person()`.
- Va chạm của đồ vật: `f.hit(...)`, là hộp vô hình (`-colonly`). Không dùng chính lưới của đồ mềm hoặc đồ mảnh làm va chạm.
- Bóng tiếp xúc: phần gần sàn và mặt úp xuống được tô tối bằng vertex color, shader PS1 nhân vào màu. Vật phát sáng, vật đặt trên bàn thì truyền `ao=False`.
- Chi tiết mảnh hơn khoảng 1 cm (dây, thanh) dễ mất nét ở 640×360. Dây dùng bán kính từ 1,2 cm.
- Khi xuất, các mảnh cùng vật liệu trong mỗi ô 6 m được gộp lại để giảm số lần vẽ.
- Ngân sách tam giác của cảnh: không đặt. Cảnh nào vượt L01 (72.172) thì báo K. Nhân vật có ngân sách riêng trong `docs/NHAN-VAT.md`.
- Số hiện có, đếm từ GLB ngày 31/12/2026, không tính hộp va chạm:

| Cảnh | Tam giác | Cảnh | Tam giác | Cảnh | Tam giác |
|---|---|---|---|---|---|
| L01 | 72.172 | L10 | 48.204 | L18 | 8.240 |
| L02 | 12.252 | L11 | 53.388 | L19 | 6.988 |
| L03 | 29.940 | L12 | 8.684 | L20 | 3.600 |
| L04 | 8.648 | L13 | 19.844 | L21 | 15.084 |
| L05 | 7.952 | L14 | 17.640 | L22 | 5.808 |
| L06 | 45.356 | L15 | 12.220 | L24 | 6.064 |
| L07 | 25.330 | L16 | 14.788 | L25 | 44.568 |
| L08 | 30.904 | L17 | 4.316 | | |

L02 và L03 đo lại ngày 02/01/2027, sau khi dời phòng tắm vào trong căn hộ. L05 đo lại cùng ngày, sau khi xếp 5 ghế quanh bàn ăn (số cũ 17.300 đã lỗi thời).

## Texture

- Cỡ: 128×128 (`SIZE` trong `common.py` và `build_beatrice_room.py`).
- Palette: [chưa chốt: số màu của texture]
- Nguồn texture ngoài đã dùng (ghi tên, link, license):
  - Chưa dùng. Script Blender sinh texture bằng numpy.

## Tỷ lệ và chiều cao

| Thứ | Giá trị |
|---|---|
| Cửa | Mặc định 2,1 × 0,9 m (`door` trong `props.py`). Cửa cao hơn 2,1 m: xem `docs/SPEC.md` |
| Trần, nhà ở | Căn hộ Kaine 3,4 m; phòng Beatrice 3,6 m; nhà bố mẹ (L05) 2 tầng, 3,5 m mỗi tầng; căn hộ kẻ bắt nạt (L15) 2,5 m, ngoại lệ có chủ ý: chung cư giá rẻ |
| Trần, nơi công cộng | Văn phòng 4,0 m; diner 3,8 m; cửa hàng tiện lợi 3,8 m; bệnh viện 3,5 m; đồn cảnh sát (L22, phòng thăm hai nửa ngăn bằng kính trong suốt) 3,4 m; trung tâm thương mại (L07): tầng 2 cao 5 m, mái [chưa chốt] |
| Trần, nơi khác | Phòng gặp đầu lĩnh 3,6 m; hành lang ác mộng (L17) [chưa chốt] |
| Lối đi tối thiểu | 1,0 m, riêng ô cửa 0,9 m |
| Mắt người chơi | 1,6 m |

K chủ động chọn các chiều cao trần này. Không hạ xuống 2,6–3,0 m, trừ L15. Nguồn: `docs/CANH-DOT-2.md` (L05, L15), `docs/prompts/09-trung-tam-thuong-mai.md` (L07), còn lại theo code. Code của L05, L07, L15 chưa theo bản mới, chờ prompt 08 và 09.

## Ánh sáng

- Ánh sáng nền (ambient): nhân 0,7 ở mọi cảnh (`AMBIENT_SCALE` trong `scripts/core/location_scene.gd`). Ngoại lệ: L02 và L04 đang tự đặt ambient, chưa nhân 0,7.
- Muốn tối hơn thì chỉnh đèn, không tăng ambient.
- Nguồn sáng chính trong cảnh: đèn và cửa sổ phải đọc ra được là nguồn sáng.

## Quy ước tọa độ và hướng

- Đơn vị mét. Blender Z lên, Godot Y lên: Blender (x, y, z) thành Godot (x, z, -y).
- Trong `props.py`: bắc = +Y, nam = -Y, đông = +X, tây = -X.
- Hướng "mặt trước" của đồ vật: -Y cục bộ khi `yaw = 0`. `yaw` dương quay ngược chiều kim đồng hồ khi nhìn từ trên xuống.
- Ghế quanh bàn quay mặt về phía bàn:

| Ghế nằm phía nào của bàn | `yaw` |
|---|---|
| +Y | 0 |
| -Y | 180 |
| -X | 90 |
| +X | -90 |

- `spawn_yaw`: 0 nhìn về +Y của Blender, số dương quay trái.
- Tên node đặc biệt:
  - Hậu tố `-col`: Godot tự tạo va chạm trimesh tĩnh.
  - `spawn_player`: điểm xuất hiện.
  - `light_*`: đèn. `interact_*`: điểm tương tác.
  - `cam_*`: vị trí camera của cảnh ngồi.
- Sau khi xuất model ngoài editor, chạy: `& "C:\Tools\Godot\godot_console.exe" --headless --path . --import`

## Quy trình kiểm tra

- Lệnh dựng một cảnh (tự import lại vào Godot): `powershell -File tools\build_locations.ps1 <id>`
- L02 và L04 có script riêng: `build_beatrice_room.py`, `build_car_interior.py`. Dựng xong phải tự chạy lệnh import ở trên.
- Lệnh chụp ảnh: `& "C:\Tools\Godot\godot_console.exe" --path . res://scenes/locations/<id>.tscn --resolution 960x540 --write-movie blender\previews\<ten>.png --fixed-fps 30 --quit-after 15 -- --yaw=<độ>`
- Không thêm `--headless` khi chụp. Cờ so sánh sau `--`: `--no-post`, `--no-ps1-mat`.
- Góc chụp tối thiểu: 4 góc (từ spawn hoặc cửa vào, góc đối diện, cận cảnh chỗ vừa sửa, từ trên xuống), theo `docs/prompts/QUY-TAC.md` và skill `ps1-scene-qa`. Ảnh từ trên xuống: `blender/previews/<id>_top.png`, có sẵn sau khi dựng.

## Được phép và cấm

Quyết định mới của K: cho phép mòn có chủ đích, bỏ bevel toàn cục. Áp dụng cho đồ vật làm mới; cảnh cũ giữ nguyên tới khi được dựng lại. Câu nào khác trong file này trái với mục này thì theo mục này. Chi tiết: `docs/STYLE-OVERHAUL.md`.

**Được:**
- Mòn có chủ đích, tức là có nguyên nhân rõ: rỉ ở mép kim loại, vệt nước chảy dọc tường, sơn bong ở mép và quanh tay nắm, bụi ở chân tường, dấu tay ở chỗ hay chạm.
- Vát chọn lọc ở cạnh nằm trên đường viền. Lệch, võng nhẹ, không đối xứng tuyệt đối.
- Đồ lặt vặt tự nhiên: cốc, giấy, thùng rác, dây cáp.
- Máu trên nhân vật và thi thể, vũng nước mưa. Đây là chi tiết kể chuyện.

**Cấm:**
- Mảng loang ngẫu nhiên làm vật trang trí, trên sàn, tường hay trong khung tranh. Không gọi `grime`, `wall_stain`, `stain` trong `props.py`.
- Bevel toàn cục, tức là bo mọi cạnh cùng một kiểu.
- Texture `wall_dirty` trong nhà. Ngoài trời: L08 đã chốt giữ; cảnh khác tạm giữ, K quyết khi xem ảnh từng cảnh.
- Đồ vật kiểu hộp vuông Minecraft.

## Cảnh chuẩn

L03, căn hộ Kaine (`scenes/locations/l03_kaine_apartment.tscn`). Các cảnh khác so theo cảnh này, vì bố cục đã duyệt và cảnh dùng `props.py`. Bản đang dựng là 10 × 7 m; bố cục mới dưới đây làm ở prompt 03.

Bố cục đã duyệt, không tự đổi:
- **L03 căn hộ Kaine:** 12 × 8 m, theo `docs/ref/mat-bang/L03_can-ho-Kaine.png`. Phòng khách thông bếp, không có bàn ăn, không có quầy đảo; phòng ngủ có cửa riêng; ban công. Phòng tắm kèm vệ sinh (thêm 02/01/2027, chưa có trong ảnh mặt bằng) nằm trong căn hộ, giữa bếp và lối vào, x 6,5–9,1, y 5,9–7,95, cửa ở vách nam. Bảng ghim báo ở tường tây phòng ngủ, marker `interact_board`. Hai chỗ ngồi quanh bàn thấp, marker `seat_kaine` và `seat_kai` (nguồn marker: `docs/prompts/03-canh-slice.md`).
- **L01 văn phòng:** open-plan hiện đại; phòng họp kính sát vách nhà vệ sinh; nhà vệ sinh có 3 bồn rửa, gương và 4 buồng có cửa. Đợt 2 thêm khu nghỉ, cửa kính phòng họp và đồ ở lối vào.
- **L06 quán ăn:** diner kiểu Mỹ, booth đỏ, quầy và ghế đẩu chrome, jukebox, neon. Đợt 2 thêm cửa nhà vệ sinh, cửa buồng; cửa sau dẫn sang L18.

## Lỗi đã mắc

- Ghế quay ngược khỏi bàn.
- Cửa bị vách che.
- Đồ vật chắn lối đi.
- Spawn nằm trong bàn.

## Câu hỏi mở

- [chưa chốt: số màu palette của texture]
- [chưa chốt: chiều cao mái L07 và trần hành lang L17]
- L02 và L04 đang tự đặt ambient, chưa nhân 0,7. Cần chụp ảnh kiểm tra khi áp dụng.
