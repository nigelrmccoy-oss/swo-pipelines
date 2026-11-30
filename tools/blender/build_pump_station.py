#!/usr/bin/env python3
"""
Build a realistic crude oil/NGL pipeline pump station for the SCADA game.
Exports: data/models/pump_station.glb and preview PNG
Triangle budget: 40k triangles
"""

import os
import sys
import math
from pathlib import Path

# Add swo_lib to path if needed
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import bpy
import bmesh
from mathutils import Vector, Matrix
from swo_lib import L  # swo_lib utilities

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

    # Set up camera and lighting
    L.setup_camera()
    L.setup_lighting()

    # Export GLB
    output_path = Path(__file__).parent.parent.parent / "data" / "models" / "pump_station.glb"
    L.export_glb(output_path, export_yup=True)

    # Print triangle count
    triangle_count = L.get_triangle_count()
    print(f"Total triangles: {triangle_count}")

    # Export preview PNG
    preview_path = Path(__file__).parent.parent.parent / "data" / "models" / "pump_station_preview.png"
    L.export_preview(preview_path)

if __name__ == "__main__":
    main()
