#!/usr/bin/env python3
"""
Build a realistic natural gas compressor station for the SCADA game.
Exports: data/models/compressor_station.glb and preview PNG.
Triangle budget: 60k triangles.
"""

import os
import sys
import math
from pathlib import Path

# Add swo_lib to path if needed
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

try:
    import bpy
    from mathutils import Vector, Matrix
    import bmesh
except ImportError:
    print("This script must be run inside Blender")
    sys.exit(1)

# Constants
SITE_WIDTH = 180  # ESTIMATE
SITE_DEPTH = 120  # ESTIMATE
BUILDING_LENGTH = 45  # ESTIMATE
BUILDING_WIDTH = 20  # ESTIMATE
BUILDING_HEIGHT = 12  # ESTIMATE

# Clear existing objects
def clear_scene():
    """Remove all existing objects from the scene."""
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()

# Create materials
def create_materials():
    """Create necessary materials for the compressor station."""
    materials = {}

    # Metal cladding (building exterior)
    mat = bpy.data.materials.new(name="metal_cladding")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (0.7, 0.7, 0.65, 1)
        bsdf.inputs['Roughness'].default_value = 0.4
        bsdf.inputs['Metallic'].default_value = 0.8
    materials['metal_cladding'] = mat

    # Concrete (pads, fence)
    mat = bpy.data.materials.new(name="concrete")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (0.6, 0.55, 0.5, 1)
        bsdf.inputs['Roughness'].default_value = 0.7
    materials['concrete'] = mat

    # Pipe yellow
    mat = bpy.data.materials.new(name="pipe_yellow")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (0.9, 0.8, 0.1, 1)
        bsdf.inputs['Roughness'].default_value = 0.3
    materials['pipe_yellow'] = mat

    # Valve gray
    mat = bpy.data.materials.new(name="valve_gray")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (0.5, 0.5, 0.45, 1)
        bsdf.inputs['Roughness'].default_value = 0.5
    materials['valve_gray'] = mat

    # Building gray
    mat = bpy.data.materials.new(name="building_gray")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (0.6, 0.6, 0.55, 1)
        bsdf.inputs['Roughness'].default_value = 0.4
    materials['building_gray'] = mat

    # Generator green
    mat = bpy.data.materials.new(name="generator_green")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (0.3, 0.4, 0.25, 1)
        bsdf.inputs['Roughness'].default_value = 0.6
    materials['generator_green'] = mat

    # Gravel (yard surface)
    mat = bpy.data.materials.new(name="gravel")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (0.4, 0.35, 0.25, 1)
        bsdf.inputs['Roughness'].default_value = 0.8
    materials['gravel'] = mat

    return materials

# Create compressor building
def create_compressor_building(materials):
    """Create the main compressor building with 3 turbine units."""
    # Main building structure
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, BUILDING_HEIGHT/2))
    building = bpy.context.active_object
    building.name = "compressor_building"
    building.scale = (BUILDING_LENGTH, BUILDING_WIDTH, BUILDING_HEIGHT)
    building.data.materials.clear()
    building.data.materials.append(materials['metal_cladding'])

    # Roof overhang
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, BUILDING_HEIGHT + 1))
    roof = bpy.context.active_object
    roof.name = "building_roof"
    roof.scale = (BUILDING_LENGTH * 1.1, BUILDING_WIDTH * 1.1, 0.5)
    roof.data.materials.clear()
    roof.data.materials.append(materials['metal_cladding'])

    # Create 3 air intake filter houses (one per turbine)
    for i in range(3):
        x_pos = -BUILDING_LENGTH/2 + BUILDING_LENGTH/4 * i
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x_pos, -BUILDING_WIDTH/2 + 2, 2))
        filter_house = bpy.context.active_object
        filter_house.name = f"filter_house_{i+1}"
        filter_house.scale = (5, 4, 5)  # ESTIMATE
        filter_house.data.materials.clear()
        filter_house.data.materials.append(materials['metal_cladding'])

        # Add louvres to filter house
        add_louvres(filter_house)

    # Create exhaust stacks (one per turbine)
    for i in range(3):
        x_pos = -BUILDING_LENGTH/2 + BUILDING_LENGTH/4 * i
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=32,
            radius=1.1,
            depth=18,
            location=(x_pos, 0, BUILDING_HEIGHT + 9)
        )
        stack = bpy.context.active_object
        stack.name = f"exhaust_stack_{i+1}"
        stack.rotation_euler.z = math.radians(90)
        stack.data.materials.clear()
        stack.data.materials.append(materials['metal_cladding'])

# Add louvres to a mesh object
def add_louvres(obj):
    """Add louvre details to a filter house."""
    bpy.ops.object.mode_set(mode='EDIT')
    bm = bmesh.from_edit_mesh(obj.data)

    # Create louvre slots on one face
    face = None
    for f in bm.faces:
        if abs(f.normal.z) > 0.9:  # Top or bottom face
            face = f
            break

    if face:
        # Add vertical louvre slots
        for x in range(3):
            for y in range(3):
                x_pos = -1 + (2/3)*x
                y_pos = -1 + (2/3)*y
                bpy.ops.mesh.primitive_plane_add(
                    size=0.2,
                    location=(obj.matrix_world @ Vector((x_pos, y_pos, 0)))
                )
                louvre = bpy.context.active_object
                louvre.scale.z = 0.1
                louvre.data.materials.clear()
                louvre.data.materials.append(bpy.data.materials.get('metal_cladding'))

    bpy.ops.object.mode_set(mode='OBJECT')

# Create aerial gas coolers
def create_aerial_coolers(materials):
    """Create a bank of 6 fin-fan cooler bays."""
    # Position coolers next to building (to the right)
    cooler_start_x = BUILDING_LENGTH/2 + 5
    cooler_start_y = -BUILDING_WIDTH/2 + 10

    for i in range(6):
        x_pos = cooler_start_x + (i % 3) * 14
        y_pos = cooler_start_y + (i // 3) * (-8)

        # Main cooler structure (deck)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x_pos, y_pos, 2.5))
        cooler = bpy.context.active_object
        cooler.name = f"cooler_bay_{i+1}"
        cooler.scale = (12, 4, 0.3)  # ESTIMATE
        cooler.data.materials.clear()
        cooler.data.materials.append(materials['metal_cladding'])

        # Support legs
        for j in range(4):
            leg_x = x_pos + (-6 if j < 2 else 6)
            leg_y = y_pos + (-2 if j % 2 == 0 else 2)
            bpy.ops.mesh.primitive_cylinder_add(
                vertices=8,
                radius=0.15,
                depth=4.7,
                location=(leg_x, leg_y, -2.35)
            )
            leg = bpy.context.active_object
            leg.name = f"cooler_leg_{i+1}_{j+1}"
            leg.data.materials.clear()
            leg.data.materials.append(materials['metal_cladding'])

        # Add 2 fan shrouds per bay
        for j in range(2):
            fan_x = x_pos + (-4 if j == 0 else 4)
            bpy.ops.mesh.primitive_cylinder_add(
                vertices=32,
                radius=1.5,
                depth=0.5,
                location=(fan_x, y_pos, 5)
            )
            fan = bpy.context.active_object
            fan.name = f"cooler_fan_{i+1}_{j+1}"
            fan.rotation_euler.z = math.radians(90)
            fan.data.materials.clear()
            fan.data.materials.append(materials['metal_cladding'])

# Create inlet scrubbers
def create_scrubbers(materials):
    """Create 3 vertical scrubber vessels."""
    for i in range(3):
        x_pos = -40 + i * 15
        y_pos = -BUILDING_WIDTH/2 - 10

        # Scrubber vessel
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=32,
            radius=0.9,
            depth=7,
            location=(x_pos, y_pos, 3.5)
        )
        scrubber = bpy.context.active_object
        scrubber.name = f"scrubber_{i+1}"
        scrubber.data.materials.clear()
        scrubber.data.materials.append(materials['metal_cladding'])

        # Concrete pad
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=32,
            radius=1.5,
            depth=0.3,
            location=(x_pos, y_pos, 0)
        )
        pad = bpy.context.active_object
        pad.name = f"scrubber_pad_{i+1}"
        pad.data.materials.clear()
        pad.data.materials.append(materials['concrete'])

# Create gravel yard surface
def create_gravel_yard():
    """Create the gravel surface for the compressor station yard."""
    bpy.ops.mesh.primitive_plane_add(
        size=1,
        location=(0, 0, 0.1)
    )
    yard = bpy.context.active_object
    yard.name = "gravel_yard"
    yard.scale = (SITE_WIDTH, SITE_DEPTH, 0.2)
    yard.data.materials.clear()
    if 'gravel' in bpy.data.materials:
        yard.data.materials.append(bpy.data.materials['gravel'])

# Create fence
# Create yard piping system
def create_yard_piping(materials):
    """Create the main piping headers and valves for the compressor station."""
    # Main suction header (from left fence to scrubbers)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32,
        radius=0.914/2,  # NPS 36 = 914 mm diameter
        depth=SITE_WIDTH - 20,
        location=(-SITE_WIDTH/2 + 10, -BUILDING_WIDTH/2 - 5, 0.5)
    )
    header = bpy.context.active_object
    header.name = "suction_header"
    header.rotation_euler.z = math.radians(90)
    header.data.materials.clear()
    header.data.materials.append(materials['pipe_yellow'])

    # Main discharge header (from compressors to coolers)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32,
        radius=0.914/2,
        depth=BUILDING_LENGTH + 20,
        location=(0, -BUILDING_WIDTH/2 - 5, 0.5)
    )
    header = bpy.context.active_object
    header.name = "discharge_header"
    header.rotation_euler.z = math.radians(90)
    header.data.materials.clear()
    header.data.materials.append(materials['pipe_yellow'])

    # Bypass line (top of building)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32,
        radius=0.614/2,  # NPS 24 = 614 mm diameter
        depth=BUILDING_LENGTH + 10,
        location=(0, BUILDING_WIDTH/2 + 5, BUILDING_HEIGHT + 2)
    )
    bypass = bpy.context.active_object
    bypass.name = "bypass_line"
    bypass.rotation_euler.z = math.radians(90)
    bypass.data.materials.clear()
    bypass.data.materials.append(materials['pipe_yellow'])

    # Create valves at key points
    valve_locations = [
        (-SITE_WIDTH/2 + 10, -BUILDING_WIDTH/2 - 5, 0.5),  # Fence tie-in
        (0, -BUILDING_WIDTH/2 + 5, 0.5),                    # Scrubber outlet
        (0, BUILDING_WIDTH/2 + 10, BUILDING_HEIGHT + 2),   # Bypass inlet
    ]

    for i, loc in enumerate(valve_locations):
        # Valve body
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=32,
            radius=0.4,
            depth=0.8,
            location=(loc[0], loc[1], loc[2] + 0.4)
        )
        valve = bpy.context.active_object
        valve.name = f"valve_{i+1}"
        valve.data.materials.clear()
        valve.data.materials.append(materials['valve_gray'])

        # Valve actuator (on top)
        bpy.ops.mesh.primitive_cube_add(
            size=1,
            location=(loc[0], loc[1], loc[2] + 1.5)
        )
        actuator = bpy.context.active_object
        actuator.name = f"valve_actuator_{i+1}"
        actuator.scale = (0.6, 0.4, 0.3)
        actuator.data.materials.clear()
        actuator.data.materials.append(materials['valve_gray'])

def create_pig_launcher_receiver(materials):
    """Create pig launcher and receiver at fence ends."""
    # Pig launcher (left side)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32,
        radius=1.2/2,  # ESTIMATE
        depth=10,      # ESTIMATE
        location=(-SITE_WIDTH/2 + 5, -BUILDING_WIDTH/2 - 15, 0.6)
    )
    launcher = bpy.context.active_object
    launcher.name = "pig_launcher"
    launcher.rotation_euler.z = math.radians(45)  # Angled off mainline
    launcher.data.materials.clear()
    launcher.data.materials.append(materials['pipe_yellow'])

    # Launcher closure door
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(-SITE_WIDTH/2 + 5, -BUILDING_WIDTH/2 - 15, 0.6)
    )
    door = bpy.context.active_object
    door.name = "launcher_door"
    door.scale = (0.3, 1.2, 1.2)
    door.rotation_euler.z = math.radians(45)
    door.data.materials.clear()
    door.data.materials.append(materials['valve_gray'])

    # Pig receiver (right side)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32,
        radius=1.2/2,  # ESTIMATE
        depth=10,      # ESTIMATE
        location=(SITE_WIDTH/2 - 5, -BUILDING_WIDTH/2 - 15, 0.6)
    )
    receiver = bpy.context.active_object
    receiver.name = "pig_receiver"
    receiver.rotation_euler.z = math.radians(-45)  # Angled off mainline
    receiver.data.materials.clear()
    receiver.data.materials.append(materials['pipe_yellow'])

    # Receiver closure door
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(SITE_WIDTH/2 - 5, -BUILDING_WIDTH/2 - 15, 0.6)
    )
    door = bpy.context.active_object
    door.name = "receiver_door"
    door.scale = (0.3, 1.2, 1.2)
    door.rotation_euler.z = math.radians(-45)
    door.data.materials.clear()
    door.data.materials.append(materials['valve_gray'])

def create_control_buildings(materials):
    """Create control/office building and electrical building."""
    # Control/office building (near compressor building)
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(BUILDING_LENGTH/2 + 5, -BUILDING_WIDTH/2 + 10, 3)
    )
    control_bldg = bpy.context.active_object
    control_bldg.name = "control_building"
    control_bldg.scale = (12, 8, 6)  # ESTIMATE
    control_bldg.data.materials.clear()
    control_bldg.data.materials.append(materials['building_gray'])

    # Roof
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(BUILDING_LENGTH/2 + 5, -BUILDING_WIDTH/2 + 10, 6)
    )
    roof = bpy.context.active_object
    roof.name = "control_roof"
    roof.scale = (13, 9, 0.5)
    roof.data.materials.clear()
    roof.data.materials.append(materials['building_gray'])

    # Electrical building (near fence)
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(BUILDING_LENGTH/2 + 5, SITE_DEPTH/2 - 8, 3)
    )
    elec_bldg = bpy.context.active_object
    elec_bldg.name = "electrical_building"
    elec_bldg.scale = (10, 6, 5)  # ESTIMATE
    elec_bldg.data.materials.clear()
    elec_bldg.data.materials.append(materials['building_gray'])

    # Electrical roof
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(BUILDING_LENGTH/2 + 5, SITE_DEPTH/2 - 8, 5)
    )
    roof = bpy.context.active_object
    roof.name = "electrical_roof"
    roof.scale = (11, 7, 0.5)
    roof.data.materials.clear()
    roof.data.materials.append(materials['building_gray'])

def create_blowdown_silencer(materials):
    """Create blowdown silencer stack."""
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32,
        radius=0.5,  # ESTIMATE
        depth=8,     # ESTIMATE
        location=(BUILDING_LENGTH/2 + 10, -SITE_DEPTH/2 + 15, 4)
    )
    silencer = bpy.context.active_object
    silencer.name = "blowdown_silencer"
    silencer.data.materials.clear()
    silencer.data.materials.append(materials['metal_cladding'])

def create_standby_generator(materials):
    """Create standby generator."""
    # Generator base
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(BUILDING_LENGTH/2 + 15, -SITE_DEPTH/2 + 8, 0.5)
    )
    base = bpy.context.active_object
    base.name = "generator_base"
    base.scale = (6, 4, 0.3)  # ESTIMATE
    base.data.materials.clear()
    base.data.materials.append(materials['concrete'])

    # Generator enclosure
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(BUILDING_LENGTH/2 + 15, -SITE_DEPTH/2 + 8, 2)
    )
    generator = bpy.context.active_object
    generator.name = "standby_generator"
    generator.scale = (5.5, 3.5, 3)  # ESTIMATE
    generator.data.materials.clear()
    generator.data.materials.append(materials['generator_green'])

def create_fuel_skid(materials):
    """Create fuel gas conditioning skid."""
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(BUILDING_LENGTH/2 + 8, -SITE_DEPTH/2 + 20, 1)
    )
    skid = bpy.context.active_object
    skid.name = "fuel_skid"
    skid.scale = (4, 3, 1.5)  # ESTIMATE
    skid.data.materials.clear()
    skid.data.materials.append(materials['metal_cladding'])

def create_light_poles():
    """Create 6 light poles around the site."""
    pole_locations = [
        (-SITE_WIDTH/2 + 10, -SITE_DEPTH/2 + 5, 0),
        (SITE_WIDTH/2 - 5, SITE_DEPTH/2 - 5, 0),
        (-SITE_WIDTH/2 + 5, SITE_DEPTH/2 - 5, 0),
        (SITE_WIDTH/2 - 5, SITE_DEPTH/2- 5, 0),
        (0, -SITE_DEPTH/2 + 10, 0),
        (0, SITE_DEPTH/2 - 10, 0)
    ]

    for i, loc in enumerate(pole_locations):
        # Light pole
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=8,
            radius=0.05,  # ESTIMATE
            depth=6,      # ESTIMATE
            location=(loc[0], loc[1], 3)
        )
        pole = bpy.context.active_object
        pole.name = f"light_pole_{i+1}"
        pole.data.materials.clear()
        if 'metal_cladding' in bpy.data.materials:
            pole.data.materials.append(bpy.data.materials['metal_cladding'])

        # Light fixture
        bpy.ops.mesh.primitive_cube_add(
            size=1,
            location=(loc[0], loc[1], 6)
        )
        light = bpy.context.active_object
        light.name = f"light_fixture_{i+1}"
        light.scale = (0.5, 0.3, 0.2)
        light.data.materials.clear()
        if 'metal_cladding' in bpy.data.materials:
            light.data.materials.append(bpy.data.materials['metal_cladding'])

def create_gate_and_road():
    """Create access gate and road stub."""
    # Gate (at center of north fence)
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(0, SITE_DEPTH/2 - 0.5, 0.5)
    )
    gate = bpy.context.active_object
    gate.name = "access_gate"
    gate.scale = (4, 0.2, 2)  # ESTIMATE
    gate.data.materials.clear()
    if 'metal_cladding' in bpy.data.materials:
        gate.data.materials.append(bpy.data.materials['metal_cladding'])

    # Road stub (extending north from gate)
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(0, SITE_DEPTH/2 + 5, 0.1)
    )
    road = bpy.context.active_object
    road.name = "access_road"
    road.scale = (6, 4, 0.2)  # ESTIMATE
    road.data.materials.clear()
    if 'concrete' in bpy.data.materials:
        road.data.materials.append(bpy.data.materials['concrete'])

def create_mainline_stubs():
    """Create mainline pipe stubs at fence ends."""
    # Left stub
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32,
        radius=0.914/2,  # NPS 36
        depth=5,          # ESTIMATE
        location=(-SITE_WIDTH/2 + 2, -BUILDING_WIDTH/2 - 15, 0.5)
    )
    stub = bpy.context.active_object
    stub.name = "mainline_stub_left"
    stub.rotation_euler.z = math.radians(90)
    stub.data.materials.clear()
    stub.data.materials.append(bpy.data.materials['pipe_yellow'])

    # Right stub
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32,
        radius=0.914/2,  # NPS 36
        depth=5,          # ESTIMATE
        location=(SITE_WIDTH/2 - 2, -BUILDING_WIDTH/2 - 15, 0.5)
    )
    stub = bpy.context.active_object
    stub.name = "mainline_stub_right"
    stub.rotation_euler.z = math.radians(90)
    stub.data.materials.clear()
    stub.data.materials.append(bpy.data.materials['pipe_yellow'])

    # Marker posts
    for i, loc in enumerate([(-SITE_WIDTH/2 + 2, -BUILDING_WIDTH/2 - 15, 0.5),
                            (SITE_WIDTH/2 - 2, -BUILDING_WIDTH/4 - 15, 0.5)]):
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=8,
            radius=0.05,  # ESTIMATE
            depth=1.5,    # ESTIMATE
            location=(loc[0], loc[1], 0.75)
        )
        post = bpy.context.active_object
        post.name = f"marker_post_{i+1}"
        post.data.materials.clear()
        if 'concrete' in bpy.data.materials:
            post.data.materials.append(bpy.data.materials['concrete'])
    # Fence posts
    post_spacing = 5
    posts_x = int(SITE_WIDTH / post_spacing) + 1
    posts_y = int(SITE_DEPTH / post_spacing) + 1

    for i in range(posts_x):
        for j in range(posts_y):
            x = -SITE_WIDTH/2 + i * post_spacing
            y = -SITE_DEPTH/2 + j * post_spacing

            # Skip corner posts (already placed)
            if (i == 0 or i == posts_x-1) and (j == 0 or j == posts_y-1):
                continue

            bpy.ops.mesh.primitive_cylinder_add(
                vertices=8,
                radius=0.1,
                depth=3,
                location=(x, y, 1.5)
            )
            post = bpy.context.active_object
            post.name = f"fence_post_{i}_{j}"
            post.data.materials.clear()
            if 'concrete' in bpy.data.materials:
                post.data.materials.append(bpy.data.materials['concrete'])

    # Fence rails (simplified)
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(0, -SITE_DEPTH/2 + 0.5, 1.6)
    )
    rail = bpy.context.active_object
    rail.name = "fence_rail_north"
    rail.scale = (SITE_WIDTH, 0.2, 0.1)
    rail.data.materials.clear()
    if 'metal_cladding' in bpy.data.materials:
        rail.data.materials.append(bpy.data.materials['metal_cladding'])

    # South fence rail
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(0, SITE_DEPTH/2 - 0.5, 1.6)
    )
    rail = bpy.context.active_object
    rail.name = "fence_rail_south"
    rail.scale = (SITE_WIDTH, 0.2, 0.1)
    rail.data.materials.clear()
    if 'metal_cladding' in bpy.data.materials:
        rail.data.materials.append(bpy.data.materials['metal_cladding'])

# Export the model
def export_model():
    """Export the compressor station as GLB and create preview."""
    # Set up export paths
    script_dir = Path(__file__).parent
    models_path = script_dir.parent.parent / "data" / "models"
    previews_path = models_path / "previews"
    models_path.mkdir(parents=True, exist_ok=True)
    previews_path.mkdir(parents=True, exist_ok=True)

    glb_path = models_path / "compressor_station.glb"
    png_path = previews_path / "compressor_station.png"

    # Export GLB
    bpy.ops.export_scene.gltf(
        filepath=str(glb_path),
        export_format='GLB',
        export_yup=True,
        export_apply=True
    )

    # Create preview render
    # Blender 4.5: 'BLENDER_EEVEE' was renamed 'BLENDER_EEVEE_NEXT'; Workbench renders fast headless
    if bpy.context.scene.camera is None:
        bpy.ops.object.camera_add(location=(160, -160, 120), rotation=(math.radians(60), 0, math.radians(45)))
        bpy.context.scene.camera = bpy.context.active_object
        bpy.context.scene.camera.data.lens = 35
    bpy.context.scene.render.engine = 'BLENDER_WORKBENCH'
    bpy.context.scene.render.image_settings.file_format = 'PNG'
    bpy.context.scene.render.filepath = str(png_path)
    bpy.ops.render.render(write_still=True)

    # Print triangle count
    total_triangles = sum(len(obj.data.polygons) for obj in bpy.data.objects if obj.type == 'MESH')
    print(f"Exported compressor station with {total_triangles} triangles")

def main():
    """Main function to build the compressor station."""
    clear_scene()

    # Create materials first
    materials = create_materials()

    # Build components for part 1
    create_gravel_yard()
    create_compressor_building(materials)
    create_aerial_coolers(materials)
    create_scrubbers(materials)

    # Build additional components for part 2
    create_yard_piping(materials)
    create_pig_launcher_receiver(materials)
    create_control_buildings(materials)
    create_blowdown_silencer(materials)
    create_standby_generator(materials)
    create_fuel_skid(materials)
    create_light_poles()
    create_gate_and_road()
    create_mainline_stubs()

    # Export the final model
    export_model()

if __name__ == "__main__":
    main()
