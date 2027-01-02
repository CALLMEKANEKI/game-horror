# Game Horror (tên tạm) — ngữ cảnh dự án cho Claude Code

Game horror tâm lý indie, làm solo, up lên Itch.io. Tác giả (K) là sinh viên IT, mới làm game dev, 4–7 tiếng/tuần.
Nhân vật: Kaine (nhân vật chính), Alice, Beatrice, Kai (bạn của Kaine, sĩ quan cảnh sát hình sự). Các nhân vật khác gọi danh từ chung.

## Đọc trước khi làm

- Nhận task: `docs/SPEC.md`
- Làm model, cảnh, ánh sáng của game: `docs/ART-BIBLE.md`
- Làm đồ vật hoặc nhân vật: `docs/STYLE-OVERHAUL.md` (thư viện `blender/scripts/props_v2.py`)
- Viết nội dung hay hội thoại: `docs/story-bible.md` (cốt truyện đầy đủ)
- Thứ tự sự kiện: `docs/timeline.md`
- Danh sách bối cảnh: `docs/locations.md`
- Sửa cảnh đợt 2 (việc của từng cảnh): `docs/CANH-DOT-2.md`
- Ngoại hình nhân vật: `docs/NHAN-VAT.md`
- Chạy prompt trong `docs/prompts/`: đọc `docs/prompts/QUY-TAC.md`

## Stack
- Engine: Godot 4.8 (GDScript), renderer GL Compatibility (máy yếu, hợp phong cách retro)
- 3D: Blender 5.1.1, export GLB vào `assets/models/`
- Phong cách: PS1 low-poly kiểu Fears to Fathom: model ít poly, texture 128x128, filter nearest, ánh sáng tính theo pixel (không phải vertex lighting), vertex snapping, dither + grain
- Viewport 640x360 stretch mode `viewport`

## Đường dẫn trên máy K (Windows)
- Godot (editor): `C:\Tools\Godot\godot.exe`
- Godot (console, dùng cho dòng lệnh): `C:\Tools\Godot\godot_console.exe`
- Blender: `C:\Program Files\Blender Foundation\Blender 5.1\blender.exe`
- Project: `C:\Game\game horror` (có khoảng trắng, nhớ để trong ngoặc kép)

## Lệnh hay dùng (PowerShell, chạy ở thư mục project)
```powershell
# Import lần đầu / sau khi thêm asset hoặc class_name mới
& "C:\Tools\Godot\godot_console.exe" --headless --path . --import

# Chạy main scene vài frame để bắt lỗi script/shader
& "C:\Tools\Godot\godot_console.exe" --headless --path . --quit-after 120

# Blender không giao diện chạy script
& "C:\Program Files\Blender Foundation\Blender 5.1\blender.exe" -b -P blender\scripts\ten_script.py
```

## Cấu trúc thư mục
- `scenes/` — `main.tscn` (scene thử), `ch1_b/`, `ch2_protagonist/`, `ch3/`, `ch4/` theo 4 chương, `shared/`, `ui/`
- `scripts/` — `core/` (autoload GameState, InputSetup), `player/`, `interaction/`, `minigames/`, `dialogue/`, `ui/`
- `shaders/` — `ps1_spatial.gdshader` (vertex snap), `ps1_post.gdshader` (dither/grain/vignette)
- `assets/` — `models/` (.glb), `textures/`, `audio/{ambient,sfx,music}`, `fonts/`
- `blender/` — `src/` (.blend nguồn), `scripts/` (script bpy sinh model)
- `data/dialogue/` — hội thoại và lựa chọn dạng JSON
- `docs/` — story bible, timeline, danh sách bối cảnh, ghi chú thiết kế

## Quy ước
- Input action đăng ký bằng code trong `scripts/core/input_setup.gd` (move_*, sprint, interact=E).
- Vật tương tác: node `Interactable` (physics layer 1 + 2). Player bắn raycast mask layer 2.
- Biến cốt truyện, lựa chọn dẫn tới 2 ending lưu trong autoload `GameState` (`set_flag`, `record_choice`).
- Model: GLB, Y-up, đơn vị mét. Tên file snake_case, không dấu, không khoảng trắng.
- Chỉ ASCII trong tên file/thư mục. Nội dung hội thoại tiếng Việt lưu UTF-8 (JSON).
- Commit nhỏ, thông điệp rõ. Không commit `.godot/`, `export_presets.cfg`, file `.blend1`.
- Không đưa nhạc có bản quyền vào repo. "Cries and Whispers" và "The Last Waltz" là nhạc tham chiếu, cần nguồn được phép dùng trước khi phát hành.
- Game có nội dung nặng (giết người, bạo hành, tự sát, tấn công tình dục, trầm cảm, sẩy thai). Trang Itch.io cần content warning.

## Cách làm việc
- Làm theo vertical slice trước: Chương 1 ngày 1 của Beatrice: phòng Beatrice (L02, sáng, chọn trang phục), văn phòng (L01, minigame), nội thất xe (L04, tối, ác mộng), phố L08 và lúc Alice lên xe (chung cảnh với L04). Flashback của Chương 1 nằm ở tối ngày 2 và 3 nên làm sau slice. Chưa mở rộng ra các chương khác khi slice chưa chạy.
- Thứ tự làm việc (chốt 01/01/2027): prompt 04 (Alice, Kaine) → prompt 05 đợt A (Beatrice) → Task 1–4 trong `docs/SPEC.md` để slice chạy được → phần còn lại. Chi tiết: mục "Thứ tự chạy" trong `docs/SPEC.md`.
- Giải thích ngắn lý thuyết trước mỗi bước kỹ thuật mới, vì K mới với Godot/Blender.
- Chạy kiểm tra headless sau mỗi thay đổi lớn và báo lỗi thật, không đoán.

## Quy trình Blender sang Godot (đã chạy được với L02)
- Mỗi bối cảnh một script bpy trong `blender/scripts/` (mẫu: `build_beatrice_room.py`). Script sinh texture 128x128 bằng numpy, dựng mesh bằng bmesh, xuất `assets/models/<ten>.glb`, lưu `blender/src/<ten>.blend`, render ảnh kiểm tra vào `blender/previews/` (không commit).
- Chạy: `& "C:\Program Files\Blender Foundation\Blender 5.1\blender.exe" -b -P blender\scripts\build_beatrice_room.py`
- Sau khi xuất GLB mới: chạy `godot_console.exe --headless --path . --import` và kiểm tra có file `.glb.import`. Nếu thiếu thì Godot báo "no resource loaders", scene sẽ đen.
- Tên object trong Blender kết thúc bằng `-col` thì Godot tự tạo StaticBody3D có va chạm. Empty tên `spawn_*`, `light_*`, `interact_*` là marker; code Godot thay bằng spawn, đèn, `Interactable` (xem `scripts/ch1_b/beatrice_room.gd`).
- Vật liệu GLB được đổi sang shader PS1 bằng `Ps1Material.apply_to_tree(root)` (nearest filter, vertex snapping, emission). HUD và post-process nằm ở `Ps1Hud`.
- Tọa độ: Blender (x, y, z) thành Godot (x, z, -y).
- Chụp khung hình thật từ engine để kiểm tra: `godot_console.exe --path . res://scenes/ch1_b/beatrice_room.tscn --resolution 960x540 --write-movie blender\previews\ten.png --fixed-fps 30 --quit-after 15 -- --yaw=135` (cửa sổ hiện ngắn; cờ debug sau `--`: `--yaw=<độ>`, `--no-post`, `--no-ps1-mat`). Headless không render được nên không thay thế cách này.

- Script Blender mới dùng `blender/scripts/common.py` (texture, box/cyl/ellipsoid, marker, export GLB, render preview). Mẫu: `build_car_interior.py`. `build_beatrice_room.py` còn helper riêng cho tường và phào chỉ, đồ đạc thì dùng `furniture.py`.
- Cảnh ngồi (xe, ghế) dùng `SeatedView` (`scripts/player/seated_view.gd`): chỉ xoay đầu trong giới hạn, marker `cam_*` đặt vị trí camera. Chạy riêng cảnh: mở `scenes/shared/car_interior.tscn` rồi bấm F6.

- Bối cảnh dạng dữ liệu: ``blender/scripts/props.py`` (tường, đường phố, marker) + ``furniture.py`` (đồ vật, xe, người, cây, nhà) + ``shapes.py`` (công cụ hình khối) + ``locs_ch1..4.py`` (mỗi cảnh một hàm ``@loc``). ``build_location.py`` xuất GLB, ``data/locations/<id>.json`` (lời nhắc E, đèn, hướng spawn, sương, mưa) và ``scenes/locations/<id>.tscn``. Godot chạy bằng ``scripts/core/location_scene.gd``. Muốn thêm cảnh: viết hàm mới, chạy ``tools/build_locations.ps1 <id>``.
- Marker: ``interact_<tên>`` (lời nhắc lấy từ JSON), ``light_N`` (thông số đèn trong JSON), ``spawn_player``. Không cần sửa GDScript cho cảnh mới.
- Menu chọn cảnh là scene chính (``scenes/location_menu.tscn``); F1 trong game quay lại menu. Nút "Chơi Chương 1, ngày 1" chạy slice; thứ tự cảnh nằm trong `scripts/core/story_flow.gd` (autoload `StoryFlow`).
- Nhân vật trong cảnh dùng `Actor` (`scripts/core/actor.gd`): `Actor.create("kaine_out")`, `play("walk")`, `sit(...)`. Ví dụ: `scripts/ch1_b/evening_drive.gd`.
- Test (chạy từ thư mục project, `--headless --path . --fixed-fps 60 -s res://tools/<tên>.gd`): `test_story_flow`, `test_dialogue`, `test_door_boundary`, `test_bathroom`, `test_nightmare`.

## Lỗi hay gặp

- Ghế, sofa quay ngược khỏi bàn. Quy ước hướng: `docs/ART-BIBLE.md`.
- Cửa bị vách che.
- Đồ vật chắn lối đi (tối thiểu 1,0 m, riêng ô cửa 0,9 m).
- Spawn nằm trong bàn.
