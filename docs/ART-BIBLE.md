# Art bible

Quy ước hình ảnh của game. Claude đọc file này trước khi dựng model, cảnh, ánh sáng. Chỉ ghi điều đã chốt. Điều chưa chắc ghi ở "Câu hỏi mở". Chỗ code chưa theo đúng file này nằm ở mục "Việc cần sửa" trong `docs/SPEC.md`.

## Cảm giác chung

- Phong cách: PS1 low-poly mềm. Đồ vật bo cạnh, tường và sàn phẳng. Không làm kiểu hộp vuông Minecraft.
- Tham chiếu: Fears to Fathom, lấy phong cách hình ảnh PS1 low-poly.
- Không khí: horror tâm lý.
- Hộp thoại: tên người nói có màu riêng. Kai phải khác màu với Kaine vì hai tên dễ đọc nhầm. [chưa chốt: mã màu]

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

- Đồ vật dùng chung nằm ở `blender/scripts/furniture.py`, cảnh gọi qua `P.<tên>(...)`. Sửa một chỗ là mọi cảnh đổi theo sau khi dựng lại.
- Va chạm của đồ vật: `f.hit(...)`, là hộp vô hình (`-colonly`). Không dùng chính lưới của đồ mềm hoặc đồ mảnh làm va chạm.
- Bóng tiếp xúc: phần gần sàn và mặt úp xuống được tô tối bằng vertex color, shader PS1 nhân vào màu. Vật phát sáng, vật đặt trên bàn thì truyền `ao=False`.
- Chi tiết mảnh hơn khoảng 1 cm (dây, thanh) dễ mất nét ở 640×360. Dây dùng bán kính từ 1,2 cm.
- Khi xuất, các mảnh cùng vật liệu trong mỗi ô 6 m được gộp lại để giảm số lần vẽ.
- Ngân sách tam giác: không đặt. Số hiện có in ở dòng `BUILD:` khi dựng. Đo ngày 31/12/2026: nặng nhất là L01 khoảng 72.000, phần lớn cảnh dưới 45.000.

## Texture

- Cỡ: 128×128 (`SIZE` trong `common.py` và `build_beatrice_room.py`).
- Palette: [chưa chốt: số màu của texture]
- Nguồn texture ngoài đã dùng (ghi tên, link, license):
  - Chưa dùng. Script Blender sinh texture bằng numpy.

## Tỷ lệ và chiều cao

| Thứ | Giá trị |
|---|---|
| Cửa | Mặc định 2,1 × 0,9 m (`door` trong `props.py`). Cửa cao hơn 2,1 m: xem `docs/SPEC.md` |
| Trần, nhà ở | Căn hộ Kaine 3,4 m; phòng Beatrice 3,6 m; nhà bố mẹ 3,5 m; nhà kẻ bắt nạt 3,5 m |
| Trần, nơi công cộng | Văn phòng 4,0 m; diner 3,8 m; quán nhậu 4,2 m; cửa hàng 3,8 m; bệnh viện 3,5 m; buồng thăm giam 3,4 m; hành lang trại giam 3,8 m |
| Trần, nơi khác | Phòng gặp đầu lĩnh 3,6 m; ác mộng 5,0 m |
| Lối đi tối thiểu | 1,0 m |
| Mắt người chơi | 1,6 m |

K chủ động chọn các chiều cao trần này. Không hạ xuống 2,6–3,0 m.

## Ánh sáng

- Ánh sáng nền (ambient): nhân 0,7 ở mọi cảnh (`AMBIENT_SCALE` trong `scripts/core/location_scene.gd`).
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
- Góc chụp tối thiểu: 3 góc (từ spawn hoặc cửa vào, góc đối diện, từ trên xuống), theo skill `ps1-scene-qa`. Ảnh từ trên xuống: `blender/previews/<id>_top.png`, có sẵn sau khi dựng.

## Được phép và cấm

**Được:**
- Đồ lặt vặt tự nhiên: cốc, giấy, thùng rác, dây cáp.
- Máu và vũng nước.

**Cấm:**
- Vết loang, vết bẩn trên sàn và tường: K đã từ chối. Không gọi `grime`, `wall_stain`, `stain` trong `props.py`.
- Đồ vật kiểu hộp vuông Minecraft.

## Cảnh chuẩn

L03, căn hộ Kaine (`scenes/locations/l03_kaine_apartment.tscn`). Các cảnh khác so theo cảnh này, vì bố cục đã duyệt và cảnh dùng `props.py`.

Bố cục đã duyệt, không tự đổi:
- **L03 căn hộ Kaine:** phòng khách chung bếp và bàn ăn, phòng ngủ có cửa riêng, ban công, không có quầy đảo.
- **L01 văn phòng:** open-plan hiện đại; phòng họp kính sát vách nhà vệ sinh; nhà vệ sinh có 3 bồn rửa, gương và 4 buồng có cửa.
- **L06 quán ăn:** diner kiểu Mỹ, booth đỏ, quầy và ghế đẩu chrome, jukebox, neon.

## Lỗi đã mắc

- Ghế quay ngược khỏi bàn.
- Cửa bị vách che.
- Đồ vật chắn lối đi.
- Spawn nằm trong bàn.

## Câu hỏi mở

- [chưa chốt: số màu palette của texture]
- L02 và L04 đang tự đặt ambient, chưa nhân 0,7. Cần chụp ảnh kiểm tra khi áp dụng.
