class_name ChoicePanel
extends CanvasLayer
## Full-screen list of choices: a title, then one button and one line of text per choice.
## Mouse, arrow keys + Enter, or the number keys. Esc closes it without choosing, unless can_cancel is false.
## Usage: var panel := ChoicePanel.new(); add_child(panel); panel.open(title, options)

signal chosen(id: String)
## The panel is gone, with or without a choice.
signal closed

const TEXT_COLOR := Color(0.62, 0.62, 0.66)
const LOCKED_COLOR := Color(0.45, 0.45, 0.48)
const REFUSED_COLOR := Color(0.88, 0.55, 0.55)

var can_cancel: bool = true

var _options: Array = []
var _texts: Dictionary[int, Label] = {}
var _root: Control


func _init() -> void:
	layer = 3  # above the HUD (1, 2), below the fade of StoryFlow (10)


func is_open() -> bool:
	return _root != null


## options: dictionaries with "id", "label" and, if wanted, "text". "locked": words that answer a click, it cannot be chosen.
func open(title: String, options: Array) -> void:
	if is_open():
		return
	_options = options
	_texts.clear()
	_root = ColorRect.new()
	(_root as ColorRect).color = Color(0.0, 0.0, 0.0, 0.72)
	add_child(_root)
	_root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var center := CenterContainer.new()
	_root.add_child(center)
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var box := VBoxContainer.new()
	box.custom_minimum_size.x = 440.0
	center.add_child(box)
	box.add_child(_label(title, Color.WHITE))
	for i in options.size():
		var button := Button.new()
		button.text = "%d. %s" % [i + 1, options[i]["label"]]
		button.alignment = HORIZONTAL_ALIGNMENT_LEFT
		button.pressed.connect(_choose.bind(i))
		box.add_child(button)
		if options[i].has("locked"):
			button.add_theme_color_override("font_color", LOCKED_COLOR)
		if options[i].has("text") or options[i].has("locked"):
			_texts[i] = _label(options[i].get("text", ""), TEXT_COLOR)
			box.add_child(_texts[i])
		if i == 0:
			button.grab_focus()
	box.add_child(_label("Chuột, mũi tên + Enter hoặc phím số" + ("  ·  Esc: để sau" if can_cancel else ""), TEXT_COLOR))
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


## _input runs before the player, who would use Esc to free the mouse.
func _input(event: InputEvent) -> void:
	if not is_open() or not (event is InputEventKey) or not event.pressed or event.echo:
		return
	var number: int = event.keycode - KEY_1
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		if can_cancel:
			_close()
	elif number >= 0 and number < _options.size():
		get_viewport().set_input_as_handled()
		_choose(number)


func _choose(index: int) -> void:
	if not is_open():  # second click in the same frame
		return
	if _options[index].has("locked"):
		Sfx.play(self, "task_wrong", -8.0)
		_texts[index].text = _options[index]["locked"]
		_texts[index].add_theme_color_override("font_color", REFUSED_COLOR)
		return
	Sfx.play(self, "ui_select", 2.0)
	var id: String = _options[index]["id"]
	_close()
	chosen.emit(id)


func _close() -> void:
	_root.queue_free()
	_root = null
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	closed.emit()


func _label(text: String, color: Color) -> Label:
	var label := Label.new()
	label.text = text
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.add_theme_color_override("font_color", color)
	return label
