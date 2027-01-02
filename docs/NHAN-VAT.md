# Nhân vật

Nguồn duy nhất về ngoại hình nhân vật. Ảnh tham chiếu: `docs/ref/nhan-vat/` (không commit).

## Quy tắc chung
- **Mặt tự thiết kế, một nhân vật một mặt.** Mọi trang phục của cùng nhân vật dùng chung đầu, tóc và texture mặt. Ảnh có người thật chỉ lấy **trang phục, dáng người, màu**, không chép khuôn mặt.
- Không dùng tên, logo, chữ có thật trên trang phục.
- Mọi nhân vật chính và Kai là người trưởng thành. Beatrice trong flashback: 19 tuổi.
- Cùng art style với đồ vật (`docs/STYLE-OVERHAUL.md`): low-poly, thân mềm vừa phải, nếp vải và giày cạnh gãy rõ, texture 128×128, lọc nearest, mặt vẽ bằng texture chứ không dựng mắt mũi bằng geometry (trừ khối mũi).
- Texture tách riêng: một tờ 128×128 cho mặt, một tờ 128×128 cho trang phục. Đổi đồ thì chỉ đổi tờ trang phục.
- Mòn phải có nguyên nhân: gấu quần, khuỷu, gối, miệng túi áo. Không loang ngẫu nhiên.
- Tối ở nách, cổ và gấu váy bằng vertex color, không vẽ vào texture.
- Lớp phủ bật/tắt được: máu, quầng thâm, má đỏ, ướt. Không dựng model mới cho từng trạng thái.
- Nhân vật chính 1.200–2.000 tam giác, nhân vật phụ và NPC 800–1.400.
- Cao: Kaine 1,78 m · Alice 1,65 m · Beatrice 1,67 m · Kai 1,80 m · Sophie 1,15 m.
- Kiểm tra bắt buộc ngoài ảnh chụp: đo nháy khi nhân vật đang đi bộ, và xuất GLB có xương rồi mở lại trong Godot (đủ xương, đủ hoạt ảnh, lưới không vỡ).

## Nhân vật chính
| ID | Dùng ở | Trang phục | Ảnh |
|---|---|---|---|
| `kaine_home` | Đi làm, ở nhà, làm ở quán (flashback) | Áo thun đen tay raglan, quần jeans đen có đường may dọc giữa ống. **Không có băng gạc** như trong ảnh | `kaine_1_ao-thun-den` |
| `kaine_out` | Ra phố, dọn hiện trường | `kaine_home` + áo khoác da nâu. Vết bẩn nâu sẫm là **lớp texture bật/tắt**, chỉ bật ở cảnh dọn hiện trường | `kaine_1_ao-thun-den` |
| `kaine_patient` | L24 | Áo liền quần xanh mòng két, có đai eo, cổ lọ kẻ sọc bên trong, tất trắng, dép. Bỏ mọi phù hiệu và chữ | `kaine_2_benh-nhan` |
| `kaine_winter` | L25 | Áo khoác dài màu xám đen kiểu măng tô, cổ lớn có vạt choàng vai, cúc kim loại. Dài tới gối | `kaine_3_ao-khoac-dong` |
| `alice_now` | Mọi cảnh hiện tại | Hoodie đỏ rượu có túi trước, khăn len đỏ tươi quấn cổ, chân váy kẻ caro xanh đỏ, tất đen | `alice_1_hien-tai` |
| `alice_diner` | Mọi flashback thời Kaine làm ở quán (gồm L11, L13, L18) và hai flashback Chương 1 ở L05 (K chốt 02/01/2027). Bóng đen trong ác mộng (L26) là model này tô tối, có thêm hoạt ảnh `run` | Váy phục vụ xanh nhạt cổ bẻ, tạp dề trắng, băng đô trắng. Ngoài quán thì ẩn tạp dề. **Tóc vẫn là tóc của Alice**, không phải tóc đỏ như ảnh | `alice_2_phuc-vu-quan` |
| `beatrice_bold` | Chương 2 ngày 1–2 | Áo ôm trắng, tay và vai ren, nơ cổ; quần short đen đính khoen; khuyên tai vòng | `beatrice_1_thoang` |
| `beatrice_modest` | Chương 1 ngày 2, 3 (bộ duy nhất chọn được), và mọi cảnh hiện tại từ Chương 2 ngày 3 | Blazer xám rộng, áo đen bên trong, jeans xanh ống rộng, túi đen đeo chéo. Từ Chương 2 ngày 4 có dây chuyền mảnh (chi tiết cốt truyện) | `beatrice_2_kin-dao` |
| `beatrice_young` | Chương 1, flashback 2 (flashback 1 là góc nhìn của cô, không thấy model) | Áo thun đen ngắn viền chỉ hồng, quần jeans đen rách tua, túi hồng, giày đế dày hồng, tóc buộc cao rối | `beatrice_3_thoi-tre` |
| `beatrice_night` | Chương 1: ác mộng và lúc tỉnh dậy sáng ngày 3 | Váy ngủ hở tay, không có sẹo (K chốt 02/01/2027). Cánh tay đầy sẹo góc nhìn thứ nhất là model riêng `night_arm`, chỉ dùng trong mơ | Chưa có |
| `beatrice_prison` | L22 | Áo và quần cùng màu xanh dương đậm, cổ bẻ, hai túi ngực, không họa tiết | `beatrice_4_ao-tu` |
| `kai_casual` | Uống rượu ở nhà Kaine (Chương 1 cuối ngày 3, Chương 3 ngày 5) | Người to béo, vai dày. Áo khoác đen, áo len xám khóa kéo, quần tối | `kai_1_dang-nguoi-thuong-phuc` |
| `kai_police` | L16, L22, L24 | `kai_casual` nhưng thay áo khoác bằng áo gió xanh navy, chữ **POLICE** vàng sau lưng và trên tay áo | `kai_2_ao-canh-sat` |
| `sophie` | L17, L25 | Bé gái, hai búi tóc buộc dây đỏ, áo vạt chéo xanh ngọc viền hồng. Mắt đỏ. Bản L17: méo mó bằng tỷ lệ xương (đầu to, tay dài), không dựng model mới | `sophie` |

Trang phục Beatrice chọn ở Chương 1 ngày 1 chọn bằng chữ (`data/ch1/outfits.json`), nhìn thấy khi soi gương đứng. Ba model tạm `beatrice_lace`, `beatrice_slip_dress`, `beatrice_red_top` do `blender/scripts/char_outfits.py` tạo: đầu thật, thân mẫu, quần áo là mảng màu. Chưa có model thật.

Bảy model do `blender/scripts/char_cast.py` tạo ngày 02/01/2027, chờ K duyệt: `alice_diner` (tạp dề là lưới riêng `Apron`, ẩn được), `beatrice_young` (túi là lưới `Bag`), `kai_casual`, `father`, `mother` và bản tóc đen cho flashback `father_past`, `mother_past`. Đầu đánh số: `heads/kai_1.py` (bản đầu), `kai_2.py` (mặt theo ảnh K gửi 02/01/2027, không râu, tóc rẽ ngôi như trong ảnh), `kai_3.py` (mặt của `kai_2`, tóc của `kai_1`), `kai_casual` trong game dùng `kai_2` (K chốt 02/01/2027); đổi đầu ở bảng `PEOPLE` trong `char_cast.py`. Ảnh chân dung không đưa vào repo. Các đầu khác: `father_1.py`, `mother_1.py`.

Nhân vật chưa có model (`npc_*`) dùng thân mẫu tô màu, bảng `PLACEHOLDER_COLORS` trong `scripts/core/actor.gd`. Thêm file `assets/models/<id>.glb` là game tự dùng model thật.

Ngày 2 và 3: ba bộ của ngày 1 bị khóa, chỉ chọn được `beatrice_modest`.

Người phụ nữ bí ẩn (L25) là `beatrice_modest` + áo khoác dài; mặt giấu bằng góc máy.

### Trạng thái đổi bằng texture, không dựng model mới
- Kaine Chương 4: quầng thâm mắt. Kaine dọn hiện trường: tay dính máu.
- Alice đêm mưa: má đỏ. Alice ở hiện trường: vết máu trên áo và tay.
- Mọi nhân vật dưới mưa: tóc và áo sẫm màu hơn.

### Vật cầm tay (GLB riêng, gắn vào xương bàn tay)
Dao, súng ngắn, kích nổ, dây chuyền, điếu thuốc, lon bia, điện thoại.

## Nhân vật phụ có vai
Tự thiết kế, không có ảnh. Phải khác nhau rõ về dáng, tóc và màu.

| ID | Mô tả |
|---|---|
| `boss` | Đầu lĩnh: 55 tuổi, gầy, cao, tóc bạc chải ngược, vest xám than, không cà vạt |
| `creditor` | Gã chủ nợ: 45 tuổi, thấp đậm, đầu hói, sơ mi hoa, dây chuyền vàng. Thêm texture mặt biến dạng. Thi thể ở L14 là model riêng, đã không còn nhận ra |
| `father` | Bố Alice: 58 tuổi, gầy, ria mép, gi-lê len. Bản flashback: tóc đen (Chương 1 flashback 1, 2; Chương 2) |
| `mother` | Mẹ Alice: 55 tuổi, tóc ngắn uốn, áo len cài cúc. Bản flashback: tóc đen (như bố) |
| `thug_a` | 35 tuổi, to cao, đầu trọc, áo bomber đen |
| `thug_b` | 30 tuổi, gầy, tóc dài buộc sau, áo khoác jeans. Là "gã quen quen" ở L07 |
| `bully`, `bully_husband`, `bully_mother` | Ba người ở L15: phụ nữ 28 tuổi áo xanh · đàn ông 32 tuổi áo cam · phụ nữ 60 tuổi váy ngủ. Chỉ cần tư thế nằm |

## NPC quần chúng
5 nam (`npc_m1`–`npc_m5`), 5 nữ (`npc_f1`–`npc_f5`). Ghép từ bộ mô-đun: 3 dáng người × kiểu tóc × trang phục × bảng màu, mỗi người một mặt.

| Nam | Nữ |
|---|---|
| m1 nhân viên văn phòng, sơ mi trắng, thẻ đeo | f1 nhân viên văn phòng, áo len, váy bút chì |
| m2 ông già, mũ phớt, áo măng tô | f2 bà già, khăn choàng, túi đi chợ |
| m3 thanh niên, hoodie, ba lô | f3 nữ sinh viên, áo khoác jeans, tai nghe |
| m4 thu ngân cửa hàng, đồng phục sọc | f4 y tá, đồng phục trắng xanh |
| m5 cảnh sát mặc đồng phục | f5 phụ nữ trung niên, áo khoác dạ, kính |

Đặt ở: L01 (m1, f1), L06 (m2, f2, f3), L07 (tất cả trừ m4, m5, f4), L13 (m4), L22 (m5), L24 (f4), L08 và L18 (m2, f5).
