class_name Sfx
extends RefCounted
## Plays the sounds of assets/audio/sfx (made by tools/make_sfx.py). The players are children of `parent` and go with it.

const PATH := "res://assets/audio/sfx/%s.wav"


## Same loudness everywhere: screens, thoughts, things in her own hands. Gone when it is over.
static func play(parent: Node, id: String, volume_db: float = -6.0, pitch: float = 1.0) -> AudioStreamPlayer:
	var player := AudioStreamPlayer.new()
	player.stream = load(PATH % id)
	player.volume_db = volume_db
	player.pitch_scale = pitch
	player.finished.connect(player.queue_free)
	parent.add_child(player)
	player.play()
	return player


## From the place of `parent`, quieter further away.
static func play_at(parent: Node3D, id: String, volume_db: float = 0.0, pitch: float = 1.0) -> void:
	var player := AudioStreamPlayer3D.new()
	player.stream = load(PATH % id)
	player.volume_db = volume_db
	player.pitch_scale = pitch
	player.unit_size = 3.0
	player.finished.connect(player.queue_free)
	parent.add_child(player)
	player.play()


## Background, runs until it is stopped.
static func loop(parent: Node, id: String, volume_db: float) -> AudioStreamPlayer:
	var stream := load(PATH % id) as AudioStreamWAV
	stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
	stream.loop_end = int(stream.get_length() * stream.mix_rate)
	var player := AudioStreamPlayer.new()
	player.stream = stream
	player.volume_db = volume_db
	parent.add_child(player)
	player.play()
	return player
