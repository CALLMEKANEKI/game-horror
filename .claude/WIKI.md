# Wiki: skill và plugin trong claude-kit

Tra theo việc cần làm. Gõ `/` cùng vài chữ đầu của tên skill trong Claude Code, rồi chọn trong danh sách gợi ý.

- 🤖 Claude tự dùng khi thấy hợp việc, và vẫn gọi tay được
- ✋ Chỉ chạy khi gọi tay

Cập nhật: 31/12/2026

## Đang cài cho dự án này

Mục này do `new-project.ps1` tự điền vào bản wiki trong dự án. Cài hoặc gỡ gì thì chạy lại script để cập nhật.

| Tên | Phạm vi | Trạng thái |
|---|---|---|
| kit-game@claude-kit | local | on |
| animatedwebs@synced | synced | on |
| banner-design@synced | synced | on |
| brand@synced | synced | on |
| brightdata-plugin@synced | synced | on |
| cowork-plugin-management@synced | synced | on |
| design@synced | synced | off |
| design@synced | synced | on |
| design-system@synced | synced | on |
| desktop-commander@synced | synced | on |
| engineering@synced | synced | on |
| product-management@synced | synced | on |
| slides@synced | synced | on |
| theme-examples@synced | synced | on |
| ui-styling@synced | synced | on |
| ui-ux-pro-max@synced | synced | on |
| website-design@synced | synced | on |
| cc-plugin-agents-md@builtin | user | on |
| cc-plugin-flag@builtin | user | on |
| cc-plugin-flag-gate@builtin | user | on |
| cc-plugin-plugin-authoring@builtin | user | on |
| cc-plugin-privacy@builtin | user | on |
| cc-plugin-telemetry@builtin | user | on |
| cc-plugin-verbs@builtin | user | on |
| cc-plugin-you-should-know@builtin | user | off |
| diagram-design@diagram-design | user | on |
| kit-backend@claude-kit | user | on |
| mattpocock-skills@claude-plugins-official | user | on |
| ponytail@ponytail | user | on |

`user`: có ở mọi dự án trên máy này. `local`: chỉ dự án này, trên máy này. `project`: cả nhóm dùng chung. `skill`: skill lẻ nằm trong `.claude/skills/`.

## Chọn cho dự án mới

Có sẵn ở mọi dự án: `kit-backend`, `mattpocock-skills`, `ponytail`, `diagram-design`. Chỉ cài thêm thứ dự án cần, chạy **trong thư mục dự án**:

| Loại dự án | Nên cài thêm | Lệnh |
|---|---|---|
| Backend, API | Không cần | |
| Web, app có giao diện | kit-frontend | `claude plugin install kit-frontend@claude-kit --scope local` |
| Giao diện anti AISLOP | unslop | `claude plugin install unslop --marketplace heydamir/unslop --scope local` |
| Game Godot | kit-game | `claude plugin install kit-game@claude-kit --scope local` |
| Game 3D phong cách PS1 (Godot + Blender) | kit-game, và chạy `new-project.ps1` với `-Game` | Như dòng trên |
| Game 2D pixel | kit-game, pixelfx | `claude plugin install pixelfx --marketplace patch-gg/pixelfx --scope local` |
| Đọc hiểu repo lớn, lạ | understand-anything | `claude plugin install understand-anything --marketplace Egonex-AI/Understand-Anything --scope local` |
| Cần logo | logo-design | `claude plugin install logo-design --marketplace kaankiziltug/logo-design-skill --scope local` |
| Cần ý tưởng, tên, cốt truyện, poster đỡ rập khuôn | antialgorithm | `claude plugin install antialgorithm --marketplace mankidev/antialgorithm --scope local` |

Tài liệu tạo bằng `new-project.ps1` (luôn có `CLAUDE.md`, `docs/ARCHITECTURE.md`, `docs/SPEC.md`):

| Dự án có | Thêm tham số | Tạo thêm trong `docs/` |
|---|---|---|
| Database, API, đăng nhập | `-Backend` | `DATABASE.md`, `API.md`, `SECURITY.md` |
| Giao diện | `-Frontend` | `DESIGN.md` |
| Sắp triển khai | `-Deploy` | `DEPLOYMENT.md` |
| Game có phong cách hình ảnh riêng | `-Game` | `ART-BIBLE.md` |

Prompt cho Claude chat (gửi kèm file này):

```text
Đây là wiki bộ kit của tôi và mô tả dự án: [dán mô tả hoặc docs/SPEC.md].
1. Chọn thứ cần cài thêm, tối đa 2, kèm lý do. Không cần thì nói không cần.
2. Với từng giai đoạn của dự án, chỉ ra skill nào nên gọi.
3. Đưa các lệnh cài để tôi chạy, và tham số nên dùng cho new-project.ps1.
4. Viết tối đa 3 dòng cho CLAUDE.md, chỉ khi có skill dễ bị bỏ sót hoặc trùng nhau.
Chỉ dùng thứ có trong wiki, trừ mục "Ứng viên chưa tích hợp". Thiếu gì thì ghi riêng, không tự bịa tên.
```

## Cần làm gì thì dùng gì

### Lên ý tưởng, chốt yêu cầu
| Việc | Skill | Kiểu | Plugin |
|---|---|---|---|
| Bị hỏi dồn để làm rõ kế hoạch | `grill-me` | ✋ | mattpocock-skills |
| Như trên, và ghi lại quyết định thành tài liệu | `grill-with-docs` | ✋ | mattpocock-skills |
| Biến cuộc trò chuyện thành spec | `to-spec` | ✋ | mattpocock-skills |
| Chia spec thành các task nhỏ | `to-tickets` | ✋ | mattpocock-skills |
| Tra cứu nguồn gốc, lưu kết quả vào repo | `research` | 🤖 | mattpocock-skills |

### System design
| Việc | Skill | Kiểu | Plugin |
|---|---|---|---|
| Thiết kế ranh giới module, interface | `codebase-design` | 🤖 | mattpocock-skills |
| Thống nhất thuật ngữ, ghi quyết định kiến trúc | `domain-modeling` | 🤖 | mattpocock-skills |
| Làm bản nháp để thử một ý thiết kế | `prototype` | 🤖 | mattpocock-skills |
| Vẽ sơ đồ kiến trúc, sequence, ERD, flowchart | `diagram-design` | 🤖 | diagram-design |

### Backend
| Việc | Skill | Kiểu | Plugin |
|---|---|---|---|
| Thêm hoặc sửa API endpoint | `api-endpoint` | 🤖 | kit-backend (tự viết) |

### Database
| Việc | Skill | Kiểu | Plugin |
|---|---|---|---|
| Thiết kế bảng, index, tìm query chậm (PostgreSQL) | `postgres-patterns` | 🤖 | kit-backend |
| Đổi cấu trúc bảng an toàn, đổi tên cột, chuyển dữ liệu | `database-migrations` | 🤖 | kit-backend |

### Security
| Việc | Skill | Kiểu | Plugin |
|---|---|---|---|
| Rà bảo mật: đăng nhập, input, secret, upload, API | `security-review` | 🤖 | kit-backend |

### Frontend
| Việc | Skill | Kiểu | Plugin |
|---|---|---|---|
| Rà 20 chi tiết UX nhỏ cho app mượt và chỉn chu hơn | `ui-polish` | 🤖 | kit-frontend (tự viết) |

### Game
| Việc | Skill | Kiểu | Plugin |
|---|---|---|---|
| Viết và review GDScript, tổ chức scene, signal (Godot 4) | `godot-patterns` | 🤖 | kit-game |
| Cài đặt Godot 3D kiểu PS1, import GLB, shader, chụp ảnh kiểm tra | `godot-3d-ps1` | 🤖 | kit-game (tự viết) |
| Viết script Blender dựng model, nội thất, prop low-poly | `ps1-modeling` | 🤖 | kit-game (tự viết) |
| Kiểm tra cảnh hoặc model bằng ảnh chụp trước khi báo xong | `ps1-scene-qa` | 🤖 | kit-game (tự viết) |

### Code nói chung
| Việc | Skill | Kiểu | Plugin |
|---|---|---|---|
| Giữ code ngắn, không làm thừa | `ponytail` | 🤖 | ponytail |
| Code theo spec hoặc task | `implement` | ✋ | mattpocock-skills |
| Viết test trước, code sau | `tdd` | 🤖 | mattpocock-skills |
| Tìm nguyên nhân bug khó, chạy chậm | `diagnosing-bugs` | 🤖 | mattpocock-skills |

### Review
| Việc | Skill | Kiểu | Plugin |
|---|---|---|---|
| Kiểm tra thay đổi có đúng spec và quy ước repo | `code-review` | 🤖 | mattpocock-skills |
| Kiểm tra lỗi logic, bảo mật, code thừa | `ponytail-review` | 🤖 | ponytail |
| Rà chất lượng cả repo | `ponytail-audit` | 🤖 | ponytail |
| Viết mô tả PR | `pr` | 🤖 | mattpocock-skills |

### Khác
| Việc | Skill | Kiểu | Plugin |
|---|---|---|---|
| Không biết nên dùng skill nào | `ask-matt` | ✋ | mattpocock-skills |
| Tóm tắt phiên để làm tiếp ở phiên mới | `handoff` | ✋ | mattpocock-skills |
| Học một khái niệm mới | `teach` | ✋ | mattpocock-skills |
| Viết skill mới, sửa CLAUDE.md | `writing-for-agents` | 🤖 | mattpocock-skills |

## Plugin

Số token là phần plugin chiếm sẵn trong **mỗi phiên**, do `claude plugin details <tên>` ước tính.

| Plugin | Nhóm | Mặc định | Token/phiên | Ghi chú |
|---|---|---|---|---|
| kit-backend | Backend, database, security | bật | ~260 | 1 skill tự viết, 3 skill lấy từ ECC |
| kit-frontend | Frontend | chưa cài | ~70 | Chỉ cài trong dự án có giao diện web/app |
| kit-game | Game | chưa cài | ~269 | Chỉ cài trong dự án game, xem README. 4 skill: 1 lấy từ ECC, 3 tự viết |
| mattpocock-skills | Quy trình, code | bật | ~1.170 | Mỗi repo chạy `setup-matt-pocock-skills` một lần |
| ponytail | Code | bật | ~560 | Có hook chạy đầu phiên, cần Node.js |
| diagram-design | System design | bật | ~460 | |
| understand-anything | Đọc hiểu repo | chưa cài | | Quét repo tốn nhiều quota |
| impeccable | Frontend, design | chưa cài | | Mỗi repo chạy `/impeccable init` |
| unslop | Frontend, design | chưa cài | ~170 | Sửa giao diện nhìn giống AI làm. Trùng impeccable, chỉ bật một |
| logo-design | Design | chưa cài | ~260 | Làm logo. Không thay việc tra nhãn hiệu |
| pixelfx | Game 2D | chưa cài | ~200 | Hiệu ứng pixel art, xuất được cho Godot |
| antialgorithm | Sáng tạo | chưa cài | ~160 | Tránh lựa chọn an toàn, na ná nhau khi nghĩ ý tưởng, tên, cốt truyện, poster. Script cần Python 3 |
| hyperframes | Video | chưa cài | | Cần FFmpeg |
| gstack | Quy trình | chưa cài | | Trùng mattpocock-skills, cần Bun |

### Cài riêng, không qua setup.ps1

| Công cụ | Nhóm | Cài bằng (PowerShell) | Ghi chú |
|---|---|---|---|
| Agent Reach | Tra cứu web, X, Reddit, YouTube | `uv tool install https://github.com/Panniantong/Agent-Reach/releases/latest/download/agent-reach.zip` rồi `agent-reach setup` | Không dùng `pip install agent-reach`, đó là dự án khác |
| Cloudflare security-audit | Security | Chạy trong thư mục dự án: `npx skills add https://github.com/cloudflare/security-audit-skill --skill security-audit -a claude-code` | **Rất tốn quota nếu quét cả repo.** Chỉ dùng kiểu diff review hoặc giới hạn một thư mục. Nên chạy trong container |
| Reanimate | Chép chuyển động từ web, video, GIF | Chạy trong thư mục dự án: `npx skills add NiazMorshed2007/reanimate -a claude-code` | Cần Bun, lần đầu tải khoảng 250 MB. Tác giả chưa thử trên Windows. Nhiều vòng nên tốn quota |
| ply2d (sprite-stacking) | Game 2D giả 3D | Chạy trong thư mục dự án: `npx skills add danielwh2/ply2d -a claude-code` | Vật thể pixel xoay được mọi góc, có sẵn script cho Godot 4. Cần Python 3, Pillow, NumPy. Không dùng cho game 3D |
| Claude-Mem | Nhớ giữa các phiên | `npx claude-mem install` | Bộ cài hỏi nơi xử lý ghi chú. Chạy nền, có thể tốn quota |

### Ứng viên chưa tích hợp (game 3D PS1)

Chưa nằm trong `setup.ps1`. Mới thấy trang giới thiệu, **chưa đọc SKILL.md và script**. Đọc kỹ rồi mới cài, và xem README của từng repo để biết lệnh cài đúng.

| Tên | Nguồn | Làm gì | Lưu ý |
|---|---|---|---|
| blender-image-to-3d | majidmanzarpour/blender-game-skills | Dựng asset theo giai đoạn, có `validate.py`, `export_delivery.py`, `roundtrip.py` chạy bằng `blender --background` | Mặc định hướng game asset PBR chung. Cần chỉnh texture về cỡ nhỏ kiểu PS1 |
| blender-asset-validation | ifBars/blender-agent-studio | Kiểm tra tam giác, UV, non-manifold, GLB, render nhiều góc | Có báo cáo cảnh báo của trình quét bảo mật trên một trang thứ ba, chưa xác minh. Đọc source trước |
| blender-agent-skills | EL4CTEO/blender-skills | Pipeline Blender 5.x kèm cổng kiểm tra | Chưa đọc |
| lowpoly-style | arjun988/blender-skills | Art direction PS1/PS2 | Quy tắc cấm bevel, xung đột với kiểu mềm. Chỉ tham khảo |
| PSX Retro Tools | fawkek (itch.io) | Addon bake texture nhỏ, dither, vertex snap | Addon dùng qua giao diện, chạy headless chưa xác minh |

## Dễ nhầm

- **`code-review` và `ponytail-review`:** cái đầu hỏi "có đúng yêu cầu không", cái sau hỏi "code có lỗi hay thừa không". Thường chỉ cần chạy một.
- **`grill-me` và `grill-with-docs`:** giống nhau, cái sau có ghi tài liệu.
- **`godot-patterns` và `godot-3d-ps1`:** cái đầu lo cách viết GDScript và tổ chức scene, cái sau lo cài đặt, shader, import model cho game 3D PS1. Dùng cùng nhau.
- **`ps1-modeling` và `ps1-scene-qa`:** cái đầu quy định cách dựng, cái sau bắt buộc nhìn ảnh trước khi báo xong. `ps1-modeling` gọi `ps1-scene-qa` ở cuối.

- **`reanimate` và `ui-polish`:** `reanimate` dựng lại một chuyển động có mẫu, `ui-polish` rà xem app đang thiếu gì.
- **`ui-polish` và `unslop`/`impeccable`:** `ui-polish` lo cảm giác khi dùng (tải, bấm, vuốt), hai cái kia lo vẻ ngoài. Dùng cùng nhau được: chỉnh vẻ ngoài trước, đánh bóng sau.
- **`security-review` và `security-audit`:** `security-review` là checklist nhẹ dùng hằng ngày. `security-audit` của Cloudflare soi sâu bằng nhiều agent, chỉ dùng trước khi ra mắt.
- **`security-review` và rule `security.md`:** rule luôn được nạp và chỉ nhắc điều cơ bản. Skill là bản kiểm tra đầy đủ, nên gọi trước khi merge phần đăng nhập, phân quyền, upload.

## Khi thêm hoặc bỏ skill, plugin

1. Sửa `setup.ps1` và chạy lại.
2. Thêm hoặc xóa dòng ở bảng tương ứng trong file này.
3. Xem tên skill và số token: `claude plugin details <tên>`
4. Commit, push để các máy khác cùng có.
