# 05. Các nhân vật còn lại

Chỉ chạy khi K đã duyệt prompt 04. Theo `docs/prompts/QUY-TAC.md` và `docs/NHAN-VAT.md`, dùng `characters.py`.

Chia 4 đợt, **mỗi đợt dừng cho K duyệt** rồi mới làm tiếp:
1. **Đợt A:** Beatrice, 4 bộ.
2. **Đợt B:** Kaine 3 bộ còn lại, `alice_diner`, Kai 2 bộ, Sophie 2 bản.
3. **Đợt C:** nhân vật phụ có vai, texture trạng thái, vật cầm tay.
4. **Đợt D:** 10 NPC, rồi đặt vào cảnh theo bảng. NPC có va chạm, không đứng chắn lối. Cảnh chưa được làm lại ở prompt 06–09 thì bỏ qua, ghi vào danh sách nợ trong `SPEC.md`.

Mỗi đợt có một ảnh xếp hàng tất cả nhân vật cạnh nhau cùng tỷ lệ. Kiểm tra: cùng nhân vật thì cùng mặt qua các bộ đồ; khác nhân vật thì nhìn bóng đen vẫn phân biệt được; không có hai NPC trùng mặt.
