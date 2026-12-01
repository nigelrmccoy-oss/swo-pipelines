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

def create_dome(radius, height, name="Dome", segments=32):
    """Create a dome mesh using a sphere cut halves."""
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=radius,
        segments=segments,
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

    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-6], context='VERTS')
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
    dome_roof = create_dome(radius=dome_radius/2, height=dome_height, name=f"{name}_DomeRoof")
    dome_roof.location.z = height + dome_height/2

    # Group components
    bpy.ops.object.select_all(action='DESELECT')
    tank.select_set(True)
    dome_roof.select_set(True)

    bpy.ops.object.join()
    tank = bpy.context.active_object
    tank.name = name

    return tank

def create_pump_house(width=8, depth=6, height=4, name="PumpHouse"):
    """Create a simple pump house building."""
    # Create base
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, height/2))
    base = bpy.context.active_object
    base.name = f"{name}_Base"
    base.scale = (width, depth, height)

    # Create roof
    bpy.ops.mesh.primitive_cone_add(
        vertices=4,
        radius1=width*0.9,
        depth=height*0.3,
        location=(0, 0, height + height*0.15)
    )
    roof = bpy.context.active_object
    roof.name = f"{name}_Roof"
    roof.rotation_euler.z = math.radians(45)

    # Group components
    bpy.ops.object.select_all(action='DESELECT')
    base.select_set(True)
    roof.select_set(True)

    bpy.ops.object.join()
    pump_house = bpy.context.active_object
    pump_house.name = name

    return pump_house

def create_transfer_pump(width=3, depth=4, height=2.5, name="TransferPump"):
    """Create a transfer pump unit."""
    # Create base
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, height/2))
    base = bpy.context.active_object
    base.name = f"{name}_Base"
    base.scale = (width, depth, height)

    # Create motor on top
    motor_radius = width*0.3
    motor_height = height*0.6
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=8,
        radius=motor_radius,
        depth=motor_height,
        location=(0, 0, height + motor_height/2)
    )
    motor = bpy.context.active_object
    motor.name = f"{name}_Motor"

    # Group components
    bpy.ops.object.select_all(action='DESELECT')
    base.select_set(True)
    motor.select_set(True)

    bpy.ops.object.join()
    pump = bpy.context.active_object
    pump.name = name

    return pump

def create_manifold(width=10, depth=2, height=3, name="Manifold"):
    """Create a valve manifold."""
    # Create base pipe
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, height/2))
    base = bpy.context.active_object
    base.name = f"{name}_Base"
    base.scale = (width, depth, height)

    # Add valve handles (simplified)
    for i in range(5):
        x = -width/2 + (i * width/4)
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=8,
            radius=0.1,
            depth=0.3,
            location=(x, 0, height + 0.15)
        )
        valve = bpy.context.active_object
        valve.name = f"{name}_Valve_{i}"
        valve.rotation_euler.z = math.radians(45)

    # Group components
    bpy.ops.object.select_all(action='DESELECT')
    base.select_set(True)
    for obj in bpy.context.selected_objects:
        if "Valve" in obj.name:
            obj.select_set(True)

    bpy.ops.object.join()
    manifold = bpy.context.active_object
    manifold.name = name

    return manifold

def create_pipe_rack(width=12, depth=3, height=6, tiers=2, name="PipeRack"):
    """Create a pipe rack with multiple tiers."""
    # Create base structure
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, height/2))
    base = bpy.context.active_object
    base.name = f"{name}_Base"
    base.scale = (width, depth, height)

    # Add horizontal pipes on each tier
    for tier in range(tiers):
        z_pos = height * (tier + 1) / (tiers + 1)
        for i in range(3):
            x = -width/2 + (i * width/2)
            bpy.ops.mesh.primitive_cylinder_add(
                vertices=8,
                radius=0.15,
                depth=width*0.9,
                location=(x, 0, z_pos)
            )
            pipe = bpy.context.active_object
            pipe.name = f"{name}_Pipe_{tier}_{i}"
            pipe.rotation_euler.z = math.radians(90)

    # Group components
    bpy.ops.object.select_all(action='DESELECT')
    base.select_set(True)
    for obj in bpy.context.selected_objects:
        if "Pipe" in obj.name:
            obj.select_set(True)

    bpy.ops.object.join()
    rack = bpy.context.active_object
    rack.name = name

    return rack

def create_truck_loading_rack(width=40, depth=16, height=8, lanes=4, name="TruckLoadingRack"):
    """Create a truck loading rack with canopy."""
    # Create base platform
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, height/2))
    base = bpy.context.active_object
    base.name = f"{name}_Base"
    base.scale = (width, depth, height)

    # Create canopy roof
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(0, 0, height + 2)
    )
    canopy = bpy.context.active_object
    canopy.name = f"{name}_Canopy"
    canopy.scale = (width*0.95, depth*0.95, 3)

    # Create loading arms (simplified)
    for i in range(lanes):
        x = -width/2 + (i * width/lanes) + width/(lanes*2)
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=8,
            radius=0.15,
            depth=3,
            location=(x, depth/2 - 1, height + 1)
        )
        arm = bpy.context.active_object
        arm.name = f"{name}_Arm_{i}"
        arm.rotation_euler.z = math.radians(45)

    # Group components
    bpy.ops.object.select_all(action='DESELECT')
    base.select_set(True)
    canopy.select_set(True)
    for obj in bpy.context.selected_objects:
        if "Arm" in obj.name:
            obj.select_set(True)

    bpy.ops.object.join()
    rack = bpy.context.active_object
    rack.name = name

    return rack

def create_rail_spur(length=50, width=4, height=0.2, cars=10, name="RailSpur"):
    """Create a rail spur with loading rack."""
    # Create rail bed
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, height/2))
    bed = bpy.context.active_object
    bed.name = f"{name}_Bed"
    bed.scale = (length, width, height)

    # Create rails (two parallel lines)
    for i in range(2):
        x_offset = -width/4 + (i * width/2)
        bpy.ops.mesh.primitive_cube_add(
            size=1,
            location=(0, x_offset, 0.1)
        )
        rail = bpy.context.active_object
        rail.name = f"{name}_Rail_{i}"
        rail.scale = (length*0.95, 0.1, 0.2)

    # Create rail cars (simplified boxes)
    car_length = length / cars
    for i in range(cars):
        x = -length/2 + (i * car_length) + car_length/2
        bpy.ops.mesh.primitive_cube_add(
            size=1,
            location=(x, 0, 0.5)
        )
        car = bpy.context.active_object
        car.name = f"{name}_Car_{i}"
        car.scale = (car_length*0.8, width*0.9, 2.5)

    # Group components
    bpy.ops.object.select_all(action='DESELECT')
    bed.select_set(True)
    for obj in bpy.context.selected_objects:
        if "Rail" in obj.name or "Car" in obj.name:
            obj.select_set(True)

    bpy.ops.object.join()
    spur = bpy.context.active_object
    spur.name = name

    return spur

def create_vapour_combustor(height=20, base_radius=3, stack_radius=1.5, name="VapourCombustor"):
    """Create a vapour combustor stack."""
    # Create base structure
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16,
        radius=base_radius,
        depth=2,
        location=(0, 0, 1)
    )
    base = bpy.context.active_object
    base.name = f"{name}_Base"

    # Create stack
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16,
        radius=stack_radius,
        depth=height - 2,
        location=(0, 0, height/2)
    )
    stack = bpy.context.active_object
    stack.name = f"{name}_Stack"

    # Create flame at top (simplified)
    bpy.ops.mesh.primitive_cone_add(
        vertices=8,
        radius1=stack_radius*1.5,
        depth=0.5,
        location=(0, 0, height + 0.25)
    )
    flame = bpy.context.active_object
    flame.name = f"{name}_Flame"

    # Group components
    bpy.ops.object.select_all(action='DESELECT')
    base.select_set(True)
    stack.select_set(True)
    flame.select_set(True)

    bpy.ops.object.join()
    combustor = bpy.context.active_object
    combustor.name = name

    return combustor

def create_fire_water_tank(radius=5, height=3, name="FireWaterTank"):
    """Create a fire water storage tank."""
    # Create tank
    tank = create_cylinder(radius, height, name=f"{name}_Tank")

    # Create ladder
    ladder_width = 0.2
    ladder_height = height * 0.8
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(radius + 1, 0, ladder_height/2)
    )
    ladder = bpy.context.active_object
    ladder.name = f"{name}_Ladder"
    ladder.scale = (ladder_width, 0.1, ladder_height)

    # Group components
    bpy.ops.object.select_all(action='DESELECT')
    tank.select_set(True)
    ladder.select_set(True)

    bpy.ops.object.join()
    water_tank = bpy.context.active_object
    water_tank.name = name

    return water_tank

def create_building(width=10, depth=8, height=5, name="Building"):
    """Create a generic building (office or maintenance shop)."""
    # Create base
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, height/2))
    base = bpy.context.active_object
    base.name = f"{name}_Base"
    base.scale = (width, depth, height)

    # Create roof
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(0, 0, height + 0.5)
    )
    roof = bpy.context.active_object
    roof.name = f"{name}_Roof"
    roof.scale = (width*0.95, depth*0.95, 1)

    # Add door
    door_width = 2
    door_height = 3
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(0, depth/2 - door_width/2, door_height/2)
    )
    door = bpy.context.active_object
    door.name = f"{name}_Door"
    door.scale = (door_width, 0.1, door_height)

    # Group components
    bpy.ops.object.select_all(action='DESELECT')
    base.select_set(True)
    roof.select_set(True)
    door.select_set(True)

    bpy.ops.object.join()
    building = bpy.context.active_object
    building.name = name

    return building

def create_road(width=6, length=100, name="Road"):
    """Create an asphalt road."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.1))
    road = bpy.context.active_object
    road.name = name
    road.scale = (length, width, 0.2)
    return road

def create_fence(length=100, height=2, post_spacing=5, name="Fence"):
    """Create a chain link fence with posts."""
    # Create fence base
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, height/2))
    fence = bpy.context.active_object
    fence.name = f"{name}_Base"
    fence.scale = (length, 0.2, height)

    # Create posts
    for i in range(int(length/post_spacing) + 1):
        x = -length/2 + (i * post_spacing)
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=4,
            radius=0.1,
            depth=height*1.5,
            location=(x, 0, height*0.75)
        )
        post = bpy.context.active_object
        post.name = f"{name}_Post_{i}"

    # Group components
    bpy.ops.object.select_all(action='DESELECT')
    fence.select_set(True)
    for obj in bpy.context.selected_objects:
        if "Post" in obj.name:
            obj.select_set(True)

    bpy.ops.object.join()
    fence = bpy.context.active_object
    fence.name = name

    return fence

def create_light_pole(height=6, name="LightPole"):
    """Create a light pole."""
    # Create pole
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=4,
        radius=0.1,
        depth=height - 1,
        location=(0, 0, (height - 1)/2)
    )
    pole = bpy.context.active_object
    pole.name = f"{name}_Pole"

    # Create light fixture
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(0, 0, height - 0.5)
    )
    light = bpy.context.active_object
    light.name = f"{name}_Light"
    light.scale = (0.8, 0.8, 0.3)

    # Group components
    bpy.ops.object.select_all(action='DESELECT')
    pole.select_set(True)
    light.select_set(True)

    bpy.ops.object.join()
    pole = bpy.context.active_object
    pole.name = name

    return pole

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

    # Create collections
    tank_collection = bpy.data.collections.new("Tanks")
    infrastructure_collection = bpy.data.collections.new("Infrastructure")
    bpy.context.scene.collection.children.link(tank_collection)
    bpy.context.scene.collection.children.link(infrastructure_collection)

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

def layout_infrastructure():
    """Layout infrastructure components in the terminal."""
    # Central manifold/pump area
    manifold = create_manifold(width=10, depth=2, height=3)
    manifold.location = (0, -TANK_SITE_LENGTH/6, 1.5)
    bpy.data.collections["Infrastructure"].objects.link(manifold)

    # Transfer pumps (6 units)
    for i in range(6):
        pump = create_transfer_pump()
        x = -4 + (i * 2.5)
        pump.location = (x, -TANK_SITE_LENGTH/6 - 3, 1.25)
        bpy.data.collections["Infrastructure"].objects.link(pump)

    # Pipe racks (2 tiers) to each tank group
    # Pipe rack to crude tanks
    pipe_rack1 = create_pipe_rack(tiers=2)
    pipe_rack1.location = (-TANK_SITE_WIDTH/6, -TANK_SITE_LENGTH/8, 3)
    bpy.data.collections["Infrastructure"].objects.link(pipe_rack1)

    # Pipe rack to product tanks
    pipe_rack2 = create_pipe_rack(tiers=2)
    pipe_rack2.location = (TANK_SITE_WIDTH/6, -TANK_SITE_LENGTH/8, 3)
    bpy.data.collections["Infrastructure"].objects.link(pipe_rack2)

    # Pipe rack to domed tanks
    pipe_rack3 = create_pipe_rack(tiers=2)
    pipe_rack3.location = (0, TANK_SITE_LENGTH/6, 3)
    bpy.data.collections["Infrastructure"].objects.link(pipe_rack3)

    # Truck loading rack
    truck_rack = create_truck_loading_rack()
    truck_rack.location = (TANK_SITE_WIDTH/2 - 20, TANK_SITE_LENGTH/4, 0)
    bpy.data.collections["Infrastructure"].objects.link(truck_rack)

    # Rail spur with loading rack
    rail_spur = create_rail_spur()
    rail_spur.location = (-TANK_SITE_WIDTH/2 + 25, TANK_SITE_LENGTH/4, 0)
    rail_spur.rotation_euler.z = math.radians(90)
    bpy.data.collections["Infrastructure"].objects.link(rail_spur)

    # Vapour combustor stack
    combustor = create_vapour_combustor()
    combustor.location = (TANK_SITE_WIDTH/2 - 15, -TANK_SITE_LENGTH/3, 0)
    bpy.data.collections["Infrastructure"].objects.link(combustor)

    # Fire water tank and pump house
    fire_tank = create_fire_water_tank()
    fire_tank.location = (-TANK_SITE_WIDTH/2 + 15, -TANK_SITE_LENGTH/3, 0)
    bpy.data.collections["Infrastructure"].objects.link(fire_tank)

    pump_house = create_pump_house()
    pump_house.location = (-TANK_SITE_WIDTH/2 + 15, -TANK_SITE_LENGTH/3 + 8, 0)
    bpy.data.collections["Infrastructure"].objects.link(pump_house)

    # Office building
    office = create_building(width=10, depth=8, height=5)
    office.location = (-TANK_SITE_WIDTH/2 + 25, TANK_SITE_LENGTH/2 - 15, 0)
    bpy.data.collections["Infrastructure"].objects.link(office)

    # Maintenance shop
    shop = create_building(width=12, depth=10, height=6)
    shop.location = (TANK_SITE_WIDTH/2 - 30, TANK_SITE_LENGTH/2 - 15, 0)
    bpy.data.collections["Infrastructure"].objects.link(shop)

    # Asphalt road loop
    # Main road along length
    road1 = create_road(length=TANK_SITE_LENGTH*0.8)
    road1.location = (0, -TANK_SITE_WIDTH/3, 0)
    road1.rotation_euler.z = math.radians(90)
    bpy.data.collections["Infrastructure"].objects.link(road1)

    # Road along width
    road2 = create_road(length=TANK_SITE_WIDTH*0.8)
    road2.location = (0, TANK_SITE_LENGTH/3, 0)
    bpy.data.collections["Infrastructure"].objects.link(road2)

    # Fencing around perimeter
    # Front fence
    fence1 = create_fence(length=TANK_SITE_WIDTH*0.9)
    fence1.location = (0, TANK_SITE_LENGTH/2 + 5, 0)
    bpy.data.collections["Infrastructure"].objects.link(fence1)

    # Back fence
    fence2 = create_fence(length=TANK_SITE_WIDTH*0.9)
    fence2.location = (0, -TANK_SITE_LENGTH/2 - 5, 0)
    bpy.data.collections["Infrastructure"].objects.link(fence2)

    # Left fence
    fence3 = create_fence(length=TANK_SITE_LENGTH*0.9)
    fence3.location = (-TANK_SITE_WIDTH/2 + 5, 0, 0)
    fence3.rotation_euler.z = math.radians(90)
    bpy.data.collections["Infrastructure"].objects.link(fence3)

    # Right fence
    fence4 = create_fence(length=TANK_SITE_LENGTH*0.9)
    fence4.location = (TANK_SITE_WIDTH/2 - 5, 0, 0)
    fence4.rotation_euler.z = math.radians(90)
    bpy.data.collections["Infrastructure"].objects.link(fence4)

    # Light poles along roads
    for i in range(8):
        light = create_light_pole()
        x = -TANK_SITE_WIDTH/3 + (i * TANK_SITE_LENGTH/6)
        light.location = (x, -TANK_SITE_WIDTH/4, 0)
        bpy.data.collections["Infrastructure"].objects.link(light)

    for i in range(8):
        light = create_light_pole()
        x = -TANK_SITE_WIDTH/3 + (i * TANK_SITE_LENGTH/6)
        light.location = (x, TANK_SITE_WIDTH/4, 0)
        bpy.data.collections["Infrastructure"].objects.link(light)

def apply_materials():
    """Apply basic materials to objects."""
    # Create white material for tanks and infrastructure
    white_mat = bpy.data.materials.new(name="White")
    white_mat.diffuse_color = (1, 1, 1, 1)

    # Create gray material for roads and buildings
    gray_mat = bpy.data.materials.new(name="Gray")
    gray_mat.diffuse_color = (0.5, 0.5, 0.5, 1)

    # Create black material for pipes and fencing
    black_mat = bpy.data.materials.new(name="Black")
    black_mat.diffuse_color = (0, 0, 0, 1)

    # Apply materials to objects
    for obj in bpy.data.objects:
        if "Tank" in obj.name or "Roof" in obj.name or "Pump" in obj.name or "Manifold" in obj.name:
            if obj.data.materials:
                obj.data.materials[0] = white_mat
            else:
                obj.data.materials.append(white_mat)
        elif "Road" in obj.name or "Building" in obj.name or "House" in obj.name:
            if obj.data.materials:
                obj.data.materials[0] = gray_mat
            else:
                obj.data.materials.append(gray_mat)
        elif "Pipe" in obj.name or "Rack" in obj.name or "Fence" in obj.name or "Rail" in obj.name:
            if obj.data.materials:
                obj.data.materials[0] = black_mat
            else:
                obj.data.materials.append(black_mat)

def export_model(output_path, preview_path):
    """Export the model as GLB and PNG preview."""
    # Set up export settings
    bpy.ops.export_scene.gltf(
        filepath=str(output_path),
        export_format='GLB',
        export_yup=True,
        export_apply=True
    )

    # Create preview render
    bpy.context.scene.render.engine = 'BLENDER_WORKBENCH'  # 4.5: BLENDER_EEVEE is now BLENDER_EEVEE_NEXT
    bpy.context.scene.render.image_settings.file_format = 'PNG'
    bpy.context.scene.render.resolution_x = 1024
    bpy.context.scene.render.resolution_y = 768

    # Set up camera
    bpy.ops.object.camera_add(location=(0, -TANK_SITE_LENGTH*2, TANK_SITE_LENGTH))
    bpy.context.scene.camera = bpy.context.active_object
    bpy.context.scene.camera.rotation_euler = (math.radians(63), 0, 0)

    # Render preview
    bpy.context.scene.render.filepath = str(preview_path)
    bpy.ops.render.render(write_still=True)

    return output_path, preview_path

def main():
    # Parse command line arguments (Blender passes them after --)
    import sys
    args = sys.argv

    # Find the index of "--"
    try:
        idx = args.index("--")
        args = args[idx+1:]
    except ValueError:
        args = []

    parser = argparse.ArgumentParser(description="Build tank terminal model")
    parser.add_argument("--seed", type=int, help="Random seed for layout variation")
    parser.add_argument("--out", type=str, required=True, help="Output GLB file path")
    parser.add_argument("--preview", type=str, required=True, help="Output preview PNG file path")
    parsed_args = parser.parse_args(args)

    # Layout tanks
    crude_tanks, product_tanks, domed_tanks = layout_tanks(parsed_args.seed)

    # Layout infrastructure
    layout_infrastructure()

    # Apply materials
    apply_materials()

    # Calculate triangle count
    total_tris = sum(len(obj.data.polygons) for obj in bpy.data.objects if obj.type == 'MESH')
    print(f"Total triangles: {total_tris}")

    # Export model
    output_path = Path(parsed_args.out).resolve()
    preview_path = Path(parsed_args.preview).resolve()

    # Ensure output directories exist
    output_path.parent.mkdir(parents=True, exist_ok=True)
    preview_path.parent.mkdir(parents=True, exist_ok=True)

    export_model(output_path, preview_path)
    print(f"Exported to {output_path}")
    print(f"Preview saved to {preview_path}")

if __name__ == "__main__":
    main()
