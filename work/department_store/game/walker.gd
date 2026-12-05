extends CharacterBody3D

const WALK_SPEED := 4.1
const FAST_SPEED := 6.2

@onready var eye: Camera3D = $Eye


func _ready() -> void:
	var keys := {
		"walk_left": KEY_A, "walk_right": KEY_D,
		"walk_forward": KEY_W, "walk_back": KEY_S, "walk_fast": KEY_SHIFT,
	}
	for action: String in keys:
		InputMap.add_action(action)
		var key := InputEventKey.new()
		key.physical_keycode = keys[action]
		InputMap.action_add_event(action, key)
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		rotate_y(-event.relative.x * 0.0024)
		eye.rotation.x = clampf(eye.rotation.x - event.relative.y * 0.0024, -1.35, 1.35)
	elif event is InputEventKey and event.pressed and event.keycode == KEY_ESCAPE:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _physics_process(delta: float) -> void:
	var input := Input.get_vector("walk_left", "walk_right", "walk_forward", "walk_back")
	var direction := transform.basis * Vector3(input.x, 0, input.y)
	var speed := FAST_SPEED if Input.is_action_pressed("walk_fast") else WALK_SPEED
	velocity.x = direction.x * speed
	velocity.z = direction.z * speed
	velocity.y = minf(velocity.y, 0.0) if is_on_floor() else velocity.y - 20.0 * delta
	move_and_slide()
