class_name Ps1Hud
extends Node
## Full-screen PS1 post effect plus the "[E] ..." interaction prompt.
## Usage: var hud := Ps1Hud.new(); add_child(hud); player.prompt_changed.connect(hud.set_prompt)

const PS1_POST: Shader = preload("res://shaders/ps1_post.gdshader")

## Set to false before add_child() to skip the post effect (debugging).
var enable_post: bool = true

var _prompt_label: Label
var _ui_layer: CanvasLayer
var _goals: PanelContainer


func _ready() -> void:
	if enable_post:
		var post_layer := CanvasLayer.new()
		post_layer.layer = 1
		add_child(post_layer)
		var post := ColorRect.new()
		post.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var mat := ShaderMaterial.new()
		mat.shader = PS1_POST
		post.material = mat
		post_layer.add_child(post)
		# Anchors only make sense once the control is in the tree.
		post.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	var ui_layer := CanvasLayer.new()
	ui_layer.layer = 2
	_ui_layer = ui_layer
	add_child(ui_layer)
	_prompt_label = Label.new()
	_prompt_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	ui_layer.add_child(_prompt_label)
	_prompt_label.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	_prompt_label.offset_top = -48.0
	_prompt_label.offset_bottom = -16.0


func set_prompt(text: String) -> void:
	if _prompt_label != null:
		_prompt_label.text = text


## Small list at the top left of what to do now. done: how many of them, from the top, are finished.
func set_goals(goals: Array[String], done: int = 0) -> void:
	if _goals != null:
		_goals.queue_free()
		_goals = null
	if goals.is_empty():
		return
	_goals = PanelContainer.new()
	var style := StyleBoxFlat.new()
	style.bg_color = Color(0.0, 0.0, 0.0, 0.55)
	style.set_content_margin_all(6.0)
	_goals.add_theme_stylebox_override("panel", style)
	_goals.position = Vector2(10.0, 10.0)
	var box := VBoxContainer.new()
	_goals.add_child(box)
	for i in goals.size():
		var label := Label.new()
		label.text = ("x  " if i < done else "-  ") + goals[i]
		label.add_theme_color_override("font_color", Color(0.5, 0.5, 0.54) if i < done else Color.WHITE)
		box.add_child(label)
	_ui_layer.add_child(_goals)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_F1:
		get_tree().change_scene_to_file("res://scenes/location_menu.tscn")
