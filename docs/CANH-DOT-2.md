# Sửa cảnh, đợt 2

Theo review của K ngày 31/12/2026. Đồ vật ở mọi cảnh thay bằng `props_v2.py` theo `docs/STYLE-OVERHAUL.md`; "giữ nguyên" trong file này là giữ bố cục (vị trí, kích thước). Mặt bằng: `docs/ref/mat-bang/`. Ảnh: `docs/ref/canh/`. Tọa độ mét, +Y là bắc. Mặt bằng là đích đến; lệch dưới 30 cm để thông lối đi thì được, lệch hơn thì hỏi.

## Quyết định đã chốt
- Bạn cảnh sát tên là **Kai**.
- **Bỏ L09.** Mọi cảnh uống rượu giữa Kaine và Kai diễn ra ở nhà Kaine (L03).
- **Gộp L23 vào L22:** đồn cảnh sát, ra khỏi phòng thăm là ra thẳng bên ngoài.
- Gia đình kẻ bắt nạt gồm 3 người, tính cả kẻ bắt nạt.
- Sinh đường ngẫu nhiên chỉ dùng cho L11. L10 là cảnh lái xe, tuyến cố định.
- Tên cửa hàng, trường, đồn trong game đều hư cấu.

## Lỗi chung mọi cảnh (làm trước)
| Mã | Lỗi | Nguyên nhân | Hướng sửa |
|---|---|---|---|
| E1 | TV nhòe, tranh thành mảng nâu, bồn rửa L02 rách | Hai mặt cách nhau vài mm, vertex snap làm chúng xuyên nhau | Khoét thật: khung là 4 thanh, màn hình hoặc tranh nằm trong lòng khung, **phía sau không có mặt nào khác**. Mặt bếp chừa lỗ cho bồn. Không dùng cách dán tấm mỏng lên mặt lớn. Kiểm tra thêm `near` của camera, tăng tới 0,08 nếu không cắt vật ở gần |
| E2 | Vệt nứt nét đứt ở tường, khe sáng trên đầu cửa | Tường ghép nhiều hộp, đỉnh không trùng nhau | Mỗi bức tường là một lưới có lỗ cửa, các mảnh dùng chung đỉnh. Khung cửa đè lên mép tường 2–3 cm, cánh cửa cao sát khung |
| E3 | Lá cây xuyên tường, xuyên bàn | `plant` xòe tới khoảng 0,55 × chiều cao | Thêm tham số `spread`, đặt cây cách tường và bàn ít nhất bằng bán kính tán |
| E4 | Tủ treo đè cửa sổ, đồ dính vào nhau | Không có kiểm tra chồng lấn | Viết `tools/check_overlap.py`: báo cặp đồ vật chồng nhau, đồ xuyên tường, lối đi hẹp hơn 1,0 m (riêng ô cửa 0,9 m). Chạy sau mỗi lần dựng |
| E5 | Cửa không mở được | Cửa đang là khối tĩnh | Cửa dùng chung, xem dưới |
| E6 | Người chơi rơi khỏi map | Không có biên | Tường vô hình quanh mọi cảnh ngoài trời, cao 4 m |

**Cửa dùng chung:** cánh cửa xuất thành node riêng, gốc ở bản lề, không bị gộp lưới. Marker `door_<id>`, cấu hình trong JSON: `locked`, `angle`, `to_scene`, `prompt`. Nhấn E mở hoặc đóng trong 0,5 giây; cửa khóa thì hiện "Đã khóa". Cửa không được đẩy hay kẹt người chơi. Áp dụng cho L01, L02, L03, L05, L06, L13, L15, L22, L24, kể cả cửa buồng vệ sinh.

**Đường phố bán mở (L08, L10, L18, L19):** đường kéo dài thêm ít nhất 60 m mỗi đầu ngoài vùng đi được, nhà phía xa giảm chi tiết, sương che điểm cuối. Đứng ở biên nhìn ra không được thấy mép map.

## Từng cảnh
| Cảnh | Việc |
|---|---|
| **L01** | Khu nghỉ theo mặt bằng: quầy dài sát tường đông giữa tủ lạnh và máy bán nước, 2 sofa đối diện nhau. Thêm cửa kính phòng họp. Cửa nhà vệ sinh và buồng mở được. Lối vào: tủ giày, 2–3 tranh, thảm chùi chân, 2 cây |
| **L02** | Chỉ sửa bồn rửa (E1). Bố cục giữ nguyên |
| **L03** | Mở rộng thành 12 × 8 m. Bỏ bàn ghế ăn. Phòng ngủ: giường, tủ áo, bàn làm việc, **bảng ghim báo** trên tường tây: 8–10 mẩu báo, ảnh, dây chỉ đỏ, gợi ý các vụ khủng bố; mẩu to nhất là vụ du thuyền. Chữ báo phải là texture đọc được ở khoảng cách 1 m với tiêu đề lớn. Khách: sofa, bàn thấp đủ chỗ cho 2 người uống rượu, thêm vài lon bia và chai rượu |
| **L04** | Giữ nguyên bố cục, chỉ thay đồ vật. Làm sau cùng |
| **L05** | Làm lại: nhà 2 tầng theo hai mặt bằng. Trần 3,5 m mỗi tầng. Cầu thang chữ U có **mặt dốc vô hình** để đi mượt. Bỏ ghế lẻ cạnh cửa sổ. Kể chuyện bằng đồ vật: phòng Beatrice to, đẹp, nhiều đồ; phòng Alice nhỏ, giường đơn, bàn học cũ, thùng đồ chưa dọn; ảnh gia đình phần lớn là Beatrice |
| **L06** | Thêm cửa nhà vệ sinh, cửa buồng. Cửa sau dẫn sang L18 |
| **L07** | Làm lại: 2 tầng, mặt bằng chữ H, hai khoảng thông tầng, cầu nối ở giữa, hai cặp thang cuốn đi lên cầu. Cửa hàng ở mép ngoài, sâu 3 m là đủ. Mái kính, cọ, đài phun nước, khu ăn uống, lan can kính, biển hiệu neon màu nhiệt đới thập niên 80. Thang cuốn là trung tâm cảnh: nhìn từ sảnh phải thấy rõ. Không chép cửa hàng hay biển hiệu của game khác |
| **L08** | Đường bán mở. Bỏ ghế băng |
| **L09** | Xóa cảnh, script, dữ liệu, GLB, mục trong menu |
| **L10** | Đường bán mở, tuyến cố định cho xe |
| **L11** | Sinh đường ngẫu nhiên, xem dưới |
| **L12** | Giữ nguyên. Bố cục ngõ được dùng lại làm mặt sau của L18 |
| **L13** | Cửa hàng tiện lợi kiểu Nhật. Ngoài theo ảnh `L13_REF`: khối trắng, mảng ốp gỗ, mái hiên đỏ, kính dài, bãi đỗ xe. Biển tên hư cấu "Mori Mart". Trong theo mặt bằng. Đèn trắng sáng hắt ra vỉa hè mưa |
| **L14** | Giữ bên trong. Cửa lớn mở ra ngoài. Ngoài là bán kính 25 m rừng rậm: cây sát nhau, bụi rậm, đường mòn đất, mưa dông |
| **L15** | Làm lại: căn hộ 2 phòng ngủ theo mặt bằng, kiểu chung cư Mỹ giá rẻ: trần 2,5 m, thảm cũ, bếp nhỏ. 3 thi thể ở 3 phòng khác nhau |
| **L16** | Đổi sang rừng đêm mưa: đường mòn khoảng 60 m tới một khoảng trống có hố đất và thùng lửa. Viết dạng hàm nhận `seed` để tạo thêm địa điểm sau này |
| **L17** | Hành lang dài 40 m, rộng 2,4 m, tối. Đầu là hành lang căn hộ bình thường, càng đi tường càng thành thịt, đèn chập chờn, cửa hai bên khóa. Cuối là Sophie, rồi Alice cầm dao |
| **L18** | Bỏ bàn ghế ngoài trời. Map bán mở: đường trước quán, lối hông, ngõ sau (lấy từ L12) nối thành vòng quanh quán. Cửa trước và cửa sau dẫn vào L06 |
| **L19** | Cổng theo ảnh `L19_REF`: hai khối trụ gạch, dầm ngang lớn hơi chếch, cờ nhiều màu trơn, bồn cây lớn, cây hai bên, rào chắn. Tên trường và logo hư cấu. Trước cổng là đường phố bán mở, ban đêm |
| **L20** | Giữ nguyên |
| **L21** | Theo ảnh `L21_REF`: đồi dốc khoảng 15°, cỏ hồng xen xanh, một cây lớn tán thưa, mây lớn, trời xanh. Kaine và Alice nằm dưới bóng cây |
| **L22** | Theo mặt bằng. Phòng thăm hai nửa, **kính trong suốt** nhìn thấy nhau, điện thoại hai bên. Cửa phía Kai mở thẳng ra sân trước đồn: nắng gắt, xe cảnh sát, đường phố bán mở |
| **L23** | Xóa, đã gộp vào L22 |
| **L24** | Theo ảnh `L24_REF` và mặt bằng: phòng trắng xám, mảng kính lớn, giường có bánh xe và thanh chắn, ga nhàu, xe đẩy thuốc, máy theo dõi, thùng giấy. Lạnh và trống |
| **L25** | Giữ không khí. Thêm một ghế gỗ, một bếp lửa nhỏ, một hàng dấu chân trên tuyết dẫn tới ghế rồi rời đi |

## L11: sinh đường
- Mảnh đường 24 × 24 m xuất thành GLB riêng: `straight_a/b/c`, `turn_left`, `turn_right`. Hai đầu mảnh khớp nhau cả đường, vỉa hè và nhà.
- Script Godot nối mảnh khi chạy: giữ 4 mảnh phía trước, 2 mảnh phía sau, phần cũ xóa đi.
- Rẽ trái hoặc phải ngẫu nhiên theo `seed`; đánh dấu ô đã dùng để đường không cắt chính nó; không rẽ cùng phía hai lần liên tiếp; giữa hai lần rẽ có ít nhất một đoạn thẳng.
- Xe của Alice chạy theo đường tim, cách người chơi một khoảng chỉnh được.
- Kiểm thử không cần hình: chạy 200 seed, mỗi seed 100 mảnh, không lần nào chồng ô hay kẹt.
- **Chưa làm** thanh thể lực và điều kiện thắng thua.
