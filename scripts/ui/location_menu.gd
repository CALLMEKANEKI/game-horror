extends Control
## Plays Chapter 1 from the start or from the save, or opens any location scene on its own. F1 inside any scene comes back here.

const EXTRA := {
	"res://scenes/ch1_b/beatrice_room.tscn": "L02 Căn hộ Beatrice",
	"res://scenes/shared/car_interior.tscn": "L04 Nội thất xe",
	"res://scenes/ch1_b/office_day.tscn": "L01 Ngày 1: làm việc ở văn phòng",
	"res://scenes/ch1_b/evening_drive.tscn": "L04 Ngày 1: trên xe, ác mộng, đón Alice",
	"res://scenes/ch1_b/family_dinner.tscn": "L05 Ngày 1: bữa tối ở nhà bố mẹ",
	"res://scenes/ch1_b/drive_home.tscn": "L04 Ngày 1: đưa Alice và Beatrice về",
	"res://scenes/ch1_b/flashback_1.tscn": "L05 Flashback 1: nghe lén dưới bếp",
	"res://scenes/ch1_b/flashback_2.tscn": "L05 Flashback 2: cái tát",
	"res://scenes/ch1_b/nightmare.tscn": "L26 Ác mộng đêm ngày 2",
	"res://scenes/ch1_b/kai_drinks.tscn": "L03 Ngày 3: uống rượu với Kai",
}


func _ready() -> void:
	StoryFlow.stop()
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	var bg := ColorRect.new()
	bg.color = Color(0.06, 0.06, 0.08)
	add_child(bg)
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	var scroll := ScrollContainer.new()
	add_child(scroll)
	scroll.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var box := VBoxContainer.new()
	box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(box)

	var play := Button.new()
	play.name = "Play"
	play.text = "CHƠI MỚI: CHƯƠNG 1"
	play.pressed.connect(StoryFlow.start)
	box.add_child(play)
	play.grab_focus()
	var saved := StoryFlow.saved_step()
	if saved >= 0:
		var resume := Button.new()
		resume.name = "Continue"
		resume.text = "CHƠI TIẾP (ngày %d)" % StoryFlow.STEPS[saved]["day"]
		resume.pressed.connect(StoryFlow.resume)
		box.add_child(resume)
		resume.grab_focus()

	var days_title := Label.new()
	days_title.text = "  CHỌN NGÀY  (chơi mới từ ngày đó, ghi đè bản lưu)"
	box.add_child(days_title)
	var row := HBoxContainer.new()
	box.add_child(row)
	var days := StoryFlow.days()
	for day in days:
		var b := Button.new()
		b.name = "Day%d" % day
		b.text = "NGÀY %d" % day
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.pressed.connect(StoryFlow.start.bind(days[day]))
		row.add_child(b)

	var title := Label.new()
	title.text = "  CHỌN BỐI CẢNH  (F1 trong game = quay lại đây)"
	box.add_child(title)

	var entries: Array = []
	for path in EXTRA:
		entries.append([EXTRA[path], path])
	var dir := DirAccess.open("res://data/locations")
	if dir != null:
		for f in dir.get_files():
			if f.ends_with(".json"):
				var id := f.get_basename()
				var cfg: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://data/locations/" + f))
				var label := id
				if typeof(cfg) == TYPE_DICTIONARY and cfg.get("title", "") != "":
					label = "%s" % cfg["title"]
				entries.append([label, "res://scenes/locations/%s.tscn" % id])
	entries.sort_custom(func(a, b): return a[0] < b[0])
	for e in entries:
		var b := Button.new()
		b.text = String(e[0])
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.pressed.connect(_open.bind(String(e[1])))
		box.add_child(b)


func _open(path: String) -> void:
	get_tree().change_scene_to_file(path)
