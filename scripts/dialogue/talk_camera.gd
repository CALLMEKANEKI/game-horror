class_name TalkCamera
extends Node
## Holds the view still during a conversation and turns it to whoever speaks. People close enough to fit in one picture
## are shown together, from one fixed angle. Thoughts do not move the view, and lines without a listener (alone) leave it free.
## Usage: var talk := TalkCamera.new(box, view); add_child(talk); talk.people = {"Kaine": kaine}
##
## view: Player or SeatedView, both have look_at_point() and controls_enabled.
## A line with "zoom": "Kaine" looks at that person through a longer lens; the next line goes back.

const TURN_SECONDS := 0.4
## Widest angle between two people who are still shown together, degrees.
const WIDE_ANGLE := 80.0
const ZOOM_FOV := 24.0

## Name in the dialogue file -> Actor or any Node3D.
var people: Dictionary[String, Node3D] = {}
## Where "zoom" looks when it is not the same place: people may be looked at a little lower, a close picture needs the face.
var faces: Dictionary[String, Node3D] = {}
var enabled: bool = true
## How far below the faces the shared picture is centred, degrees: what stands in front of them stays above the text.
var wide_lower_deg: float = 0.0

var _view: Node3D
var _speakers: Array[String] = []
var _active: bool = false
var _wide: bool = false
var _looked: bool = false
var _zoomed: bool = false
var _before: Vector3
var _was_free: bool = true


func _init(box: DialogueBox, view: Node3D) -> void:
	_view = view
	box.started.connect(_on_started)
	box.line_shown.connect(_on_line_shown)
	box.ended.connect(_on_ended)


static func point_of(person: Node3D) -> Vector3:
	return (person as Actor).head_position() if person is Actor else person.global_position


func _on_started(lines: Array) -> void:
	_speakers.clear()
	_collect(lines)
	_active = enabled and not _speakers.is_empty()
	if not _active:
		return
	_was_free = _view.controls_enabled
	_view.controls_enabled = false
	_looked = false
	_wide = false
	if _speakers.size() > 1:
		_show_all()


func _collect(lines: Array) -> void:
	for line: Dictionary in lines:
		if line.has("choice"):
			for option: Dictionary in line["choice"]["options"]:
				_collect(option.get("lines", []))
		elif people.has(line["who"]) and not line.get("thought", false) and not _speakers.has(line["who"]):
			_speakers.append(line["who"])


func _show_all() -> void:
	var eye: Vector3 = _view.eye_position()
	var middle := Vector3.ZERO
	for who in _speakers:
		middle += (point_of(people[who]) - eye).normalized()
	for a in _speakers:
		for b in _speakers:
			if rad_to_deg(_flat(point_of(people[a]) - eye).angle_to(_flat(point_of(people[b]) - eye))) > WIDE_ANGLE:
				return
	_wide = true
	middle = middle.normalized() + Vector3.DOWN * tan(deg_to_rad(wide_lower_deg))
	_view.look_at_point(eye + middle, TURN_SECONDS)


static func _flat(way: Vector3) -> Vector2:
	return Vector2(way.x, way.z)


func _on_line_shown(line: Dictionary) -> void:
	if not _active:
		return
	var zoom: String = line.get("zoom", "")
	if people.has(zoom):
		_before = _view.look_point()
		_zoomed = true
		_view.look_at_point(point_of(faces.get(zoom, people[zoom])), TURN_SECONDS * 2.0, ZOOM_FOV)
		return
	if _zoomed:
		_zoomed = false
		_view.look_at_point(_before, TURN_SECONDS)
	if _wide or line.get("thought", false):
		return
	if people.has(line["who"]):
		_look(line["who"])
	elif not _looked:                       # the player speaks first: look at the one spoken to
		_look(_speakers[0])


func _look(who: String) -> void:
	_looked = true
	_view.look_at_point(point_of(people[who]), TURN_SECONDS)


func _on_ended() -> void:
	if not _active:
		return
	_active = false
	if _zoomed:
		_zoomed = false
		_view.look_at_point(_before, TURN_SECONDS)
	_view.controls_enabled = _was_free
