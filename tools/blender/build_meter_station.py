#!/usr/bin/env python3
"""
Build a realistic gas meter and pressure-regulating (custody transfer) station
plus a small mainline block valve site, side by side.
Exports data/models/meter_station.glb plus a preview PNG.
"""

import os
import sys
import math
from pathlib import Path

# Add swo_lib to path if needed
sys.path.insert(0, str(Path(__file__).parent.parent / "swo_lib"))

import bpy
import bmesh
from mathutils import Vector, Matrix
from swo_lib import L  # Standard library for pipeline modeling

def create_pipe_segment(length, diameter, position=(0, 0, 0), rotation=(0, 0, 0)):
    """Create a straight pipe segment"""
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32,
        radius=diameter/2,
        depth=length,
        location=position,
        rotation=rotation
    )
    pipe = bpy.context.active_object
    pipe.name = f"Pipe_{diameter:.1f}m_x_{length:.1f}m"
    return pipe

def create_pipe_support(diameter, position=(0, 0, 0)):
    """Create a simple pipe support structure"""
    # Base plate
    bpy.ops.mesh.primitive_cube_add(size=0.5, location=(position[0], position[1], 0.25))
    base = bpy.context.active_object
    base.name = "PipeSupport_Base"
    base.scale.z = 0.1

    # Support legs
    for i in range(4):
        angle = math.radians(i * 90)
        leg_pos = (
            position[0] + math.cos(angle) * 0.3,
            position[1] + math.sin(angle) * 0.3,
            0.25
        )
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=8,
            radius=0.03,
            depth=0.5,
            location=(leg_pos[0], leg_pos[1], 0.25)
        )
        leg = bpy.context.active_object
        leg.name = f"PipeSupport_Leg_{i}"
        leg.rotation_euler.z = angle

    return base

def create_meter_run(position=(0, 0, 0)):
    """Create one meter run with pipe, supports, and meter body"""
    # Pipe diameter and length
    PIPE_DIAMETER = 0.4  # ESTIMATE - typical meter run diameter
    PIPE_LENGTH = 12     # ESTIMATE - typical meter run length

    # Create pipe segment
    pipe = create_pipe_segment(
        length=PIPE_LENGTH,
        diameter=PIPE_DIAMETER,
        position=(position[0], position[1], PIPE_DIAMETER/2),
        rotation=(0, 0, 0)
    )

    # Create pipe supports (every 3m)
    for i in range(4):  # Supports at 0, 3, 6, 9, 12m
        support_pos = (
            position[0] + i * 3,
            position[1],
            PIPE_DIAMETER/2
        )
        create_pipe_support(
            diameter=PIPE_DIAMETER,
            position=support_pos
        )

    # Create meter body (simplified as a box with sensor)
    bpy.ops.mesh.primitive_cube_add(
        size=0.8,
        location=(position[0] + PIPE_LENGTH/2, position[1], PIPE_DIAMETER/2 + 0.3)
    )
    meter_body = bpy.context.active_object
    meter_body.name = "Meter_Body"
    meter_body.scale.z = 0.5

    # Create sensor box
    bpy.ops.mesh.primitive_cube_add(
        size=0.3,
        location=(position[0] + PIPE_LENGTH/2, position[1] + 0.4, PIPE_DIAMETER/2 + 0.6)
    )
    sensor = bpy.context.active_object
    sensor.name = "Meter_Sensor"
    sensor.scale.z = 0.2

    # Create flow conditioner flange (simplified)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16,
        radius=PIPE_DIAMETER/2 + 0.05,
        depth=0.1,
        location=(position[0] + PIPE_LENGTH/4, position[1], PIPE_DIAMETER/2)
    )
    flange = bpy.context.active_object
    flange.name = "Flow_Conditioner_Flange"

    # Create isolation valves (simplified as small cylinders)
    for end in ["Start", "End"]:
        valve_pos = (
            position[0] + (0 if end == "Start" else PIPE_LENGTH),
            position[1],
            PIPE_DIAMETER/2
        )
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=16,
            radius=PIPE_DIAMETER/3,
            depth=0.3,
            location=valve_pos
        )
        valve = bpy.context.active_object
        valve.name = f"Isolation_Valve_{end}"

    return pipe

def create_meter_station():
    """Create the complete meter station with 3 parallel meter runs"""
    # Clear existing objects
    bpy.ops.wm.read_factory_settings(use_empty=True)

    # Create ground plane
    bpy.ops.mesh.primitive_plane_add(size=50, location=(0, 0, -0.1))
    ground = bpy.context.active_object
    ground.name = "Ground"
    ground.scale.y = 35

    # Create 3 parallel meter runs spaced 2m apart
    for i in range(3):
        x_pos = -4 + i * 2  # Centered around origin
        create_meter_run(position=(x_pos, 0, 0))

    # Set up camera and lighting
    bpy.ops.object.camera_add(location=(0, -15, 5))
    camera = bpy.context.active_object
    camera.rotation_euler = (math.radians(60), 0, 0)

    bpy.ops.object.light_add(type='SUN', location=(10, 10, 10))

    # Set up render settings
    bpy.context.scene.render.engine = 'CYCLES'
    bpy.context.scene.cycles.samples = 64
    bpy.context.scene.render.image_settings.file_format = 'PNG'

def export_model():
    """Export the model as GLB and PNG"""
    # Create output directory if needed
    output_dir = Path(__file__).parent.parent / "data" / "models"
    output_dir.mkdir(parents=True, exist_ok=True)

    # Export GLB
    glb_path = output_dir / "meter_station.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(glb_path),
        export_format='GLB',
        export_yup=True,
        export_apply=True
    )

    # Export PNG preview
    png_path = output_dir / "meter_station_preview.png"
    bpy.context.scene.render.filepath = str(png_path)
    bpy.ops.render.render(write_still=True)

    # Print triangle count
    total_triangles = sum(obj.data.polygons.total for obj in bpy.data.objects if obj.type == 'MESH')
    print(f"Exported {glb_path} with {total_triangles} triangles")

if __name__ == "__main__":
    create_meter_station()
    export_model()
