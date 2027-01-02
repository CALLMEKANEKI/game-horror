extends SceneTree
## Makes assets/textures/nightmare/window_past.png, the picture in the window of the nightmare: the last look of flashback 2.
## Run it again when the end of flashback 2 changes, then import.
##
## godot_console --path . --disable-vsync --fixed-fps 60 -s res://tools/capture_window.gd

const SCENE := "res://scenes/ch1_b/flashback_2.tscn"
const OUT := "res://assets/textures/nightmare/window_past.png"
const SIZE := Vector2i(320, 180)


func _initialize() -> void:
	change_scene_to_file(SCENE)
	await scene_changed
	var s := current_scene
	var smiling := [false]
	var last: Array = s._lines["smile"]
	s._box.started.connect(func(lines: Array) -> void: smiling[0] = lines == last)
	while not smiling[0]:
		if s._box.is_playing():
			s._box._advanced.emit()
		await process_frame
	for layer: CanvasLayer in s.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	for i in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	var image := root.get_texture().get_image()
	image.resize(SIZE.x, SIZE.y, Image.INTERPOLATE_BILINEAR)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT.get_base_dir()))
	print("WINDOW: ", error_string(image.save_png(ProjectSettings.globalize_path(OUT))))
	quit()
