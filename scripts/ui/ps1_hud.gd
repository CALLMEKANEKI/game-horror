class_name Ps1Hud
extends Node
## Full-screen PS1 post effect plus the "[E] ..." interaction prompt.
## Usage: var hud := Ps1Hud.new(); add_child(hud); player.prompt_changed.connect(hud.set_prompt)

const PS1_POST: Shader = preload("res://shaders/ps1_post.gdshader")

## Set to false before add_child() to skip the post effect (debugging).
var enable_post: bool = true

var _prompt_label: Label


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


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_F1:
		get_tree().change_scene_to_file("res://scenes/location_menu.tscn")
