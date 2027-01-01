# Đại tu phong cách model

Quy tắc cho mọi đồ vật làm mới trong `props_v2.py`. Trạng thái: **Đã duyệt**. Chỗ ghi [đề xuất] là ý của Claude, K chưa chốt.

Phạm vi: chỉ đổi texture và hình khối đồ vật. Không đụng hệ thống cửa (`door.gd`, marker `door_*`), `wall()` một lưới, biên map, bố cục đã duyệt.

Ảnh tham chiếu: `docs/ref/styles/` (10 ảnh, chỉ có trên máy K, không đưa lên repo). Ảnh hiện trạng: `blender/previews/p03/style_l03_*.png`, `style_l01_*.png`, chụp ngày 01/01/2027.

## Hai nhóm ảnh tham chiếu

| Nhóm | Ảnh | Đặc trưng |
|---|---|---|
| A. PS1 cổ | `2tydesn4bqmn5puedfqfs4-1920-80.jpg` (gọi tắt: `2tydesn`), `images.jpg`, `images (1).jpg`, `images (2).jpg`, `images (3).jpg` | Texture vỡ hạt, màu tím xám, sương dày, khối rất đơn giản |
| B. Retro hiện đại | `images (4).jpg`, `images (5).jpg`, `images (6).jpg`, `images (7).jpg`, `images (68).jpg` | Đèn vàng cam, texture như ảnh chụp, nhiều đồ nhỏ, khối vẫn đơn giản |

Ảnh nhóm B có lưới nhiều chi tiết hơn và độ phân giải cao hơn game của mình. Lấy ánh sáng, màu, cách bày đồ và độ mòn, không đuổi theo số chi tiết.

## (a) 10 đặc điểm nhận diện

| # | Đặc điểm | Thấy ở ảnh |
|---|---|---|
| 1 | Khối ít và cạnh gãy rõ. Bàn, tủ, khung cửa là vài mặt phẳng lớn, không bo tròn đều | `2tydesn` (bàn, tủ hồ sơ), `images (2)` (nhà kho, thùng) |
| 2 | Chi tiết vẽ trong texture, không dựng bằng lưới: nan gỗ chân tường, ô cửa, mái tôn | `2tydesn` (chân tường, cánh cửa), `images (2)` (mái tôn) |
| 3 | Mép đồ vật có vệt sáng hoặc sờn chạy dọc cạnh | `2tydesn` (mép mặt bàn, khung cửa đỏ) |
| 4 | Tường tối và bẩn dần về phía góc và chân tường, có vệt chảy dọc | `2tydesn`, `images (1)`, `images (2)` (tường bê tông) |
| 5 | Chất liệu nhận ra ngay vì có hạt và chênh sáng tối bên trong, không phải một màu | `images (6)` (sàn, tường), `images (68)` (tường, thùng giấy), `images (1)` (gạch) |
| 6 | Hoa văn lặp, tương phản mạnh làm mốc phối cảnh | `2tydesn`, `images (4)`, `images (7)` (sàn ca rô), `images (68)` (thảm) |
| 7 | Nền trầm và ngả một tông, chỉ 1–2 món có màu mạnh | `2tydesn` (khung cửa đỏ), `images (4)` (khay và áo đỏ), `images (7)` (máy bán nước, bình chữa cháy) |
| 8 | Ánh sáng có nguồn rõ và vùng rơi nhanh; ngoài trời, sương nuốt phần xa | Trong nhà: `images (4)`, `(6)`, `(7)`. Sương: `images`, `images (1)`, `(3)` |
| 9 | Đồ vật không thẳng hàng: ghế xoay lệch, mặt ghế nghiêng, thùng giấy bị kéo xiên, ga giường nhàu | `2tydesn` (ghế), `images (68)` (thùng, ga) |
| 10 | Lá và lưới rào là texture đục lỗ, viền răng cưa | `images` (rào, hàng cây), `images (3)` (tán cây) |

## (b) Vì sao model hiện tại trông như hoạt hình

### Số đo

| Chỉ số | Hiện tại | Ghi chú |
|---|---|---|
| Texture trong thư viện | 107 | |
| Độ tương phản trong texture (độ lệch chuẩn / độ sáng trung bình), trung vị | 0,047 | 56 trên 107 texture dưới 0,05, tức gần như một màu trơn |
| Một số texture chính | `wall_white` 0,02; `fabric_charcoal` 0,03; `metal` 0,03; `wood_dark`, `wood_oak` 0,04; `plastic_white` 0,01 | |
| Độ sáng trung bình của ảnh | Mình 0,22–0,34; tham chiếu 0,20–0,37 | **Không phải do quá sáng.** Không cần làm tối thêm toàn cục |
| Độ ngả ấm (đỏ / xanh dương) | L03 1,04–1,63; L01 0,85–1,07; nhóm A 0,91–1,01; nhóm B 1,42–2,38 | L03 nằm lưng chừng giữa hai nhóm |
| Khối hộp qua `C.add_box` có bevel | 205 trên 4.225 | Chưa tính `S.box` có vát, `cushion`, `prism`. Cảm giác bo tròn chủ yếu đến từ nhóm sau |
| Bề rộng ván sàn | 25 cm | Ván thật khoảng 9–18 cm |

Không so độ chi tiết bằng số giữa ảnh game và ảnh tham chiếu, vì dither của mình và nén JPEG của ảnh tham chiếu làm lệch kết quả.

### Lỗi cụ thể

| # | Lỗi | Ví dụ | Thiếu đặc điểm |
|---|---|---|---|
| 1 | Mỗi món một màu sạch, không sờn mép, không bẩn chỗ hay chạm | Sofa, kệ TV, tủ bếp, tủ lạnh | 3, 5 |
| 2 | Mép nào cũng bo mềm như nhau, kể cả gỗ ván và kim loại | Mặt bàn thấp, kệ TV, tủ đầu giường đều dùng `cushion` | 1 |
| 3 | Đối xứng tuyệt đối, hai bên giống hệt | Sofa: hai đệm, hai tay giống nhau. Cửa: 4 ô bằng nhau | 9 |
| 4 | Chi tiết nhỏ dựng bằng lưới nên vừa tốn tam giác vừa vẫn trơn | Cửa 1.312 tam giác, vì mỗi ô là một khối đệm | 2 |
| 5 | Vân gỗ là sóng đều, mọi món lặp cùng một đoạn texture vì UV chiếu theo trục | Tủ áo, kệ sách, kệ TV | 5 |
| 6 | Nẹp cửa, nẹp cửa sổ màu cam sáng, dày, tương phản mạnh với tường trắng | Cửa phòng ngủ, cửa sổ bếp | 7 |
| 7 | Tranh treo là mảng loang ngẫu nhiên | `poster_a`, `poster_c` ở L03 | 5 |
| 8 | Tường trắng trơn, có vệt ngang cách nhau 2 m vì texture đậm dần rồi lặp lại | L03, L01 | 4 |
| 9 | Cây là 11 lá giống nhau, trơn, xanh tươi | L03, L01 | 10 |
| 10 | Sách, lon, lọ là khối màu rực, mỗi khối một màu | Kệ sách L03 | 7 |

Lỗi 8 và bề rộng ván sàn thuộc tường và sàn, không phải đồ vật. Ghi lại để xử lý ở Giai đoạn 4, khi dựng lại từng cảnh.

## (c) Quy tắc mới

### Hình khối

- **Không bevel toàn cục.** Mặc định mọi cạnh sắc.
- **Vát chọn lọc:** chỉ cạnh nằm ở đường viền nhìn từ góc chơi và đủ lớn: mép trước mặt bàn, góc đệm. Một đoạn vát, rộng 1–3 cm. Ván, khung và kim loại mỏng hơn 5 cm: không vát.
- `cushion` và `pillow` chỉ dùng cho đồ mềm. Gỗ, kim loại, nhựa dùng `box`, `prism`, `loft` cạnh sắc.
- **Lệch có kiểm soát:** mỗi món có ít nhất một chỗ không đối xứng. Mức cho phép:

| Loại | Biến dạng |
|---|---|
| Đệm | Lõm 2–4 cm ở chỗ hay ngồi, hai đệm lõm khác nhau |
| Ván dài trên 1 m | Võng 0,5–1,5 cm ở giữa |
| Lưng ghế, chụp đèn, cánh tủ | Nghiêng hoặc lệch 1–3 độ |
| Chân bàn ghế | Loe không đều, lệch tới 1 cm |

- Biến dạng dùng seed cố định. Mặt để đồ không nghiêng quá 1 độ, để đồ đặt trên không lơ lửng.
- Kích thước bao và vị trí va chạm giữ như bản cũ, sai tối đa 2 cm, để bố cục không đổi.
- Chi tiết nhỏ hơn 2 cm: vẽ vào texture.
- Không dán tấm mỏng lên mặt khác, vì sẽ nháy. Hai chất liệu trên một mặt thì cắt lưới, dùng chung đỉnh (`S.inlay`).

### Texture

- 128×128, lọc nearest, không mipmap.
- **Mỗi nhóm vật liệu một tờ chia vùng:** mặt sạch, dải mép sờn, dải chân bẩn, chi tiết riêng (ô cửa, ngăn kéo). UV đặt theo vùng, không chiếu theo trục cho mặt lớn.
- Độ tương phản: mục tiêu 0,10–0,25 cho gỗ, vải, kim loại, tường; 0,05–0,10 cho gốm, nhựa, giấy. [đề xuất]
- Nét vẽ cần thấy ở 3 m thì rộng từ 2,5 cm, vì ở 3 m một pixel khoảng 1,3 cm. Mảnh hơn sẽ vỡ nét khi di chuyển.
- Hai món cùng loại trong một cảnh không dùng cùng một đoạn vân.
- Màu: giảm bão hòa gỗ và lá cây. Mỗi phòng tối đa 2 món màu mạnh.

**Mòn có chủ đích: phải trả lời được "ai hoặc cái gì gây ra?"**

| Loại | Đặt ở đâu | Không đặt ở đâu |
|---|---|---|
| Rỉ | Mép, mối hàn, ốc, chân kim loại | Giữa mặt phẳng |
| Vệt nước | Chảy dọc từ bậu cửa sổ, ống, mép mái xuống | Chéo, ngang, hoặc không có nguồn phía trên |
| Sơn bong | Mép cửa, quanh tay nắm, góc tường, chân nẹp | Rải đều |
| Bụi, bẩn chân tường | Dải 10–30 cm sát sàn, đậm dần xuống dưới | Trên cao |
| Dấu tay, bóng mòn | Quanh tay nắm, công tắc, tay vịn, mép bàn | Chỗ không ai chạm |
| Sờn vải | Mép đệm, tay sofa, góc gối | Lưng sau |

**Cấm:** mảng loang ngẫu nhiên làm vật trang trí, gồm vết bẩn rải trên sàn và tường, và tranh kiểu `poster_a/b/c`. Tranh, áp phích phải có hình nhận ra được.

Mức độ theo nơi: nhà Kaine cũ nhẹ; văn phòng chỉ mòn chỗ hay chạm; ngõ, nhà kho, ngoài trời nặng. [đề xuất]

### Ánh sáng và sương

- Giữ độ sáng trung bình hiện tại, không hạ thêm ambient.
- Trong nhà theo nhóm B: nguồn đèn rõ, ngả vàng, rơi nhanh, góc phòng tối. Văn phòng ngả lạnh và xanh nhẹ. [đề xuất]
- Ngoài trời theo nhóm A: sương ngả tím xám, nuốt điểm cuối đường. [đề xuất]
- Giai đoạn 2 và 3 không đổi đèn của cảnh. Phòng mẫu có hai bộ đèn: trung tính để xem hình khối, và đèn của L03 để xem trong điều kiện thật.

### Vertex color

- Dùng cho chuyển tối rộng: gầm, khe giữa hai đệm, phía trong kệ, chân đồ vật. Mòn nhỏ thì vẽ vào texture.
- Chỗ tối nhất không dưới 0,45, để không thành đen kịt dưới ambient hiện tại. [đề xuất]
- Dùng `C.shade` sẵn có làm nền, từng món tô thêm khe và gầm.

## (d) Ngân sách tam giác

Đếm khi dựng thử 21 cảnh, ngày 01/01/2027, không tính hộp va chạm. Trần mới là [đề xuất]. Ý chính: bớt lưới ở chi tiết nhỏ, dồn cho đường viền và biến dạng.

**10 món của Giai đoạn 2**

| Món | Hiện có (L03) | Trần mới |
|---|---|---|
| Sofa | 1.356 | 900 |
| Giường, chăn nhàu | 1.772 | 1.200 |
| Bàn thấp | 236 | 250 |
| Kệ sách đầy | 1.440 | 800 |
| Kệ TV | 764 | 450 |
| Đèn đứng | 208 | 220 |
| Cây trong chậu | 944 | 500 |
| Cửa có cánh mở | 1.312 | 500 |
| Tủ đầu giường | 680 | 350 |
| Tranh treo | 28 | 60 |

**Các nhóm còn lại**

| Nhóm | Số đo hiện có | Trần mới mỗi món |
|---|---|---|
| Nội thất lớn khác | Tủ áo 776; bàn làm việc đủ máy 1.186; ghế văn phòng 1.122; booth 3.008 | 800; booth 1.200 |
| Ghế, ghế đẩu | Ghế 476; ghế đẩu 228; ghế quầy 532 | 400 |
| Bếp và vệ sinh | Quầy 804–4.612 tùy chiều dài; bếp lò 896; bồn cầu 568; bồn rửa 778–806; tủ lạnh 524; tủ treo 504 | Quầy 500 mỗi mét; món khác 600 |
| Văn phòng | 4 buồng vệ sinh 1.836; máy bán nước 1.388; máy photo 564 | Buồng 400 mỗi ô; máy 700 |
| Ngoài trời | Nhà 896–3.920; cây 564–648; thùng rác lớn 836; đèn đường 262; thùng gỗ 1.068 | Nhà 2.500; cây 600; món khác 500; thùng gỗ 200 |
| Xe | 3.588 | 2.500 |
| Đồ nhỏ | Cốc 132; chai 168; lon 100; giày 120; tủ sách treo 428–536 | 120; tủ sách treo 350 |

Cảnh: giữ quy tắc trong ART-BIBLE, vượt 72.172 thì báo K. Nhân vật theo `docs/NHAN-VAT.md`.

## (e) Quy trình bắt buộc cho mỗi đồ vật

1. **Tham chiếu:** ghi tên ảnh, kích thước thật, bề mặt người chơi nhìn nhiều nhất. Không có ảnh thì ghi rõ là không có.
2. **Silhouette:** render bóng đen từ góc chơi. Không nhận ra món gì, hoặc chỉ là hình chữ nhật trơn, thì làm lại. Món thật sự là hộp (tủ lạnh) phải nhận ra nhờ đường cắt, chân, tay nắm.
3. **Khối chính:** 2–5 khối đúng tỷ lệ, cạnh sắc.
4. **Chi tiết phụ:** lệch, võng, vát chọn lọc, chân, tay nắm.
5. **Texture:** chia vùng, mòn có nguyên nhân, rồi vertex color.
6. **Kiểm tra:**
   - Đếm tam giác, so với trần.
   - Chụp 4 góc trong phòng mẫu, cạnh hình người 1,75 m, ghép cũ và mới.
   - Lia camera 30 khung để tìm nháy, xem từng ảnh.
   - Kích thước bao lệch không quá 2 cm so với bản cũ.
   - Báo lỗi trước, số sau.

## Kết quả Giai đoạn 3 (thư viện)

Mã nằm ở `blender/scripts/props_v2.py` (công cụ, món mẫu) và 6 tệp nhóm nó nạp: `v2_home.py`, `v2_kitchen.py`, `v2_office.py`, `v2_outdoor.py`, `v2_cars.py`, `v2_small.py`. Gọi qua `props_v2`, cùng tên hàm và tham số với `props`/`furniture`.

Món thêm khi dựng lại 21 cảnh (không có bản cũ tương ứng, tên chỉ có trong thư viện mới):

| Tệp | Hàm |
|---|---|
| `v2_home.py` | `pillow`, `oval_mirror`, `coat_hooks`, `dome_light`, `round_rug`; `mirror(lean=)` cho gương đứng |
| `v2_kitchen.py` | `hob`, `griddle`, `duct`, `shake_mixer`, `pie_case`, `ledge` |
| `v2_office.py` | `menu_board`, `wall_clock`, `neon_sign`, `neon_strip`, `iv_stand`, `patient_monitor`, `tray`; `tv(stand=)` cho TV đặt trên tủ |
| `v2_outdoor.py` | `awning`, `wall_lamp`, `gate_beam`, `hand_rail`, `escalator`, `flower`, `flesh` |
| `v2_small.py` | `phone`, `desk_phone`, `pay_phone`, `knife`, `jewel_box`, `perfume`, `splat` |
| `v2_cars.py` | `car_seat`, `car_bench`, `car_dash`, `car_wheel`, `car_console`, `car_roof_trim`, `car_door_trim` (trong xe L04) |

Phòng mẫu `scenes/test/prop_gallery.tscn`: mỗi nhóm một hàng, bản cũ ở hàng ngay sau. Dựng riêng nhóm 2 và 3: `build_prop_gallery.py -- 2 3`.

| Nhóm | Số ô mẫu | Tam giác cũ | Tam giác mới |
|---|---|---|---|
| 1. Nội thất nhà ở | 26 | 18.114 | 7.850 |
| 2. Bếp và vệ sinh | 12 | 8.750 | 2.578 |
| 3. Văn phòng và cơ quan | 12 | 8.866 | 2.660 |
| 4. Ngoài trời và phố | 18 | 10.614 | 4.403 |
| 5. Xe cộ | 3 | 10.764 | 4.140 |
| 6. Đồ trang trí và đồ nhỏ | 18 | 1.908 | 1.594 |
| Tổng | 89 | 59.016 | 23.225 |

## Cần K quyết

| # | Câu hỏi | Đề xuất |
|---|---|---|
| 1 | Hai nhóm ảnh khác nhau về màu và đèn. Theo nhóm nào? | Trong nhà theo B, ngoài trời theo A. Hình khối và texture dùng chung một bộ quy tắc |
| 2 | Lá cây, lưới rào đục lỗ cần thêm một tùy chọn cắt alpha trong `ps1_spatial.gdshader`. Việc này nằm ngoài phạm vi "chỉ đổi texture và hình khối". Có cho không? | Cho. Mặc định tắt, chỉ vật liệu lá và lưới bật. Nếu không thì lá phải dựng bằng lưới |
| 3 | Texture sinh bằng numpy khó giống ảnh chụp như nhóm B. Có dùng ảnh CC0 không? | Giai đoạn 2 chỉ dùng numpy. Chưa đạt thì bàn nguồn CC0 và ghi license |
