class_name MessageScreen
extends CanvasLayer
## Chat on the computer screen, read from a part of a dialogue file. E, Enter, Space or a click: next message.
## Usage: await screen.play(lines, "Beatrice")

const BACK := Color(0.015, 0.03, 0.025, 0.97)
const MINE := Color(0.10, 0.25, 0.19)
const THEIRS := Color(0.13, 0.15, 0.17)
const PALE := Color(0.62, 0.68, 0.64)
const GREEN := Color(0.55, 0.85, 0.62)

## Somebody types before the message is there. E shows it at once.
const TYPING_SECONDS := 1.0
const HINT := "E: tiếp"

signal _advanced

var _root: Control


func _init() -> void:
	layer = 3


func is_open() -> bool:
	return _root != null


## me: whose messages stand on the right.
func play(lines: Array, me: String) -> void:
	_root = ColorRect.new()
	(_root as ColorRect).color = BACK
	add_child(_root)
	_root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 7)
	_root.add_child(box)
	box.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	box.offset_left = 100.0
	box.offset_right = -100.0
	box.offset_top = 14.0
	box.add_child(_label("TIN NHẮN", GREEN))
	var hint := _label(HINT, PALE)
	_root.add_child(hint)
	hint.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	hint.offset_left = 100.0
	hint.offset_top = -28.0
	for line: Dictionary in lines:
		var mine: bool = line["who"] == me
		if line != lines[0]:
			hint.text = "..." if mine else "%s đang nhập..." % line["who"]
			await _type(mine)
			hint.text = HINT
		box.add_child(_bubble(line, mine))
		Sfx.play(self, "msg_out" if mine else "msg_in", -7.0)
		await _advanced
	_root.queue_free()
	_root = null


## Her own keyboard is heard, his is not.
func _type(mine: bool) -> void:
	var keys: AudioStreamPlayer = Sfx.play(self, "typing", 5.0) if mine else null
	var wait := create_tween()
	wait.tween_callback(_advanced.emit).set_delay(TYPING_SECONDS)
	await _advanced
	wait.kill()
	if is_instance_valid(keys):
		keys.queue_free()


func _bubble(line: Dictionary, mine: bool) -> Control:
	var panel := PanelContainer.new()
	var style := StyleBoxFlat.new()
	style.bg_color = MINE if mine else THEIRS
	style.set_content_margin_all(5.0)
	panel.add_theme_stylebox_override("panel", style)
	panel.size_flags_horizontal = Control.SIZE_SHRINK_END if mine else Control.SIZE_SHRINK_BEGIN
	panel.add_child(_label(line["text"] if mine else "%s: %s" % [line["who"], line["text"]], Color.WHITE))
	return panel


func _input(event: InputEvent) -> void:
	if not is_open() or event.is_echo():
		return
	var click: bool = event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT
	if click or event.is_action_pressed("interact") or event.is_action_pressed("ui_accept"):
		get_viewport().set_input_as_handled()
		_advanced.emit()


func _label(text: String, color: Color) -> Label:
	var label := Label.new()
	label.text = text
	label.add_theme_color_override("font_color", color)
	return label
