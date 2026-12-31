# Art bible

Quy ước hình ảnh của game. Claude đọc file này trước khi dựng model, cảnh, ánh sáng. Chỉ ghi điều đã chốt. Điều chưa chắc ghi ở "Câu hỏi mở". Chỗ code chưa theo đúng file này nằm ở mục "Việc cần sửa" trong `docs/SPEC.md`.

## Cảm giác chung

- Phong cách: PS1 low-poly mềm. Đồ vật bo cạnh, tường và sàn phẳng. Không làm kiểu hộp vuông Minecraft.
- Tham chiếu: Fears to Fathom, lấy phong cách hình ảnh PS1 low-poly.
- Không khí: horror tâm lý.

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

- Bevel: `F.box` trong `props.py` tự bo khi cạnh nhỏ nhất từ 5 cm. Độ bo là số nhỏ hơn giữa 4,5 cm và 28% cạnh nhỏ nhất; 2 segment khi cạnh đó từ 15 cm, còn lại 1 segment. Khối mỏng hơn 5 cm không bo.
- `C.add_box` trong `common.py` không tự bo. Dùng nó cho đồ vật thì phải truyền `bevel`; tường, sàn, trần để phẳng.
- Vật mềm (sofa, giường, ghế bành): silhouette cong, mặt đệm phồng, bo nhiều đoạn, theo skill `ps1-modeling`. `sofa` và `bed` trong `props.py` đang bo 3 segment ở đệm.
- Ngân sách tam giác: không đặt, chỉ ghi số hiện có. Đo từ file GLB ngày 31/12/2026:

| Cảnh | Tam giác | Cảnh | Tam giác | Cảnh | Tam giác |
|---|---|---|---|---|---|
| L01 | 16.912 | L10 | 16.636 | L19 | 2.908 |
| L02 | 7.628 | L11 | 18.836 | L20 | 1.216 |
| L03 | 20.226 | L12 | 1.340 | L21 | 5.148 |
| L04 | 4.356 | L13 | 13.728 | L22 | 708 |
| L05 | 6.956 | L14 | 3.168 | L23 | 1.672 |
| L06 | 10.364 | L15 | 4.980 | L24 | 1.856 |
| L07 | 3.084 | L16 | 2.120 | L25 | 6.104 |
| L08 | 10.568 | L17 | 2.388 | | |
| L09 | 4.572 | L18 | 3.228 | | |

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
