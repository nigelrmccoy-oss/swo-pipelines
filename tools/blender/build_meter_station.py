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

import bpy
import bmesh
from mathutils import Vector, Matrix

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

def create_regulator_run(position=(0, 0, 0)):
    """Create a regulator run with pilot-operated regulator and line heater"""
    # Regulator housing (simplified)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16,
        radius=0.3,
        depth=0.8,
        location=(position[0], position[1], 0.4)
    )
    regulator = bpy.context.active_object
    regulator.name = "Regulator_Housing"

    # Pilot valve (small cylinder on top)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16,
        radius=0.1,
        depth=0.2,
        location=(position[0], position[1], 0.7)
    )
    pilot = bpy.context.active_object
    pilot.name = "Regulator_Pilot"

    # Line heater (fire-tube box with stack)
    bpy.ops.mesh.primitive_cube_add(
        size=8,
        location=(position[0] + 4, position[1], 1.25)
    )
    heater = bpy.context.active_object
    heater.name = "Line_Heater"
    heater.scale.z = 2.5

    # Heater stack
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=8,
        radius=0.2,
        depth=1.5,
        location=(position[0] + 4, position[1], 3)
    )
    stack = bpy.context.active_object
    stack.name = "Heater_Stack"

    return regulator

def create_odorant_tank_skid(position=(0, 0, 0)):
    """Create an odorant injection tank skid"""
    # Base skid frame
    bpy.ops.mesh.primitive_cube_add(
        size=2,
        location=(position[0], position[1], 0.5)
    )
    skid = bpy.context.active_object
    skid.name = "Odorant_Skid"
    skid.scale.z = 0.3

    # Tank (cylinder on skid)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=24,
        radius=0.5,
        depth=1.2,
        location=(position[0], position[1], 1.1)
    )
    tank = bpy.context.active_object
    tank.name = "Odorant_Tank"

    # Injection pump (small box on skid)
    bpy.ops.mesh.primitive_cube_add(
        size=0.4,
        location=(position[0] + 0.8, position[1], 0.7)
    )
    pump = bpy.context.active_object
    pump.name = "Odorant_Pump"

    return skid

def create_filter_separator(position=(0, 0, 0)):
    """Create a filter separator vessel"""
    # Main vessel (vertical cylinder)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=24,
        radius=1.0,
        depth=3.5,
        location=(position[0], position[1], 1.75)
    )
    vessel = bpy.context.active_object
    vessel.name = "Filter_Separator"

    # Support legs
    for i in range(4):
        angle = math.radians(i * 90 + 45)  # Offset from center
        leg_pos = (
            position[0] + math.cos(angle) * 1.2,
            position[1] + math.sin(angle) * 1.2,
            0.2
        )
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=8,
            radius=0.1,
            depth=1.5,
            location=leg_pos
        )
        leg = bpy.context.active_object
        leg.name = f"Separator_Leg_{i}"

    return vessel

def create_analyser_building(position=(0, 0, 0)):
    """Create a small analyser/meter building with antenna mast"""
    # Building base
    bpy.ops.mesh.primitive_cube_add(
        size=3,
        location=(position[0], position[1], 1.5)
    )
    building = bpy.context.active_object
    building.name = "Analyser_Building"
    building.scale.z = 2.5

    # Roof (pyramid shape)
    bpy.ops.mesh.primitive_cone_add(
        vertices=4,
        radius1=1.6,
        depth=1.5,
        location=(position[0], position[1], 3.75)
    )
    roof = bpy.context.active_object
    roof.name = "Analyser_Roof"
    roof.rotation_euler.x = math.radians(180)

    # Antenna mast
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=6,
        radius=0.05,
        depth=4,
        location=(position[0], position[1] + 1.3, 3)
    )
    mast = bpy.context.active_object
    mast.name = "Antenna_Mast"

    # Antenna dishes (small spheres)
    for i in range(2):
        dish_pos = (
            position[0],
            position[1] + 1.3,
            5 + i * 0.8
        )
        bpy.ops.mesh.primitive_uv_sphere_add(
            radius=0.2,
            location=dish_pos
        )
        dish = bpy.context.active_object
        dish.name = f"Antenna_Dish_{i}"

    return building

def create_block_valve_site(position=(0, 0, 0)):
    """Create a block valve site with mainline and accessories"""
    # Buried mainline (just show the riser)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16,
        radius=0.8,
        depth=0.3,
        location=(position[0], position[1], 0.15)
    )
    riser = bpy.context.active_object
    riser.name = "Mainline_Riser"

    # Gate valve with actuator
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16,
        radius=0.9,
        depth=1.2,
        location=(position[0], position[1], 1.8)
    )
    valve = bpy.context.active_object
    valve.name = "Gate_Valve"

    # Actuator housing
    bpy.ops.mesh.primitive_cube_add(
        size=0.8,
        location=(position[0] + 0.5, position[1], 2.4)
    )
    actuator = bpy.context.active_object
    actuator.name = "Valve_Actuator"
    actuator.scale.z = 0.6

    # Blowdown stacks (two small stacks)
    for i in range(2):
        stack_pos = (
            position[0] + (i * 3 - 1.5),
            position[1] + 2,
            0.1
        )
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=8,
            radius=0.1,
            depth=2,
            location=stack_pos
        )
        stack = bpy.context.active_object
        stack.name = f"Blowdown_Stack_{i}"

    # Solar panel and RTU cabinet
    bpy.ops.mesh.primitive_cube_add(
        size=1.5,
        location=(position[0] + 2, position[1] + 3, 1)
    )
    cabinet = bpy.context.active_object
    cabinet.name = "RTU_Cabinet"
    cabinet.scale.z = 1.5

    # Solar panel (tilted)
    bpy.ops.mesh.primitive_cube_add(
        size=2,
        location=(position[0] + 3, position[1] + 3.5, 1.5)
    )
    panel = bpy.context.active_object
    panel.name = "Solar_Panel"
    panel.rotation_euler.x = math.radians(30)
    panel.scale.z = 0.1

    # Pipeline marker posts
    for i in range(4):
        post_pos = (
            position[0] + math.cos(math.radians(i * 90)) * 5,
            position[1] + math.sin(math.radians(i * 90)) * 5,
            0.1
        )
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=6,
            radius=0.05,
            depth=1.2,
            location=post_pos
        )
        post = bpy.context.active_object
        post.name = f"Marker_Post_{i}"

    return riser

def create_fence(pad_size=(50, 35), position=(0, 0, 0)):
    """Create a chain link fence around the pad"""
    # Fence posts (every 3m)
    posts = []
    for x in range(-int(pad_size[0]/2), int(pad_size[0]/2) + 1, 3):
        for y in [int(pad_size[1]/2), -int(pad_size[1]/2)]:
            post_pos = (position[0] + x, position[1] + y, 0.1)
            bpy.ops.mesh.primitive_cylinder_add(
                vertices=6,
                radius=0.08,
                depth=2.5,
                location=post_pos
            )
            post = bpy.context.active_object
            post.name = f"Fence_Post_{x}_{y}"
            posts.append(post)

    for y in range(-int(pad_size[1]/2), int(pad_size[1]/2) + 1, 3):
        for x in [int(pad_size[0]/2), -int(pad_size[0]/2)]:
            post_pos = (position[0] + x, position[1] + y, 0.1)
            bpy.ops.mesh.primitive_cylinder_add(
                vertices=6,
                radius=0.08,
                depth=2.5,
                location=post_pos
            )
            post = bpy.context.active_object
            post.name = f"Fence_Post_{x}_{y}"
            posts.append(post)

    # Fence mesh (simplified as a plane with holes)
    bpy.ops.mesh.primitive_plane_add(
        size=max(pad_size),
        location=(position[0], position[1], 2.4)
    )
    fence = bpy.context.active_object
    fence.name = "Fence_Mesh"
    fence.scale.x = pad_size[0]/max(pad_size)
    fence.scale.y = pad_size[1]/max(pad_size)

    return posts[0] if posts else None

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
    """Create the complete meter station with all components"""
    # Clear existing objects
    bpy.ops.wm.read_factory_settings(use_empty=True)

    # Create ground plane for meter station (50x35m)
    bpy.ops.mesh.primitive_plane_add(size=50, location=(0, 0, -0.1))
    ground = bpy.context.active_object
    ground.name = "Ground_Meter_Station"
    ground.scale.y = 35

    # Create 3 parallel meter runs spaced 2m apart (centered at origin)
    for i in range(3):
        x_pos = -4 + i * 2
        create_meter_run(position=(x_pos, 0, 0))

    # Create 2 regulator runs (one on each side of meter runs)
    create_regulator_run(position=(-10, 5, 0))
    create_regulator_run(position=(10, 5, 0))

    # Create odorant tank skid
    create_odorant_tank_skid(position=(-8, -6, 0))

    # Create filter separator
    create_filter_separator(position=(8, -6, 0))

    # Create analyser building
    create_analyser_building(position=(0, -12, 0))

    # Create block valve site 40m away
    bpy.ops.mesh.primitive_plane_add(size=15, location=(0, -25, -0.1))
    block_ground = bpy.context.active_object
    block_ground.name = "Ground_Block_Valve"
    block_ground.scale.y = 10/15  # 15x10m pad

    create_block_valve_site(position=(0, -25, 0))

    # Create fences
    create_fence(pad_size=(50, 35), position=(0, 0, 0))
    create_fence(pad_size=(15, 10), position=(0, -25, 0))

    # Set up camera and lighting
    bpy.ops.object.camera_add(location=(60, -70, 45))  # oblique view of both sites
    camera = bpy.context.active_object
    camera.rotation_euler = (math.radians(62), 0, math.radians(45))
    bpy.context.scene.camera = camera

    bpy.ops.object.light_add(type='SUN', location=(20, 20, 20))

    # Set up render settings
    bpy.context.scene.render.engine = 'BLENDER_WORKBENCH'
    bpy.context.scene.cycles.samples = 64
    bpy.context.scene.render.image_settings.file_format = 'PNG'

    # Add a ground material to all ground planes
    mat_ground = bpy.data.materials.new(name="Ground_Material")
    mat_ground.diffuse_color = (0.6, 0.5, 0.4, 1)  # Gravel color
    mat_ground.roughness = 0.8

    for obj in bpy.data.objects:
        if "Ground" in obj.name:
            if obj.data.materials:
                obj.data.materials[0] = mat_ground
            else:
                obj.data.materials.append(mat_ground)

def export_model():
    """Export the model as GLB and PNG"""
    # Get output paths from command line arguments
    args = sys.argv
    glb_path = None
    png_path = None

    argv = args[args.index("--") + 1:] if "--" in args else []
    for i in range(len(argv) - 1):
        if argv[i] == "--out":
            glb_path = argv[i + 1]
        elif argv[i] == "--preview":
            png_path = argv[i + 1]

    # Default paths if not provided
    if glb_path is None:
        glb_path = "data/models/meter_station.glb"
    if png_path is None:
        png_path = "data/models/previews/meter_station.png"
    glb_path = os.path.abspath(glb_path)
    png_path = os.path.abspath(png_path)

    # Create output directories if needed
    Path(glb_path).parent.mkdir(parents=True, exist_ok=True)
    Path(png_path).parent.mkdir(parents=True, exist_ok=True)

    # Export GLB
    bpy.ops.export_scene.gltf(
        filepath=str(glb_path),
        export_format='GLB',
        export_yup=True,
        export_apply=True
    )

    # Export PNG preview
    bpy.context.scene.render.filepath = str(png_path)
    bpy.ops.render.render(write_still=True)

    # Print triangle count and warn if over budget
    total_triangles = sum(sum(len(p.vertices) - 2 for p in obj.data.polygons) for obj in bpy.data.objects if obj.type == 'MESH')
    print(f"Exported {glb_path} with {total_triangles} triangles")

    if total_triangles > 75000:
        print(f"WARNING: Triangle count {total_triangles} exceeds budget of 75,000")

if __name__ == "__main__":
    create_meter_station()
    export_model()
