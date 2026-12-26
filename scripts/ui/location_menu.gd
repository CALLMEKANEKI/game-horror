extends Control
## Dev scene picker: every location scene in one list. F1 inside any location comes back here.

const EXTRA := {
	"res://scenes/ch1_b/beatrice_room.tscn": "L02 Căn hộ Beatrice",
	"res://scenes/shared/car_interior.tscn": "L04 Nội thất xe",
}


func _ready() -> void:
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
