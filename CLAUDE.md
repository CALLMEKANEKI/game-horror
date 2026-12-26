# Game Horror (tên tạm) — ngữ cảnh dự án cho Claude Code

Game horror tâm lý indie, làm solo, up lên Itch.io. Tác giả (K) là sinh viên IT, mới làm game dev, 4–7 tiếng/tuần.
Cốt truyện đầy đủ: `docs/story-bible.md` (đọc trước khi viết nội dung hay hội thoại).

## Stack
- Engine: Godot 4.8 (GDScript), renderer GL Compatibility (máy yếu, hợp phong cách retro)
- 3D: Blender 5.1.1, export GLB vào `assets/models/`
- Phong cách: PS1 low-poly kiểu Fears to Fathom: model ít poly, texture 64x64–128x128, filter nearest, ánh sáng phẳng/vertex lighting, vertex snapping, dither + grain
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
- `docs/` — story bible, ghi chú thiết kế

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
- Làm theo vertical slice trước: Chương 1 ngày 1 của B (phòng, chọn trang phục, minigame văn phòng, cảnh trong xe, 1 flashback). Chưa mở rộng ra các chương khác khi slice chưa chạy.
- Giải thích ngắn lý thuyết trước mỗi bước kỹ thuật mới, vì K mới với Godot/Blender.
- Chạy kiểm tra headless sau mỗi thay đổi lớn và báo lỗi thật, không đoán.
