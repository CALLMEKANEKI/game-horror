class_name Player
extends CharacterBody3D
## First-person controller. Builds its own collision, camera and interaction ray in code.

signal prompt_changed(text: String)

@export var walk_speed: float = 3.0
@export var sprint_speed: float = 5.0
@export var mouse_sensitivity: float = 0.0025
@export var interact_distance: float = 1.3
@export var gravity: float = 14.0

var controls_enabled: bool = true

var _camera: Camera3D
var _ray: RayCast3D
var _pitch: float = 0.0
var _current: Node = null
var _last_prompt: String = ""


func _ready() -> void:
	var shape := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.3
	capsule.height = 1.7
	shape.shape = capsule
	shape.position.y = 0.85
	add_child(shape)

	_camera = Camera3D.new()
	_camera.position.y = 1.6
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
	_update_interaction()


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