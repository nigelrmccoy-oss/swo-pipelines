#!/usr/bin/env python3
"""
Build a realistic crude and refined products tank terminal for the SCADA game.
Exports: data/models/tank_terminal.glb and preview PNG
Triangle budget: 240k triangles
"""

import argparse
import math
import random
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector, Matrix

# Constants
TANK_SITE_WIDTH = 420  # ESTIMATE
TANK_SITE_LENGTH = 300  # ESTIMATE
BUND_HEIGHT = 1.5
CRUDE_TANK_DIAMETER = 60
CRUDE_TANK_HEIGHT = 18
PRODUCT_TANK_DIAMETER = 30
PRODUCT_TANK_HEIGHT = 14
DOMED_TANK_DIAMETER = 25
DOMED_TANK_HEIGHT = 12

def create_cylinder(radius, height, segments=32, name="Cylinder"):
    """Create a cylinder mesh with given dimensions."""
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=segments,
        radius=radius,
        depth=height,
        location=(0, 0, height/2)
    )
    obj = bpy.context.active_object
    obj.name = name
    return obj

def create_cone(radius, height, segments=32, name="Cone"):
    """Create a cone mesh with given dimensions."""
    bpy.ops.mesh.primitive_cone_add(
        vertices=segments,
        radius1=radius,
        depth=height,
        location=(0, 0, height/2)
    )
    obj = bpy.context.active_object
    obj.name = name
    return obj

def create_dome(radius, height, segments=32, rings=16, name="Dome"):
    """Create a dome mesh using a sphere cut in half."""
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=radius,
        segments=segments,
        rings=rings,
        location=(0, 0, height/2)
    )
    obj = bpy.context.active_object
    obj.name = name

    # Cut the sphere in half to make a dome
    bm = bmesh.new()
    bm.from_mesh(obj.data)

    # Select bottom vertices and delete
    for v in bm.verts:
        if v.co.z < 0:
            v.select = True
        else:
            v.select = False

    bmesh.ops.delete(bm, geom=bm.verts[:], context='VERTS')
    bm.to_mesh(obj.data)
    bm.free()

    # Move to correct position
    obj.location.z = height/2
    return obj

def create_floating_roof_tank(diameter, height, name="FloatingRoofTank"):
    """Create a floating roof crude oil tank with all components."""
    # Main tank shell
    tank = create_cylinder(diameter/2, height, name=f"{name}_Shell")

    # Floating roof (slightly smaller than tank diameter)
    roof_diameter = diameter * 0.98
    roof_thickness = 0.3
    floating_roof = create_cylinder(roof_diameter/2, roof_thickness, name=f"{name}_FloatingRoof")
    floating_roof.location.z = height - roof_thickness/2

    # Wind girder (circular rail on top)
    wind_girder_height = 0.5
    wind_girder = create_cylinder((diameter*0.9)/2, wind_girder_height, name=f"{name}_WindGirder")
    wind_girder.location.z = height + wind_girder_height/2

    # Rolling ladder (simple representation)
    ladder_width = 0.3
    ladder_height = height * 0.8
    ladder_depth = 0.1
    ladder = create_cylinder(ladder_width/2, ladder_depth, name=f"{name}_Ladder")
    ladder.rotation_euler.x = math.radians(90)
    ladder.location = (diameter/2 + 1, 0, ladder_height/2)

    # Spiral staircase (simplified)
    stairs_radius = diameter/2 - 2
    stairs_height = height * 0.85
    stairs_width = 0.4
    stairs_depth = 0.2
    stairs = create_cylinder(stairs_radius, stairs_width, name=f"{name}_Stairs")
    stairs.rotation_euler.x = math.radians(90)
    stairs.location.z = stairs_height/2

    # Group all components
    bpy.ops.object.select_all(action='DESELECT')
    for obj in [tank, floating_roof, wind_girder, ladder, stairs]:
        obj.select_set(True)

    bpy.ops.object.join()
    tank = bpy.context.active_object
    tank.name = name

    return tank

def create_cone_roof_tank(diameter, height, name="ConeRoofTank"):
    """Create a cone-roof product tank."""
    # Main tank shell
    tank = create_cylinder(diameter/2, height, name=f"{name}_Shell")

    # Cone roof
    roof_radius = diameter * 0.95
    roof_height = height * 0.3
    cone_roof = create_cone(roof_radius/2, roof_height, name=f"{name}_ConeRoof")
    cone_roof.location.z = height + roof_height/2

    # Group components
    bpy.ops.object.select_all(action='DESELECT')
    tank.select_set(True)
    cone_roof.select_set(True)

    bpy.ops.object.join()
    tank = bpy.context.active_object
    tank.name = name

    return tank

def create_domed_roof_tank(diameter, height, name="DomedRoofTank"):
    """Create a domed-roof tank."""
    # Main tank shell
    tank = create_cylinder(diameter/2, height, name=f"{name}_Shell")

    # Dome roof
    dome_radius = diameter * 0.95
    dome_height = height * 0.4
    dome_roof = create_dome(dome_radius/2, dome_height, name=f"{name}_DomeRoof")
    dome_roof.location.z = height + dome_height/2

    # Group components
    bpy.ops.object.select_all(action='DESELECT')
    tank.select_set(True)
    dome_roof.select_set(True)

    bpy.ops.object.join()
    tank = bpy.context.active_object
    tank.name = name

    return tank

def create_bund(diameter, height=BUND_HEIGHT, name="Bund"):
    """Create an earthen bund around a tank."""
    # Create a ring (toroid) for the bund
    bpy.ops.mesh.primitive_torus_add(
        major_radius=diameter/2 + 1,
        minor_radius=1,
        major_segments=32,
        minor_segments=8,
        location=(0, 0, height/2)
    )
    bund = bpy.context.active_object
    bund.name = name

    # Extrude to make it taller
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.extrude_region_move(TRANSFORM_OT_translate={"value": (0, 0, height)})
    bpy.ops.object.mode_set(mode='OBJECT')

    return bund

def layout_tanks(seed=None):
    """Layout tanks in the terminal area."""
    if seed is not None:
        random.seed(seed)

    # Clear existing objects
    bpy.ops.wm.read_factory_settings(use_empty=True)

    # Create collection for tanks
    tank_collection = bpy.data.collections.new("Tanks")
    bpy.context.scene.collection.children.link(tank_collection)

    # Layout 8 large crude tanks in two rows
    crude_tanks = []
    for i in range(8):
        row = i // 4
        col = i % 4

        x = -TANK_SITE_WIDTH/3 + (col * (CRUDE_TANK_DIAMETER * 1.2))
        z = -TANK_SITE_LENGTH/4 + (row * (CRUDE_TANK_DIAMETER * 1.5))

        tank = create_floating_roof_tank(CRUDE_TANK_DIAMETER, CRUDE_TANK_HEIGHT)
        tank.location = (x, 0, z)
        tank_collection.objects.link(tank)

        # Create bund around each tank
        bund = create_bund(CRUDE_TANK_DIAMETER)
        bund.location = tank.location
        tank_collection.objects.link(bund)

        crude_tanks.append(tank)

    # Layout 6 cone-roof product tanks
    product_tanks = []
    for i in range(6):
        x = TANK_SITE_WIDTH/3 - (i * (PRODUCT_TANK_DIAMETER * 1.2))
        z = -TANK_SITE_LENGTH/4

        tank = create_cone_roof_tank(PRODUCT_TANK_DIAMETER, PRODUCT_TANK_HEIGHT)
        tank.location = (x, 0, z)
        tank_collection.objects.link(tank)

        # Create bund around each tank
        bund = create_bund(PRODUCT_TANK_DIAMETER)
        bund.location = tank.location
        tank_collection.objects.link(bund)

        product_tanks.append(tank)

    # Layout 4 domed-roof tanks
    domed_tanks = []
    for i in range(4):
        x = TANK_SITE_WIDTH/3 - (i * (DOMED_TANK_DIAMETER * 1.2))
        z = TANK_SITE_LENGTH/4

        tank = create_domed_roof_tank(DOMED_TANK_DIAMETER, DOMED_TANK_HEIGHT)
        tank.location = (x, 0, z)
        tank_collection.objects.link(tank)

        # Create bund around each tank
        bund = create_bund(DOMED_TANK_DIAMETER)
        bund.location = tank.location
        tank_collection.objects.link(bund)

        domed_tanks.append(tank)

    return crude_tanks, product_tanks, domed_tanks

def export_model(output_path):
    """Export the model as GLB and PNG preview."""
    # Set up export settings
    bpy.ops.export_scene.gltf(
        filepath=str(output_path),
        export_format='GLB',
        export_yup=True,
        export_apply=True
    )

    # Create preview render
    bpy.context.scene.render.engine = 'BLENDER_EEVEE'
    bpy.context.scene.render.image_settings.file_format = 'PNG'
    bpy.context.scene.render.resolution_x = 1024
    bpy.context.scene.render.resolution_y = 768

    # Set up camera
    bpy.ops.object.camera_add(location=(0, -TANK_SITE_LENGTH*2, TANK_SITE_LENGTH))
    bpy.context.scene.camera.rotation_euler = (math.radians(45), 0, 0)

    # Render preview
    preview_path = output_path.with_suffix('.png')
    bpy.context.scene.render.filepath = str(preview_path)
    bpy.ops.render.render(write_still=True)

    return output_path, preview_path

def main():
    parser = argparse.ArgumentParser(description="Build tank terminal model")
    parser.add_argument("--seed", type=int, help="Random seed for layout variation")
    args = parser.parse_args()

    # Layout tanks
    crude_tanks, product_tanks, domed_tanks = layout_tanks(args.seed)

    # Calculate triangle count
    total_tris = sum(obj.data.polygons.__len__() for obj in bpy.data.objects)
    print(f"Total triangles: {total_tris}")

    # Export model
    output_dir = Path("data/models")
    output_dir.mkdir(parents=True, exist_ok=True)
    glb_path = output_dir / "tank_terminal.glb"

    export_model(glb_path)
    print(f"Exported to {glb_path}")

if __name__ == "__main__":
    main()
