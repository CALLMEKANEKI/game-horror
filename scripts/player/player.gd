class_name Player
extends CharacterBody3D
## First-person controller. Builds its own collision, camera and interaction ray in code.

signal prompt_changed(text: String)

const NORMAL_FOV := 75.0
const EYE_HEIGHT := 1.6
## Metres from one footstep to the next.
const STRIDE := 1.25
const SPRINT_STRIDE := 1.7

@export var walk_speed: float = 3.0
@export var sprint_speed: float = 5.0
@export var mouse_sensitivity: float = 0.0025
@export var interact_distance: float = 1.3
@export var gravity: float = 14.0

var controls_enabled: bool = true
## On a chair: looks around and presses E, but does not walk.
var seated: bool = false

var _camera: Camera3D
var _ray: RayCast3D
var _pitch: float = 0.0
var _current: Node = null
var _last_prompt: String = ""
var _turning: Tween
var _walked: float = 0.0


func _ready() -> void:
	var shape := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.3
	capsule.height = 1.7
	shape.shape = capsule
	shape.position.y = 0.85
	add_child(shape)

	_camera = Camera3D.new()
	_camera.position.y = EYE_HEIGHT
	_camera.current = true
	add_child(_camera)

	_ray = RayCast3D.new()
	_ray.target_position = Vector3(0.0, 0.0, -interact_distance)
	_ray.collision_mask = 2
	_ray.collide_with_areas = false
	_camera.add_child(_ray)

	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		else:
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		return
	if not controls_enabled:
		return
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		rotate_y(-event.relative.x * mouse_sensitivity)
		_pitch = clampf(_pitch - event.relative.y * mouse_sensitivity, -1.45, 1.45)
		_camera.rotation.x = _pitch
	elif event.is_action_pressed("interact") and _current != null:
		_current.interact(self)


func _physics_process(delta: float) -> void:
	if seated:
		_update_interaction()
		return
	var input_dir := Vector2.ZERO
	var speed := walk_speed
	if controls_enabled:
		input_dir = Input.get_vector("move_left", "move_right", "move_forward", "move_back")
		if Input.is_action_pressed("sprint"):
			speed = sprint_speed
	var wish := (transform.basis * Vector3(input_dir.x, 0.0, input_dir.y)).normalized()
	velocity.x = wish.x * speed
	velocity.z = wish.z * speed
	if is_on_floor():
		velocity.y = 0.0
	else:
		velocity.y -= gravity * delta
	move_and_slide()
	if is_on_floor():
		_walked += Vector2(get_real_velocity().x, get_real_velocity().z).length() * delta
		if _walked > (STRIDE if speed <= walk_speed else SPRINT_STRIDE):
			_walked = 0.0
			Sfx.play(self, "footstep", -15.0, randf_range(0.9, 1.1))
	_update_interaction()


## Slides onto a chair. at: floor below the eyes. The chair has collision, so the body has none from here on.
func sit_down(at: Vector3, eye_height: float, seconds: float) -> void:
	_leave_floor(true)
	await rise(at, eye_height, seconds)


## In bed, without a way there. at: floor below the eyes.
func lie_down(at: Vector3, eye_height: float) -> void:
	_leave_floor(true)
	global_position = at
	_camera.position.y = eye_height


## Moves the eyes of somebody who sits or lies.
func rise(at: Vector3, eye_height: float, seconds: float) -> void:
	var tween := create_tween().set_parallel()
	tween.tween_property(self, "global_position", at, seconds).set_trans(Tween.TRANS_SINE)
	tween.tween_property(_camera, "position:y", eye_height, seconds).set_trans(Tween.TRANS_SINE)
	await tween.finished


## Back on her feet where she is now: walks and collides again.
func get_up() -> void:
	_leave_floor(false)


func _leave_floor(away: bool) -> void:
	seated = away
	velocity = Vector3.ZERO
	(find_children("*", "CollisionShape3D", false, false)[0] as CollisionShape3D).disabled = away


func make_current() -> void:
	_camera.make_current()


## Where the eyes are, before any leaning.
func eye_position() -> Vector3:
	return global_position + Vector3.UP * _camera.position.y


## A point straight ahead. look_at_point() with it brings this view back.
func look_point() -> Vector3:
	return _camera.global_position - _camera.global_basis.z * 5.0


## Turns to a point by itself (conversations, cutscenes). fov: vertical, smaller = zoomed in.
func look_at_point(point: Vector3, seconds: float, fov: float = NORMAL_FOV) -> void:
	var way := point - eye_position()
	var from := Vector3(rotation.y, _pitch, _camera.fov)
	var to := Vector3(from.x + angle_difference(from.x, atan2(-way.x, -way.z)), atan2(way.y, Vector2(way.x, way.z).length()), fov)
	if _turning != null:
		_turning.kill()
	if seconds <= 0.0:
		_face(to)
		return
	_turning = create_tween()
	_turning.tween_method(_face, from, to, seconds).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)


## yaw, pitch (radians), fov (degrees)
func _face(look: Vector3) -> void:
	rotation.y = look.x
	_pitch = look.y
	_camera.rotation.x = look.y
	_camera.fov = look.z


func current_prompt() -> String:
	return _last_prompt


func _is_wall_between() -> bool:
	var query := PhysicsRayQueryParameters3D.create(_camera.global_position, _ray.get_collision_point(), 1, [get_rid()])
	return not get_world_3d().direct_space_state.intersect_ray(query).is_empty()


func _update_interaction() -> void:
	var hit: Object = _ray.get_collider()
	if hit != null and hit.has_method("interact") and not (hit is Interactable and hit.needs_sight and _is_wall_between()):
		_current = hit as Node
	else:
		_current = null
	var text := ""
	if _current != null and _current.has_method("get_prompt"):
		text = _current.get_prompt()
	if text != _last_prompt:
		_last_prompt = text
		prompt_changed.emit(text)