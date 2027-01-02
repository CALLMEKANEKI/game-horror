class_name OfficeTask
extends CanvasLayer
## Data entry at the office: is the line on paper the same as the line on the screen?
## No time limit. A wrong answer repeats the line. Esc leaves the desk, the work stays where it was.
## Usage: var task := OfficeTask.new(); add_child(task); task.load_file(path); task.open()

signal finished
## The screen is gone, with the work done or not.
signal closed

const AFTER_SECONDS := 1.6          # how long a thought stays before the next line
const GREEN := Color(0.55, 0.85, 0.62)
const PALE := Color(0.62, 0.68, 0.64)
const WRONG := Color(0.95, 0.52, 0.42)

var line: int = 0

var _data: Dictionary = {}
var _root: Control
var _title: Label
var _cells: Array[Label] = []
var _note: Label
var _buttons: Array[Button] = []
var _busy: bool = false


func _init() -> void:
	layer = 3


## part: which list of lines. The work starts again at its first line.
func load_file(path: String, part: String = "lines") -> bool:
	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	var ok: bool = data is Dictionary and data.has_all(["title", "columns", part]) and data[part] is Array and not data[part].is_empty()
	if ok:
		for entry: Variant in data[part]:
			ok = ok and entry is Dictionary and entry.get("same") is bool
			for side: String in ["paper", "screen"]:
				ok = ok and entry.get(side) is Array and entry[side].size() == data["columns"].size()
	if not ok:
		push_error("OfficeTask: bad file %s, %s" % [path, part])
		return false
	_data = data
	_data["lines"] = data[part]
	line = 0
	return true


func is_open() -> bool:
	return _root != null


func is_done() -> bool:
	return not _data.is_empty() and line >= _data["lines"].size()


func open() -> void:
	if is_open() or _data.is_empty() or is_done():
		return
	_build()
	_show_line("")
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func answer(same: bool) -> void:
	if not is_open() or _busy:
		return
	var entry: Dictionary = _data["lines"][line]
	if same != entry["same"]:
		Sfx.play(self, "task_wrong", -16.0)
		_say("Sai. Xem lại dòng này.", WRONG)
		return
	Sfx.play(self, "task_ok", -4.0)
	line += 1
	var root := _root
	if entry.has("after"):
		_busy = true
		_say("(%s)" % entry["after"], PALE)
		for button in _buttons:
			button.disabled = true
		await get_tree().create_timer(AFTER_SECONDS).timeout
		_busy = false
	if _root != root:                       # she left the desk meanwhile
		return
	if is_done():
		Sfx.play(self, "task_done", -8.0)
		_close()
		finished.emit()
	else:
		_show_line("")


func _show_line(note: String) -> void:
	var entry: Dictionary = _data["lines"][line]
	_title.text = "%s    %d/%d" % [_data["title"], line + 1, _data["lines"].size()]
	Sfx.play(self, "paper", -2.0)
	var texts: Array = entry["paper"] + entry["screen"]
	for i in _cells.size():
		_cells[i].text = texts[i]
	for button in _buttons:
		button.disabled = false
	_buttons[0].grab_focus()
	_say(note, PALE)


func _say(text: String, color: Color) -> void:
	_note.text = text
	_note.add_theme_color_override("font_color", color)


func _build() -> void:
	_root = ColorRect.new()
	(_root as ColorRect).color = Color(0.015, 0.03, 0.025, 0.97)
	add_child(_root)
	_root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var center := CenterContainer.new()
	_root.add_child(center)
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 10)
	center.add_child(box)
	_title = _label("", GREEN)
	box.add_child(_title)
	var columns: Array = _data["columns"]
	var grid := GridContainer.new()
	grid.columns = columns.size() + 1
	grid.add_theme_constant_override("h_separation", 24)
	grid.add_theme_constant_override("v_separation", 8)
	box.add_child(grid)
	grid.add_child(_label("", PALE))
	for column: String in columns:
		grid.add_child(_label(column, PALE))
	_cells.clear()
	for row: String in ["Phiếu", "Máy"]:
		grid.add_child(_label(row, PALE))
		for i in columns.size():
			var cell := _label("", Color.WHITE)
			cell.custom_minimum_size.x = [110.0, 210.0, 110.0][i] if columns.size() == 3 else 120.0
			grid.add_child(cell)
			_cells.append(cell)
	var row_box := HBoxContainer.new()
	row_box.add_theme_constant_override("separation", 16)
	box.add_child(row_box)
	_buttons.clear()
	for text: String in ["1. Khớp", "2. Lệch"]:
		var button := Button.new()
		button.text = text
		button.custom_minimum_size.x = 150.0
		button.pressed.connect(answer.bind(_buttons.is_empty()))
		row_box.add_child(button)
		_buttons.append(button)
	_note = _label("", PALE)
	box.add_child(_note)
	box.add_child(_label("Chuột, mũi tên + Enter hoặc phím 1, 2  ·  Esc: rời bàn", PALE))


## _input runs before the player, who would use Esc to free the mouse.
func _input(event: InputEvent) -> void:
	if not is_open() or not (event is InputEventKey) or not event.pressed or event.echo:
		return
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		if not _busy:
			_close()
	elif event.keycode == KEY_1 or event.keycode == KEY_2:
		get_viewport().set_input_as_handled()
		answer(event.keycode == KEY_1)


func _close() -> void:
	_root.queue_free()
	_root = null
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	closed.emit()


func _label(text: String, color: Color) -> Label:
	var label := Label.new()
	label.text = text
	label.add_theme_color_override("font_color", color)
	return label
