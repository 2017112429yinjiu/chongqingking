"""Encode the ordered Godot frame captures at their sampled rate (30 fps)."""
from pathlib import Path
import sys
import bpy

frames_dir, output = map(Path, sys.argv[sys.argv.index("--")+1:])
frames = sorted(frames_dir.glob("*.jpg"))
assert frames, "No native captures"
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 30
scene.frame_start, scene.frame_end = 1, len(frames)
editor = scene.sequence_editor_create()
strip = editor.sequences.new_image("In-game frames",str(frames[0]),1,1)
for image in frames[1:]:
    strip.elements.append(image.name)
strip.frame_final_duration = len(frames)
scene.render.resolution_x = strip.elements[0].orig_width
scene.render.resolution_y = strip.elements[0].orig_height
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = 'Standard'
scene.render.image_settings.file_format = 'FFMPEG'
scene.render.ffmpeg.format = 'MPEG4'
scene.render.ffmpeg.codec = 'H264'
scene.render.ffmpeg.constant_rate_factor = 'HIGH'
scene.render.ffmpeg.audio_codec = 'NONE'
scene.render.filepath = str(output)
bpy.ops.render.render(animation=True)
