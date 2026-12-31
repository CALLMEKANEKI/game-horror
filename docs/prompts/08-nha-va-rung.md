# 08. Nhà và rừng: L05, L15, L14, L16, L17

Theo `docs/prompts/QUY-TAC.md`. Làm các dòng tương ứng trong `docs/CANH-DOT-2.md`. Có thể tách hai phiên: L05 riêng, phần còn lại riêng.

- L05: `L05_nha-bo-me_tang-1` và `tang-2`. Hai tầng dùng chung lưới tọa độ, tường chịu lực trùng nhau. Dựng khung nhà và cầu thang trước, đi thử lên xuống rồi mới đặt đồ. Khoảng đầu ở cầu thang tối thiểu 2,1 m.
- L14 và L16 dùng chung một hàm rừng nhận `seed`, mật độ, bán kính. Theo dõi số tam giác và draw call; cảnh nào vượt L01 (72.172 tam giác) thì giảm chi tiết cây ở xa và báo K.
- L15: đặt vị trí thi thể bằng marker `body_1..3`. Nếu prompt 05 chưa xong thì để hình tạm.
- L17: Sophie và Alice đặt bằng marker `spawn_sophie`, `spawn_alice`. Kiểm tra trong bóng tối vẫn thấy hướng đi.
