#!/usr/bin/env python3
"""
Build a realistic crude oil/NGL pipeline pump station for the SCADA game.
Exports: data/models/pump_station.glb and preview PNG
Triangle budget: 120k triangles
"""

import os
import sys
import math
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector, Matrix

# Utility functions to replace swo_lib
class L:
    @staticmethod
    def clear_scene():
        """Clear existing scene"""
        bpy.ops.wm.read_factory_settings(use_empty=True)

    @staticmethod
    def set_material(obj, color):
        """Set material with simple color"""
        # Convert RGB to RGBA by adding alpha=1.0
        rgba_color = (*color, 1.0) if len(color) == 3 else color
        mat = bpy.data.materials.new(name=f"Mat_{obj.name}")
        mat.diffuse_color = rgba_color
        if obj.data.materials:
            obj.data.materials[0] = mat
        else:
            obj.data.materials.append(mat)

    @staticmethod
    def setup_camera():
        """Setup camera"""
        bpy.ops.object.camera_add(location=(110, -110, 85), rotation=(math.radians(61), 0, math.radians(45)))  # oblique view of whole pad
        bpy.context.scene.camera = bpy.context.active_object

    @staticmethod
    def setup_lighting():
        """Setup lighting"""
        # Add sun lamp
        bpy.ops.object.light_add(type='SUN', location=(0, -50, 100))
        sun = bpy.context.active_object
        sun.data.energy = 2.0

        # Add area light
        bpy.ops.object.light_add(type='AREA', location=(0, 0, 20))
        area = bpy.context.active_object
        area.data.energy = 1.0
        area.scale = (20, 20, 1)

    @staticmethod
    def export_glb(filepath, export_yup=True):
        """Export GLB file"""
        bpy.ops.export_scene.gltf(
            filepath=str(filepath),
            export_format='GLB',
            export_yup=export_yup,
            use_selection=False  # Blender 4.5 name (was export_selected)
        )

    @staticmethod
    def get_triangle_count():
        """Get total triangle count"""
        return sum(sum(len(p.vertices) - 2 for p in obj.data.polygons) for obj in bpy.context.scene.objects if obj.type == 'MESH')

    @staticmethod
    def export_preview(filepath):
        """Export preview PNG"""
        bpy.context.scene.render.engine = 'BLENDER_WORKBENCH'
        bpy.context.scene.render.image_settings.file_format = 'PNG'
        bpy.context.scene.render.filepath = str(filepath)
        bpy.ops.render.render(write_still=True)

def create_pump_unit(location):
    """Create a single horizontal centrifugal pump unit with motor and skid"""
    # Pump casing dimensions (ESTIMATE)
    pump_width = 2.5
    pump_height = 1.8
    pump_depth = 3.0

    # Motor dimensions (ESTIMATE)
    motor_diameter = 1.8
    motor_length = 3.0

    # Create pump casing
    bpy.ops.mesh.primitive_cylinder_add(
        radius=pump_width/2,
        depth=pump_depth,
        location=(location[0], location[1], pump_height/2),
        rotation=(0, 0, math.radians(90))
    )
    pump = bpy.context.active_object
    pump.name = "Pump_Casing"
    L.set_material(pump, color=(0.6, 0.6, 0.7))  # Blue-grey

    # Create motor
    bpy.ops.mesh.primitive_cylinder_add(
        radius=motor_diameter/2,
        depth=motor_length,
        location=(location[0] + pump_depth/2 + motor_length/2, location[1], pump_height/2),
        rotation=(0, 0, math.radians(90))
    )
    motor = bpy.context.active_object
    motor.name = "Motor"
    L.set_material(motor, color=(0.7, 0.7, 0.8))  # Light grey

    # Create skid base
    skid_width = pump_depth + motor_length + 1.0
    skid_depth = pump_width * 1.5
    skid_height = 0.3
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(location[0] + skid_width/2, location[1], skid_height/2)
    )
    skid = bpy.context.active_object
    skid.scale = (skid_width, skid_depth, skid_height)
    skid.name = "Skid"
    L.set_material(skid, color=(0.8, 0.8, 0.7))  # Concrete grey

    # Create canopy
    canopy_width = 30
    canopy_depth = 10
    canopy_height = 7
    canopy_location = (location[0] + skid_width/2, location[1] - skid_depth/2 - 5, canopy_height/2)
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=canopy_location
    )
    canopy = bpy.context.active_object
    canopy.scale = (canopy_width, canopy_depth, canopy_height)
    canopy.name = "Canopy"
    L.set_material(canopy, color=(0.5, 0.5, 0.6))  # Steel grey

    return pump, motor, skid, canopy

def create_piping(location):
    """Create suction and discharge piping for pump units"""
    # Pipe dimensions (NPS 30)
    pipe_radius = 0.375  # ESTIMATE
    pipe_length = 10.0

    # Suction pipe (from left to right)
    bpy.ops.mesh.primitive_cylinder_add(
        radius=pipe_radius,
        depth=pipe_length,
        location=(location[0] - pipe_length/2, location[1], 1.5),
        rotation=(0, 0, math.radians(90))
    )
    suction = bpy.context.active_object
    suction.name = "Suction_Pipe"
    L.set_material(suction, color=(0.7, 0.7, 0.6))  # Pipe grey

    # Discharge pipe (from right to left)
    bpy.ops.mesh.primitive_cylinder_add(
        radius=pipe_radius,
        depth=pipe_length,
        location=(location[0] + pipe_length/2, location[1], 1.5),
        rotation=(0, 0, math.radians(90))
    )
    discharge = bpy.context.active_object
    discharge.name = "Discharge_Pipe"
    L.set_material(discharge, color=(0.7, 0.7, 0.6))  # Pipe grey

    return suction, discharge

def create_valves(location):
    """Create check valve and gate valve for pump unit"""
    # Valve dimensions (ESTIMATE)
    valve_size = 0.5
    valve_height = 1.0

    # Check valve
    bpy.ops.mesh.primitive_cylinder_add(
        radius=valve_size,
        depth=valve_height,
        location=(location[0], location[1], valve_height/2),
        rotation=(0, 0, math.radians(90))
    )
    check_valve = bpy.context.active_object
    check_valve.name = "Check_Valve"
    L.set_material(check_valve, color=(0.6, 0.6, 0.5))  # Valve grey

    # Gate valve
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(location[0] + 2, location[1], valve_height/2)
    )
    gate_valve = bpy.context.active_object
    gate_valve.scale = (valve_size*2, valve_size, valve_height)
    gate_valve.name = "Gate_Valve"
    L.set_material(gate_valve, color=(0.6, 0.6, 0.5))  # Valve grey

    return check_valve, gate_valve

def create_pig_launcher_receiver(location):
    """Create pig launcher and receiver barrels"""
    # Barrel dimensions (ESTIMATE)
    barrel_diameter = 2.0
    barrel_length = 8.0
    barrel_height = 1.5

    # Launcher
    bpy.ops.mesh.primitive_cylinder_add(
        radius=barrel_diameter/2,
        depth=barrel_length,
        location=(location[0], location[1], barrel_height/2),
        rotation=(0, 0, math.radians(90))
    )
    launcher = bpy.context.active_object
    launcher.name = "Pig_Launcher"
    L.set_material(launcher, color=(0.7, 0.7, 0.6))  # Pipe grey

    # Receiver (next to launcher)
    bpy.ops.mesh.primitive_cylinder_add(
        radius=barrel_diameter/2,
        depth=barrel_length,
        location=(location[0] + barrel_length + 2, location[1], barrel_height/2),
        rotation=(0, 0, math.radians(90))
    )
    receiver = bpy.context.active_object
    receiver.name = "Pig_Receiver"
    L.set_material(receiver, color=(0.7, 0.7, 0.6))  # Pipe grey

    return launcher, receiver

def create_station_manifold(location):
    """Create station manifold with valves"""
    # Manifold dimensions (ESTIMATE)
    manifold_length = 15
    manifold_height = 2.0

    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(location[0] + manifold_length/2, location[1], manifold_height/2)
    )
    manifold = bpy.context.active_object
    manifold.scale = (manifold_length, 1.0, manifold_height)
    manifold.name = "Station_Manifold"
    L.set_material(manifold, color=(0.7, 0.7, 0.6))  # Pipe grey

    return manifold

def create_surge_tank(location):
    """Create surge/relief tank with cone roof and bund"""
    # Tank dimensions (ESTIMATE)
    tank_diameter = 15.0
    tank_height = 10.0
    roof_height = 3.0

    # Main tank cylinder
    bpy.ops.mesh.primitive_cylinder_add(
        radius=tank_diameter/2,
        depth=tank_height,
        location=(location[0], location[1], tank_height/2),
        rotation=(0, 0, math.radians(90))
    )
    tank = bpy.context.active_object
    tank.name = "Surge_Tank"
    L.set_material(tank, color=(0.7, 0.7, 0.6))  # Tank grey

    # Cone roof
    bpy.ops.mesh.primitive_cone_add(
        radius1=tank_diameter/2,
        depth=roof_height,
        location=(location[0], location[1], tank_height + roof_height/2),
        rotation=(0, 0, math.radians(90))
    )
    roof = bpy.context.active_object
    roof.name = "Surge_Tank_Roof"
    L.set_material(roof, color=(0.6, 0.6, 0.5))  # Roof grey

    # Bund wall (ESTIMATE)
    bund_width = tank_diameter + 4
    bund_height = 1.5
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(location[0], location[1] - tank_diameter/2 - 2, bund_height/2)
    )
    bund = bpy.context.active_object
    bund.scale = (bund_width, 1, bund_height)
    bund.name = "Surge_Tank_Bund"
    L.set_material(bund, color=(0.6, 0.5, 0.4))  # Concrete

    return tank, roof, bund

def create_sump_tank(location):
    """Create sump tank for collecting leaks"""
    # Tank dimensions (ESTIMATE)
    tank_width = 8.0
    tank_depth = 6.0
    tank_height = 3.0

    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(location[0] + tank_width/2, location[1], tank_height/2)
    )
    tank = bpy.context.active_object
    tank.scale = (tank_width, tank_depth, tank_height)
    tank.name = "Sump_Tank"
    L.set_material(tank, color=(0.7, 0.7, 0.6))  # Tank grey

    return tank

def create_mcc_building(location):
    """Create Motor Control Centre building"""
    # Building dimensions (ESTIMATE)
    width = 12.0
    depth = 8.0
    height = 4.5

    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(location[0] + width/2, location[1], height/2)
    )
    building = bpy.context.active_object
    building.scale = (width, depth, height)
    building.name = "MCC_Building"
    L.set_material(building, color=(0.5, 0.5, 0.6))  # Steel grey

    # Add some detail - control panels on front
    panel_width = width * 0.8
    panel_height = height * 0.6
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(location[0], location[1] + depth/2 - 0.5, panel_height/2)
    )
    panel = bpy.context.active_object
    panel.scale = (panel_width, 0.1, panel_height)
    panel.name = "MCC_Panels"
    L.set_material(panel, color=(0.4, 0.4, 0.5))  # Dark grey

    return building, panel

def create_substation(location):
    """Create substation with transformers and overhead line"""
    # Transformer dimensions (ESTIMATE)
    transformer_width = 3.0
    transformer_depth = 2.5
    transformer_height = 3.5

    # First transformer
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(location[0] + transformer_width/2, location[1], transformer_height/2)
    )
    trans1 = bpy.context.active_object
    trans1.scale = (transformer_width, transformer_depth, transformer_height)
    trans1.name = "Transformer_1"
    L.set_material(trans1, color=(0.6, 0.6, 0.5))  # Transformer grey

    # Second transformer
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(location[0] + transformer_width/2, location[1] - transformer_depth - 1, transformer_height/2)
    )
    trans2 = bpy.context.active_object
    trans2.scale = (transformer_width, transformer_depth, transformer_height)
    trans2.name = "Transformer_2"
    L.set_material(trans2, color=(0.6, 0.6, 0.5))  # Transformer grey

    # Steel gantry (ESTIMATE)
    gantry_width = 8.0
    gantry_height = 6.0
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(location[0] + transformer_width/2, location[1] - transformer_depth/2, gantry_height/2)
    )
    gantry = bpy.context.active_object
    gantry.scale = (gantry_width, 0.3, gantry_height)
    gantry.name = "Substation_Gantry"
    L.set_material(gantry, color=(0.5, 0.5, 0.6))  # Steel grey

    # H-frame for overhead line
    hframe_height = 12.0
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(location[0] + transformer_width/2 + gantry_width/2, location[1] - transformer_depth/2, hframe_height/2)
    )
    hframe = bpy.context.active_object
    hframe.scale = (0.3, 0.3, hframe_height)
    hframe.name = "H_Frame"
    L.set_material(hframe, color=(0.5, 0.5, 0.6))  # Steel grey

    return trans1, trans2, gantry, hframe

def create_control_building(location):
    """Create small control building"""
    # Building dimensions (ESTIMATE)
    width = 6.0
    depth = 4.0
    height = 3.5

    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(location[0] + width/2, location[1], height/2)
    )
    building = bpy.context.active_object
    building.scale = (width, depth, height)
    building.name = "Control_Building"
    L.set_material(building, color=(0.5, 0.5, 0.6))  # Steel grey

    return building

def create_fence_pad():
    """Create fenced gravel pad for the station"""
    # Pad dimensions
    pad_width = 120
    pad_depth = 80
    pad_height = 0.2

    # Gravel pad
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(0, 0, pad_height/2)
    )
    pad = bpy.context.active_object
    pad.scale = (pad_width, pad_depth, pad_height)
    pad.name = "Gravel_Pad"
    L.set_material(pad, color=(0.6, 0.5, 0.4))  # Gravel brown

    # Fence posts (ESTIMATE)
    post_radius = 0.1
    post_height = 2.5
    post_spacing = 5

    for x in range(-pad_width//2, pad_width//2 + 1, post_spacing):
        for y in range(-pad_depth//2, pad_depth//2 + 1, post_spacing):
            if abs(x) < pad_width//2 - 2 and abs(y) < pad_depth//2 - 2:
                continue  # Skip inner posts

            bpy.ops.mesh.primitive_cylinder_add(
                radius=post_radius,
                depth=post_height,
                location=(x, y, post_height/2)
            )
            post = bpy.context.active_object
            post.name = "Fence_Post"
            L.set_material(post, color=(0.5, 0.4, 0.3))  # Wood brown

    return pad

def create_gate(location):
    """Create fence gate"""
    # Gate dimensions (ESTIMATE)
    gate_width = 4.0
    gate_height = 2.5

    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(location[0] + gate_width/2, location[1], gate_height/2)
    )
    gate = bpy.context.active_object
    gate.scale = (gate_width, 0.1, gate_height)
    gate.name = "Fence_Gate"
    L.set_material(gate, color=(0.5, 0.4, 0.3))  # Wood brown

    return gate

def create_light_pole(location):
    """Create light pole"""
    # Pole dimensions (ESTIMATE)
    pole_radius = 0.1
    pole_height = 6.0

    bpy.ops.mesh.primitive_cylinder_add(
        radius=pole_radius,
        depth=pole_height,
        location=(location[0], location[1], pole_height/2)
    )
    pole = bpy.context.active_object
    pole.name = "Light_Pole"
    L.set_material(pole, color=(0.5, 0.5, 0.6))  # Steel grey

    return pole

def create_mainline_stub(location, direction):
    """Create mainline pipe stub"""
    # Pipe dimensions (NPS 30)
    pipe_radius = 0.375
    pipe_length = 15.0

    bpy.ops.mesh.primitive_cylinder_add(
        radius=pipe_radius,
        depth=pipe_length,
        location=(location[0], location[1], 1.5),
        rotation=(0, 0, math.radians(90) * direction)
    )
    stub = bpy.context.active_object
    stub.name = f"Mainline_Stub_{'Left' if direction == -1 else 'Right'}"
    L.set_material(stub, color=(0.7, 0.7, 0.6))  # Pipe grey

    return stub

def main():
    """Main build function"""
    # Clear existing scene
    L.clear_scene()

    # Create gravel pad and fence
    create_fence_pad()

    # Create 3 pump units in series
    pump_locations = [
        (-20, -10, 0),
        (0, -10, 0),
        (20, -10, 0)
    ]

    for i, loc in enumerate(pump_locations):
        create_pump_unit(loc)
        create_piping(loc)
        create_valves(loc)

    # Create pig launcher/receiver
    create_pig_launcher_receiver((-30, 20, 0))

    # Create station manifold
    create_station_manifold((40, -10, 0))

    # Create surge/relief tank
    create_surge_tank((-30, -25, 0))

    # Create sump tank
    create_sump_tank((-10, -30, 0))

    # Create MCC building
    create_mcc_building((30, -30, 0))

    # Create substation
    create_substation((45, -20, 0))

    # Create control building
    create_control_building((20, -35, 0))

    # Create fence gate (main entrance)
    create_gate((60, 0, 0))

    # Create light poles around the station
    light_locations = [
        (-60, 40, 0),
        (60, 40, 0),
        (60, -40, 0),
        (-60, -40, 0)
    ]
    for loc in light_locations:
        create_light_pole(loc)

    # Create mainline stubs
    create_mainline_stub((-60, 0, 0), -1)  # Left stub
    create_mainline_stub((60, 0, 0), 1)    # Right stub

    # Set up camera and lighting
    L.setup_camera()
    L.setup_lighting()

    # Export GLB
    output_path = Path(__file__).parent.parent.parent / "data" / "models" / "pump_station.glb"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    L.export_glb(output_path, export_yup=True)

    # Print triangle count
    triangle_count = L.get_triangle_count()
    print(f"Total triangles: {triangle_count}")

    # Export preview PNG
    preview_path = Path(__file__).parent.parent.parent / "data" / "models" / "previews" / "pump_station.png"
    os.makedirs(os.path.dirname(preview_path), exist_ok=True)
    L.export_preview(preview_path)

if __name__ == "__main__":
    main()
