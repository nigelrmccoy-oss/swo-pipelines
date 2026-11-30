#!/usr/bin/env python3
"""
Build a realistic underground natural gas storage field facility.
Exports: data/models/gas_storage.glb and preview PNG.
Triangle budget: 150k triangles.
"""

import os
import sys
import math
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector, Matrix

# Add swo_lib to path if needed
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
try:
    import swo_lib as L
except ModuleNotFoundError:
    # Create a minimal swo_lib if not found
    class swo_lib:
        @staticmethod
        def clear_scene():
            bpy.ops.wm.read_factory_settings(use_empty=True)

        @staticmethod
        def setup_scene(ground_size=100, ground_resolution=20):
            # Create ground plane
            bpy.ops.mesh.primitive_plane_add(size=ground_size, location=(0, 0, -0.1))
            ground = bpy.context.active_object
            ground.name = "Ground"
            # Subdivide ground
            bpy.ops.object.mode_set(mode='EDIT')
            bmesh.from_edit_mesh(ground.data).verts.ensure_lookup_table()
            bm = bmesh.from_edit_mesh(ground.data)
            bmesh.ops.subdivide_edges(
                bm,
                edges=bm.edges[:],
                cuts=ground_resolution-1,
                smooth=False
            )
            bmesh.update_edit_mesh(ground.data)
            bpy.ops.object.mode_set(mode='OBJECT')

        @staticmethod
        def export_glb(filepath, export_yup=True):
            bpy.ops.export_scene.gltf(
                filepath=str(filepath),
                export_format='GLB',
                export_yup=export_yup,
                export_apply=True
            )

        @staticmethod
        def render_preview(filepath, resolution=(1024, 768)):
            # Set up a simple camera
            if not bpy.context.scene.camera:
                bpy.ops.object.camera_add(location=(0, -50, 30), rotation=(1.0, 0, 0))
                camera = bpy.context.active_object
                camera.data.lens = 35
                bpy.context.scene.camera = camera  # Set as active camera

            # Set up lighting if not already present
            if not any(obj.type == 'LIGHT' for obj in bpy.context.scene.objects):
                bpy.ops.object.light_add(type='SUN', location=(20, -20, 40))
                light = bpy.context.active_object
                light.data.energy = 2.0

            # Set render settings
            bpy.context.scene.render.resolution_x = resolution[0]
            bpy.context.scene.render.resolution_y = resolution[1]
            bpy.context.scene.render.image_settings.file_format = 'PNG'
            bpy.context.scene.render.filepath = str(filepath)

            # Render
            bpy.ops.render.render(write_still=True)

    L = swo_lib()

def create_compressor_building():
    """Create a compressor building with 4 reciprocating compressor units."""
    # Building dimensions: 60x25x10m
    bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 5))
    building = bpy.context.active_object
    building.name = "Compressor_Building"
    building.scale = (60, 25, 10)

    # Roof overhang
    bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 7))
    roof = bpy.context.active_object
    roof.name = "Compressor_Roof"
    roof.scale = (65, 30, 2)

    # Compressor skids (4 units)
    for i in range(4):
        x_pos = -15 + (i * 15)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x_pos, -8, 0.5))
        skid = bpy.context.active_object
        skid.name = f"Compressor_Skid_{i+1}"
        skid.scale = (20, 3, 2)  # ESTIMATE: compressor skid dimensions

        # Add cylinders to skid
        for j in range(3):
            bpy.ops.mesh.primitive_cylinder_add(
                vertices=16,
                radius=0.5,
                depth=2,
                location=(x_pos + (-8 + j*4), -8, 1.5)
            )
            cylinder = bpy.context.active_object
            cylinder.name = f"Compressor_Cylinder_{i+1}_{j+1}"
            cylinder.rotation_euler.z = math.pi/2

        # Add pulsation bottles
        for j in range(2):
            bpy.ops.mesh.primitive_cylinder_add(
                vertices=16,
                radius=0.3,
                depth=4,
                location=(x_pos + (-8 + j*4), -8, 0.5)
            )
            bottle = bpy.context.active_object
            bottle.name = f"Pulsation_Bottle_{i+1}_{j+1}"
            bottle.rotation_euler.z = math.pi/2

def create_cooler_banks():
    """Create cooler banks near the compressor building."""
    # Create 3 cooler units in a row
    for i in range(3):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(-5 + (i*3), -20, 2))
        cooler = bpy.context.active_object
        cooler.name = f"Cooler_{i+1}"
        cooler.scale = (4, 2, 3)  # ESTIMATE: cooler dimensions

def create_dehydration_towers():
    """Create 2 glycol dehydration towers with regenerator still and stack."""
    # Main towers
    for i in range(2):
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=16,
            radius=0.75,
            depth=12,
            location=(10 + (i*3), -25, 6)
        )
        tower = bpy.context.active_object
        tower.name = f"Dehydration_Tower_{i+1}"

    # Regenerator still (smaller cylinder)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16,
        radius=0.5,
        depth=8,
        location=(13, -28, 4)
    )
    regenerator = bpy.context.active_object
    regenerator.name = "Regenerator_Still"

    # Stack
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16,
        radius=0.2,
        depth=5,
        location=(13, -28, 12)
    )
    stack = bpy.context.active_object
    stack.name = "Stack"
    stack.rotation_euler.z = math.pi/4  # Tilt slightly

def create_filter_separators():
    """Create filter separator units."""
    for i in range(3):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(5 + (i*2), -30, 1))
        separator = bpy.context.active_object
        separator.name = f"Filter_Separator_{i+1}"
        separator.scale = (3, 2, 2)  # ESTIMATE: separator dimensions

def create_header_manifold():
    """Create header manifold piping."""
    # Main header pipe
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16,
        radius=0.3,
        depth=50,
        location=(0, -40, 0.5)
    )
    manifold = bpy.context.active_object
    manifold.name = "Header_Manifold"
    manifold.rotation_euler.z = math.pi/2

    # Branch pipes
    for i in range(6):
        angle = math.pi * (i / 6 - 0.5)
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=16,
            radius=0.2,
            depth=10,
            location=(0 + math.cos(angle)*25, -40 + math.sin(angle)*25, 0.5)
        )
        branch = bpy.context.active_object
        branch.name = f"Manifold_Branch_{i+1}"
        branch.rotation_euler.z = angle

def create_metering_building():
    """Create metering building."""
    bpy.ops.mesh.primitive_cube_add(size=2, location=(20, -35, 2))
    building = bpy.context.active_object
    building.name = "Metering_Building"
    building.scale = (15, 10, 6)  # ESTIMATE: metering building dimensions

def create_wellhead_site(x, y):
    """Create a wellhead site with christmas tree, line heater, separator, and fence."""
    # Gravel pad
    bpy.ops.mesh.primitive_cube_add(size=2, location=(x, y, -0.1))
    pad = bpy.context.active_object
    pad.name = f"Well_Pad_{x}_{y}"
    pad.scale = (20, 15, 0.2)  # ESTIMATE: gravel pad dimensions

    # Christmas tree wellhead (stacked valves)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, 1.5))
    christmas_tree = bpy.context.active_object
    christmas_tree.name = f"Christmas_Tree_{x}_{y}"
    christmas_tree.scale = (2, 1, 3)  # ESTIMATE: christmas tree dimensions

    # Line heater
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x-5, y, 1))
    heater = bpy.context.active_object
    heater.name = f"Line_Heater_{x}_{y}"
    heater.scale = (3, 2, 2)  # ESTIMATE: line heater dimensions

    # Separator
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16,
        radius=0.5,
        depth=2,
        location=(x+5, y, 1)
    )
    separator = bpy.context.active_object
    separator.name = f"Separator_{x}_{y}"
    separator.rotation_euler.z = math.pi/2

    # Fence posts (4 corners)
    for i in range(4):
        angle = math.pi * 0.5 * i
        fence_x = x + math.cos(angle) * 6
        fence_y = y + math.sin(angle) * 4.5
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=8,
            radius=0.05,
            depth=1.5,
            location=(fence_x, fence_y, 0.75)
        )
        post = bpy.context.active_object
        post.name = f"Well_Fence_Post_{x}_{y}_{i+1}"

    # Marker posts (2)
    for i in range(2):
        marker_x = x + (-3 + i*6)
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=8,
            radius=0.1,
            depth=2,
            location=(marker_x, y+7, 1)
        )
        marker = bpy.context.active_object
        marker.name = f"Well_Marker_{x}_{y}_{i+1}"

def create_gathering_lines():
    """Create gathering lines connecting wellheads to plant."""
    # Main gathering lines
    for i in range(6):
        start_x = -50 + (i * 25)
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=16,
            radius=0.15,
            depth=100,
            location=(start_x, -50, -0.2)
        )
        line = bpy.context.active_object
        line.name = f"Gathering_Line_{i+1}"
        line.rotation_euler.z = math.pi/4  # ESTIMATE: angle

    # Pipe crossings at ditches
    for i in range(3):
        crossing_x = -75 + (i * 25)
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=16,
            radius=0.2,
            depth=5,
            location=(crossing_x, -50, -0.1)
        )
        crossing = bpy.context.active_object
        crossing.name = f"Pipe_Crossing_{i+1}"
        crossing.rotation_euler.z = math.pi/4

def create_roads():
    """Create access roads around the facility."""
    # Main road
    bpy.ops.mesh.primitive_cube_add(size=2, location=(0, -100, -0.1))
    road = bpy.context.active_object
    road.name = "Main_Road"
    road.scale = (300, 8, 0.2)  # ESTIMATE: road dimensions

    # Access roads
    for i in range(4):
        angle = math.pi * 0.5 * i
        road_x = math.cos(angle) * 100
        road_y = math.sin(angle) * 100
        bpy.ops.mesh.primitive_cube_add(size=2, location=(road_x, road_y, -0.1))
        access_road = bpy.context.active_object
        access_road.name = f"Access_Road_{i+1}"
        access_road.scale = (200, 6, 0.2)

def create_office_building():
    """Create office building."""
    bpy.ops.mesh.primitive_cube_add(size=2, location=(80, -80, 2))
    building = bpy.context.active_object
    building.name = "Office_Building"
    building.scale = (30, 20, 10)  # ESTIMATE: office building dimensions

    # Add windows
    for i in range(4):
        for j in range(3):
            window_x = -8 + (i * 6)
            window_y = -5 + (j * 4)
            bpy.ops.mesh.primitive_cube_add(size=0.2, location=(window_x, window_y, 5))
            window = bpy.context.active_object
            window.name = f"Office_Window_{i+1}_{j+1}"

def create_light_poles():
    """Create light poles around the facility."""
    # Light poles at corners of plant pad
    for i in range(4):
        angle = math.pi * 0.5 * i
        pole_x = math.cos(angle) * 65
        pole_y = math.sin(angle) * 38
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=8,
            radius=0.1,
            depth=8,
            location=(pole_x, pole_y - 15, 4)
        )
        pole = bpy.context.active_object
        pole.name = f"Light_Pole_{i+1}"

        # Light fixture
        bpy.ops.mesh.primitive_cube_add(size=0.2, location=(pole_x, pole_y - 15, 8))
        light = bpy.context.active_object
        light.name = f"Light_Fixture_{i+1}"
        light.scale = (1, 1, 0.5)

def create_fence_pad():
    """Create fenced pad for the compression plant."""
    # Ground pad
    bpy.ops.mesh.primitive_cube_add(size=2, location=(0, -15, -0.1))
    pad = bpy.context.active_object
    pad.name = "Plant_Pad"
    pad.scale = (250, 150, 0.2)  # ESTIMATE: pad dimensions

    # Fence posts
    for i in range(20):
        angle = math.pi * 2 * (i / 20)
        x = math.cos(angle) * 60
        y = math.sin(angle) * 35
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=8,
            radius=0.1,
            depth=3,
            location=(x, y - 15, 1)
        )
        post = bpy.context.active_object
        post.name = f"Fence_Post_{i+1}"

    # Fence rails
    for i in range(2):
        height = 1 + (i * 1.5)
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=16,
            radius=0.05,
            depth=2,
            location=(0, -15, height)
        )
        rail = bpy.context.active_object
        rail.name = f"Fence_Rail_{i+1}"
        rail.scale = (250, 150, 1)

def build_gas_storage():
    """Build the gas storage facility."""
    # Clear existing objects
    L.clear_scene()

    # Create compression plant components
    create_compressor_building()
    create_cooler_banks()
    create_dehydration_towers()
    create_filter_separators()
    create_header_manifold()
    create_metering_building()
    create_fence_pad()

    # Create wellhead sites (12 sites in a 3x4 grid)
    for i in range(3):
        for j in range(4):
            x = -60 + (i * 30)
            y = -60 + (j * 30)
            create_wellhead_site(x, y)

    # Create gathering lines
    create_gathering_lines()

    # Create roads
    create_roads()

    # Create office building
    create_office_building()

    # Create light poles
    create_light_poles()

    # Set up scene
    L.setup_scene(ground_size=300, ground_resolution=100)

    # Export
    output_dir = Path(__file__).parent.parent.parent / "data" / "models"
    output_dir.mkdir(exist_ok=True)
    output_path = output_dir / "gas_storage.glb"

    # Print triangle count before export
    total_triangles = sum(obj.data.polygons.__len__() for obj in bpy.data.objects if obj.type == 'MESH')
    print(f"Total triangles: {total_triangles}")

    L.export_glb(output_path, export_yup=True)

    # Create preview directory if it doesn't exist
    preview_dir = Path(__file__).parent.parent.parent / "data" / "models" / "previews"
    preview_dir.mkdir(exist_ok=True)

    # Create preview
    preview_path = preview_dir / "gas_storage.png"
    L.render_preview(preview_path, resolution=(1024, 768))

if __name__ == "__main__":
    build_gas_storage()
