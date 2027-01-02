class_name MirrorView
extends Node3D
## Beatrice in front of her mirror, seen from outside. The node stands where she stands; she looks along its +Z.
## Mouse or WASD: turn around her. F: face. Wheel: zoom. E or Esc: back.

signal closed

const HINT := "Chuột / WASD: xoay  ·  F: cận mặt  ·  Lăn chuột: phóng to, thu nhỏ  ·  E: thôi"
const MODEL := "beatrice_%s"
const BODY_HEIGHT := 0.88
const FACE_HEIGHT := 1.53
const BODY_ZOOM := Vector2(0.9, 1.4)        # nearest and furthest distance of the camera
const FACE_ZOOM := Vector2(0.38, 0.7)
const TURN_SPEED := 1.8
const MOUSE := 0.006

var _camera: Camera3D
var _who: Actor
var _yaw: float = 0.0
var _pitch: float = 0.0
var _distance: float = BODY_ZOOM.y
var _face: bool = false
var _layer: CanvasLayer


static func has_model(outfit: String) -> bool:
	return ResourceLoader.exists("res://assets/models/%s.glb" % MODEL % outfit)


func is_open() -> bool:
	return _who != null


func open(outfit: String) -> void:
	if is_open():
		return
	_who = Actor.create(MODEL % outfit)
	add_child(_who)
	_who.play("idle")
	_camera = Camera3D.new()
	_camera.fov = 76.0
	add_child(_camera)
	_camera.make_current()
	_layer = CanvasLayer.new()
	_layer.layer = 2
	add_child(_layer)
	var label := Label.new()
	label.text = HINT
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_layer.add_child(label)
	label.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	label.offset_top = -30.0
	label.offset_bottom = -8.0
	_yaw = 0.0
	_pitch = 0.0
	_show_face(false)


func _close() -> void:
	_who.queue_free()
	_who = null
	_camera.queue_free()
	_layer.queue_free()
	closed.emit()


func _show_face(on: bool) -> void:
	_face = on
	_distance = _zoom().y
	_place()


func _zoom() -> Vector2:
	return FACE_ZOOM if _face else BODY_ZOOM


func _place() -> void:
	_pitch = clampf(_pitch, -0.25, 0.7)
	var middle := Vector3(0.0, FACE_HEIGHT if _face else BODY_HEIGHT, 0.0)
	_camera.position = middle + Vector3(sin(_yaw) * cos(_pitch), sin(_pitch), cos(_yaw) * cos(_pitch)) * _distance
	_camera.look_at_from_position(to_global(_camera.position), to_global(middle))


func _process(delta: float) -> void:
	if not is_open():
		return
	var way := Input.get_vector("move_left", "move_right", "move_back", "move_forward")
	if way != Vector2.ZERO:
		_yaw += way.x * TURN_SPEED * delta
		_pitch += way.y * TURN_SPEED * delta
		_place()


## _input runs before the player, so E and Esc do nothing else.
func _input(event: InputEvent) -> void:
	if not is_open() or event.is_echo():
		return
	if event is InputEventMouseMotion:
		_yaw -= event.relative.x * MOUSE
		_pitch += event.relative.y * MOUSE
		_place()
	elif event is InputEventMouseButton and event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		_distance = clampf(_distance * (0.92 if event.button_index == MOUSE_BUTTON_WHEEL_UP else 1.08), _zoom().x, _zoom().y)
		_place()
	elif event is InputEventKey and event.pressed and event.physical_keycode == KEY_F:
		_show_face(not _face)
	elif event.is_action_pressed("interact") or event.is_action_pressed("ui_cancel"):
		_close()
	else:
		return
	get_viewport().set_input_as_handled()
