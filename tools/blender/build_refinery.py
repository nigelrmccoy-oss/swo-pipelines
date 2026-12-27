#!/usr/bin/env python3
"""
Build a realistic petroleum refinery model for the SCADA-style control room game.
Exports a GLB file and preview PNG with proper dimensions and triangle budget.
"""

import argparse
import math
import os
import sys
from typing import List, Tuple

# Blender imports (will be available when running in Blender)
try:
    import bpy
    import bmesh
    from mathutils import Vector, Matrix
except ImportError:
    pass

class RefineryBuilder:
    """Build a realistic petroleum refinery model."""

    def __init__(self, decommissioned: bool = False):
        self.decommissioned = decommissioned
        self.site_size = (1200, 800)  # ESTIMATE: 1200m x 800m site
        self.process_area = (600, 400)  # Process area in center
        self.origin = Vector((0, 0, 0))
        self.materials = {}
        self.output_path = None
        self.preview_path = None

    def create_materials(self):
        """Create basic materials for the refinery."""
        # Steel material
        steel_mat = bpy.data.materials.new(name="Steel")
        steel_mat.use_nodes = True
        nodes = steel_mat.node_tree.nodes
        nodes.clear()
        bsdf = nodes.new(type='ShaderNodeBsdfPrincipled')
        bsdf.inputs['Base Color'].default_value = (0.5, 0.5, 0.6, 1)  # Gray-blue steel
        bsdf.inputs['Metallic'].default_value = 0.8
        bsdf.inputs['Roughness'].default_value = 0.3
        output = nodes.new(type='ShaderNodeOutputMaterial')
        steel_mat.node_tree.links.new(bsdf.outputs['BSDF'], output.inputs['Surface'])
        self.materials['steel'] = steel_mat

        # Concrete material
        concrete_mat = bpy.data.materials.new(name="Concrete")
        concrete_mat.use_nodes = True
        nodes = concrete_mat.node_tree.nodes
        nodes.clear()
        bsdf = nodes.new(type='ShaderNodeBsdfPrincipled')
        bsdf.inputs['Base Color'].default_value = (0.7, 0.7, 0.65, 1)  # Concrete color
        bsdf.inputs['Roughness'].default_value = 0.7
        output = nodes.new(type='ShaderNodeOutputMaterial')
        concrete_mat.node_tree.links.new(bsdf.outputs['BSDF'], output.inputs['Surface'])
        self.materials['concrete'] = concrete_mat

        # Rust material (for decommissioned)
        rust_mat = bpy.data.materials.new(name="Rust")
        rust_mat.use_nodes = True
        nodes = rust_mat.node_tree.nodes
        nodes.clear()
        bsdf = nodes.new(type='ShaderNodeBsdfPrincipled')
        bsdf.inputs['Base Color'].default_value = (0.4, 0.15, 0.1, 1)  # Rust color
        bsdf.inputs['Roughness'].default_value = 0.8
        output = nodes.new(type='ShaderNodeOutputMaterial')
        rust_mat.node_tree.links.new(bsdf.outputs['BSDF'], output.inputs['Surface'])
        self.materials['rust'] = rust_mat

    def create_cylinder(self, location: Vector, radius: float, height: float,
                       material_name: str = 'steel', segments: int = 32) -> bpy.types.Object:
        """Create a cylinder at given location with specified dimensions."""
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=segments,
            radius=radius,
            depth=height,
            location=location
        )
        obj = bpy.context.active_object
        obj.data.materials.clear()
        if material_name in self.materials:
            obj.data.materials.append(self.materials[material_name])
        return obj

    def create_box(self, location: Vector, dimensions: Tuple[float, float, float],
                  material_name: str = 'steel') -> bpy.types.Object:
        """Create a box at given location with specified dimensions."""
        bpy.ops.mesh.primitive_cube_add(size=1, location=location)
        obj = bpy.context.active_object
        obj.scale = dimensions
        obj.data.materials.clear()
        if material_name in self.materials:
            obj.data.materials.append(self.materials[material_name])
        return obj

    def create_crude_distillation_unit(self):
        """Create the crude distillation unit with atmospheric and vacuum columns."""
        # Position in process area
        pos_x, pos_y = 0, 200  # ESTIMATE: position in site

        # Atmospheric column (6m diameter × 50m height)
        atm_col = self.create_cylinder(
            Vector((pos_x, pos_y, 25)),  # Center at 25m height
            radius=3,
            height=50,
            material_name='steel'
        )
        atm_col.name = "Atmospheric_Column"

        # Vacuum column (10m diameter × 35m with narrower top)
        vac_col = self.create_cylinder(
            Vector((pos_x + 20, pos_y, 17.5)),  # Center at 17.5m height
            radius=5,
            height=35,
            material_name='steel'
        )
        vac_col.name = "Vacuum_Column"

        # Fired crude heater box with 2 stacks (60m)
        heater_box = self.create_box(
            Vector((pos_x - 15, pos_y + 30, 10)),
            dimensions=(30, 20, 20),
            material_name='steel'
        )
        heater_box.name = "Crude_Heater"

        # Add stacks to heater
        for i in range(2):
            stack = self.create_cylinder(
                Vector((pos_x - 15 + (i * 10), pos_y + 30, 30)),
                radius=1,
                height=60,
                material_name='steel'
            )
            stack.name = f"Crude_Heater_Stack_{i+1}"

        # Heat exchanger banks
        for i in range(3):
            exchanger = self.create_box(
                Vector((pos_x + 40 + (i * 8), pos_y, 5)),
                dimensions=(12, 6, 4),
                material_name='steel'
            )
            exchanger.name = f"Heat_Exchanger_{i+1}"

        # Fin-fan coolers on pipe rack
        cooler = self.create_box(
            Vector((pos_x + 50, pos_y, 8)),
            dimensions=(10, 8, 2),
            material_name='steel'
        )
        cooler.name = "Fin_Fan_Cooler"

    def create_fluid_catalytic_cracker(self):
        """Create the FCC unit with reactor, regenerator, and fractionator."""
        # Position in process area
        pos_x, pos_y = 0, -200  # ESTIMATE: position in site

        # Main fractionator column (6m × 45m)
        frac_col = self.create_cylinder(
            Vector((pos_x, pos_y, 22.5)),  # Center at 22.5m height
            radius=3,
            height=45,
            material_name='steel'
        )
        frac_col.name = "FCC_Fractionator"

        # Reactor vessel (side by side with regenerator)
        reactor = self.create_cylinder(
            Vector((pos_x - 15, pos_y, 10)),
            radius=4,
            height=30,
            material_name='steel'
        )
        reactor.name = "FCC_Reactor"

        # Regenerator vessel
        regen = self.create_cylinder(
            Vector((pos_x + 15, pos_y, 10)),
            radius=5,
            height=35,
            material_name='steel'
        )
        regen.name = "FCC_Regenerator"

        # FCC stack (70m tall)
        fcc_stack = self.create_cylinder(
            Vector((pos_x + 25, pos_y, 35)),
            radius=1.5,
            height=70,
            material_name='steel'
        )
        fcc_stack.name = "FCC_Stack"

        # Cyclones/riser piping (simplified as small cylinders)
        for i in range(4):
            cyclone = self.create_cylinder(
                Vector((pos_x - 10 + (i * 5), pos_y + 20, 20)),
                radius=0.5,
                height=8,
                material_name='steel'
            )
            cyclone.name = f"FCC_Cyclone_{i+1}"

    def create_delayed_coker(self):
        """Create the delayed coker with coke drums and derrick."""
        # Position in process area
        pos_x, pos_y = 300, 0  # ESTIMATE: position in site

        # Concrete base for coke drums
        base = self.create_box(
            Vector((pos_x, pos_y, 2)),
            dimensions=(40, 40, 4),
            material_name='concrete'
        )
        base.name = "Coker_Base"

        # Two pairs of coke drums (8m × 30m)
        for pair in range(2):
            for drum in range(2):
                coke_drum = self.create_cylinder(
                    Vector((pos_x - 15 + (pair * 20), pos_y - 10 + (drum * 10), 15)),
                    radius=4,
                    height=30,
                    material_name='steel'
                )
                coke_drum.name = f"Coke_Drum_{pair+1}_{drum+1}"

        # Lattice derrick (80m total height)
        derrick_base = self.create_box(
            Vector((pos_x, pos_y + 25, 4)),
            dimensions=(10, 10, 8),
            material_name='steel'
        )
        derrick_base.name = "Derrick_Base"

        # Derrick structure (simplified as a tall box)
        derrick = self.create_box(
            Vector((pos_x, pos_y + 25, 40)),
            dimensions=(6, 6, 80),
            material_name='steel'
        )
        derrick.name = "Derrick_Structure"

    def create_hydrotreaters_and_reformer(self):
        """Create hydrotreaters and reformer units."""
        # Position in process area
        pos_x, pos_y = -300, 0  # ESTIMATE: position in site

        # Reactor vessels
        for i in range(3):
            reactor = self.create_cylinder(
                Vector((pos_x - 20 + (i * 15), pos_y, 8)),
                radius=2.5,
                height=25,
                material_name='steel'
            )
            reactor.name = f"Reactor_{i+1}"

        # Columns (20-35m)
        for i in range(2):
            column = self.create_cylinder(
                Vector((pos_x + 30, pos_y - 15 + (i * 20), 10 + (i * 10))),
                radius=2,
                height=25 + (i * 10),
                material_name='steel'
            )
            column.name = f"Column_{i+1}"

        # Box heater
        heater = self.create_box(
            Vector((pos_x + 40, pos_y, 8)),
            dimensions=(15, 12, 10),
            material_name='steel'
        )
        heater.name = "Reformer_Heater"

    def create_sulphur_recovery_unit(self):
        """Create sulphur recovery unit with incinerator stack, flare stacks, and cooling tower."""
        # Position in process area
        pos_x, pos_y = 400, -200  # ESTIMATE: position in site

        # Incinerator stack (90m tall)
        incinerator = self.create_cylinder(
            Vector((pos_x, pos_y, 45)),
            radius=1.2,
            height=90,
            material_name='steel'
        )
        incinerator.name = "Incinerator_Stack"

        # Flare stacks (80-100m)
        for i in range(3):
            flare_height = 80 + (i * 5)  # Varying heights
            flare = self.create_cylinder(
                Vector((pos_x + 20 + (i * 15), pos_y, flare_height / 2)),
                radius=1.5,
                height=flare_height,
                material_name='steel'
            )
            flare.name = f"Flare_Stack_{i+1}"

        # Cooling tower (80 × 15 × 15m)
        tower_base = self.create_box(
            Vector((pos_x - 30, pos_y + 40, 2)),
            dimensions=(80, 15, 4),
            material_name='steel'
        )
        tower_base.name = "Cooling_Tower_Base"

        # Cooling tower structure
        tower_structure = self.create_box(
            Vector((pos_x - 30, pos_y + 40, 42)),
            dimensions=(80, 15, 80),
            material_name='steel'
        )
        tower_structure.name = "Cooling_Tower_Structure"

        # Fan stacks on cooling tower
        for i in range(6):
            fan = self.create_cylinder(
                Vector((pos_x - 30 + (i * 13.3), pos_y + 40, 82)),
                radius=2,
                height=4,
                material_name='steel'
            )
            fan.name = f"Cooling_Tower_Fan_{i+1}"

        # Wastewater treatment area
        # Round clarifiers
        for i in range(3):
            clarifier = self.create_cylinder(
                Vector((pos_x + 50, pos_y - 30 + (i * 15), 5)),
                radius=8,
                height=10,
                material_name='concrete'
            )
            clarifier.name = f"Clarifier_{i+1}"

        # Rectangular basins
        for i in range(2):
            basin = self.create_box(
                Vector((pos_x + 50, pos_y - 60 + (i * 20), 3)),
                dimensions=(20, 30, 6),
                material_name='concrete'
            )
            basin.name = f"Basin_{i+1}"

    def create_pipe_rack_and_buildings(self):
        """Create pipe rack spine and various buildings."""
        # Pipe rack spine (3 tiers, 8m wide, running through process area)
        rack_length = 500  # ESTIMATE: length of pipe rack
        rack_width = 8
        rack_height = 24  # 3 tiers at 8m each

        # Main pipe rack structure
        rack_base = self.create_box(
            Vector((0, -100, 2)),
            dimensions=(rack_length, rack_width, 4),
            material_name='steel'
        )
        rack_base.name = "Pipe_Rack_Base"

        # Middle tier
        rack_middle = self.create_box(
            Vector((0, -100, 8)),
            dimensions=(rack_length, rack_width, 4),
            material_name='steel'
        )
        rack_middle.name = "Pipe_Rack_Middle"

        # Top tier
        rack_top = self.create_box(
            Vector((0, -100, 16)),
            dimensions=(rack_length, rack_width, 4),
            material_name='steel'
        )
        rack_top.name = "Pipe_Rack_Top"

        # Support columns
        for i in range(0, rack_length, 20):
            col = self.create_cylinder(
                Vector((i - rack_length/2, -100, 2)),
                radius=0.3,
                height=20,
                material_name='steel'
            )
            col.name = f"Pipe_Rack_Column_{i//20 + 1}"

        # Control building
        control_building = self.create_box(
            Vector((-50, -150, 8)),
            dimensions=(40, 30, 15),
            material_name='steel'
        )
        control_building.name = "Control_Building"

        # Warehouses (2 buildings)
        for i in range(2):
            warehouse = self.create_box(
                Vector((-100 + (i * 60), -200, 4)),
                dimensions=(50, 40, 8),
                material_name='steel'
            )
            warehouse.name = f"Warehouse_{i+1}"

        # Substation
        substation = self.create_box(
            Vector((-150, -250, 6)),
            dimensions=(30, 25, 12),
            material_name='steel'
        )
        substation.name = "Substation"

        # Fire hall
        fire_hall = self.create_box(
            Vector((-200, -250, 6)),
            dimensions=(40, 30, 10),
            material_name='steel'
        )
        fire_hall.name = "Fire_Hall"

    def create_rail_yard_and_truck_rack(self):
        """Create rail yard with tank cars and truck rack."""
        # Rail yard
        rail_area = self.create_box(
            Vector((200, -300, 1)),
            dimensions=(100, 80, 2),
            material_name='concrete'
        )
        rail_area.name = "Rail_Yard"

        # Tank cars on rails
        for i in range(5):
            tank_car = self.create_cylinder(
                Vector((200 + (i * 15), -300, 4)),
                radius=2.5,
                height=6,
                material_name='steel'
            )
            tank_car.name = f"Tank_Car_{i+1}"

        # Truck rack
        truck_rack = self.create_box(
            Vector((250, -350, 4)),
            dimensions=(60, 40, 6),
            material_name='concrete'
        )
        truck_rack.name = "Truck_Rack"

    def create_tank_farms(self):
        """Create tank farms with various tank types."""
        # Position around process area
        tank_positions = [
            (-300, 300), (300, 300),
            (-300, -350), (300, -350)
        ]

        for idx, (pos_x, pos_y) in enumerate(tank_positions):
            # Floating roof tanks (20-80m diameter)
            for i in range(8):
                tank_diameter = 20 + (i * 7.5)  # Varying sizes
                tank_height = 15 + (tank_diameter * 0.3)

                # Tank shell
                tank = self.create_cylinder(
                    Vector((pos_x + (i * 15), pos_y, tank_height / 2)),
                    radius=tank_diameter / 2,
                    height=tank_height,
                    material_name='steel'
                )
                tank.name = f"Tank_Farm_{idx+1}_Tank_{i+1}"

                # Floating roof (simplified as smaller cylinder)
                if not self.decommissioned or (self.decommissioned and i % 2 == 0):
                    roof = self.create_cylinder(
                        Vector((pos_x + (i * 15), pos_y, tank_height - 2)),
                        radius=(tank_diameter / 2) * 0.95,
                        height=2,
                        material_name='steel'
                    )
                    roof.name = f"Tank_Farm_{idx+1}_Roof_{i+1}"

                # Tank bund (concrete ring around tank)
                bund = self.create_cylinder(
                    Vector((pos_x + (i * 15), pos_y, 1)),
                    radius=(tank_diameter / 2) * 1.2,
                    height=1,
                    material_name='concrete'
                )
                bund.name = f"Tank_Farm_{idx+1}_Bund_{i+1}"

            # Cone and dome roof tanks
            for i in range(3):
                tank_diameter = 30 + (i * 10)
                tank_height = 20 + (tank_diameter * 0.4)

                tank = self.create_cylinder(
                    Vector((pos_x + (8 * 15) + (i * 20), pos_y, tank_height / 2)),
                    radius=tank_diameter / 2,
                    height=tank_height,
                    material_name='steel'
                )
                tank.name = f"Tank_Farm_{idx+1}_Cone_Tank_{i+1}"

                # Dome roof (simplified as hemisphere)
                bpy.ops.mesh.primitive_uv_sphere_add(
                    radius=(tank_diameter / 2) * 0.8,
                    location=Vector((pos_x + (8 * 15) + (i * 20), pos_y, tank_height - (tank_diameter / 4)))
                )
                dome = bpy.context.active_object
                dome.scale.z = 0.5  # Flatten to make it more dome-like
                dome.data.materials.clear()
                dome.data.materials.append(self.materials['steel'])
                dome.name = f"Tank_Farm_{idx+1}_Dome_{i+1}"

            # LPG spheres (15m diameter)
            for i in range(2):
                sphere = bpy.ops.mesh.primitive_uv_sphere_add(
                    radius=7.5,
                    location=Vector((pos_x + (11 * 15) + (i * 15), pos_y, 7.5))
                )
                sphere_obj = bpy.context.active_object
                sphere_obj.data.materials.clear()
                sphere_obj.data.materials.append(self.materials['steel'])
                sphere_obj.name = f"Tank_Farm_{idx+1}_Sphere_{i+1}"

            # Bullet tanks
            for i in range(2):
                bullet = self.create_cylinder(
                    Vector((pos_x + (13 * 15) + (i * 10), pos_y, 8)),
                    radius=4,
                    height=16,
                    material_name='steel'
                )
                bullet.name = f"Tank_Farm_{idx+1}_Bullet_{i+1}"

    def apply_decommissioned_effects(self):
        """Apply visual effects for decommissioned refinery."""
        # Change materials to rust
        for obj in bpy.data.objects:
            if obj.type == 'MESH' and obj.data.materials:
                obj.data.materials.clear()
                obj.data.materials.append(self.materials['rust'])

        # Add grass patches (simplified as planes)
        grass_mat = bpy.data.materials.new(name="Grass")
        grass_mat.use_nodes = True
        nodes = grass_mat.node_tree.nodes
        nodes.clear()
        bsdf = nodes.new(type='ShaderNodeBsdfPrincipled')
        bsdf.inputs['Base Color'].default_value = (0.1, 0.4, 0.1, 1)  # Grass green
        bsdf.inputs['Roughness'].default_value = 0.9
        output = nodes.new(type='ShaderNodeOutputMaterial')
        grass_mat.node_tree.links.new(bsdf.outputs['BSDF'], output.inputs['Surface'])

        # Add grass patches in empty areas
        for i in range(5):
            bpy.ops.mesh.primitive_plane_add(
                size=20,
                location=Vector((-400 + (i * 100), -300, 0.1))
            )
            grass = bpy.context.active_object
            grass.data.materials.clear()
            grass.data.materials.append(grass_mat)
            grass.name = f"Grass_Patch_{i+1}"

    def build_refinery(self):
        """Build the complete refinery model."""
        # Clear existing scene
        bpy.ops.wm.read_factory_settings(use_empty=True)

        # Create materials
        self.create_materials()

        # Build main process units
        self.create_crude_distillation_unit()
        self.create_fluid_catalytic_cracker()
        self.create_delayed_coker()
        self.create_hydrotreaters_and_reformer()

        # Build additional units and infrastructure
        self.create_sulphur_recovery_unit()
        self.create_pipe_rack_and_buildings()
        self.create_rail_yard_and_truck_rack()
        self.create_tank_farms()

        # Apply decommissioned effects if needed
        if self.decommissioned:
            self.apply_decommissioned_effects()

    def export_model(self):
        """Export the model as GLB and create preview."""
        # Export GLB
        bpy.ops.export_scene.gltf(
            filepath=self.output_path,
            export_format='GLB',
            export_yup=True,
            use_selection=False
        )

        # Create preview render if path is provided
        if self.preview_path:
            self.setup_camera()
            bpy.context.scene.render.filepath = self.preview_path
            bpy.ops.render.render(write_still=True)

        # Print triangle count
        triangle_count = sum(obj.data.polygons.__len__() for obj in bpy.data.objects if obj.type == 'MESH')
        print(f"Exported refinery model with {triangle_count} triangles")

    def setup_camera(self):
        """Setup camera for preview render."""
        # Clear existing camera
        for obj in bpy.data.objects:
            if obj.type == 'CAMERA':
                bpy.data.objects.remove(obj)

        # Add new camera
        bpy.ops.object.camera_add(location=(0, -400, 200))
        cam = bpy.context.active_object
        cam.rotation_euler = (math.radians(60), 0, math.radians(10))
        bpy.context.scene.camera = cam

        # Setup render settings
        bpy.context.scene.render.resolution_x = 800
        bpy.context.scene.render.resolution_y = 600
        bpy.context.scene.render.engine = 'BLENDER_WORKBENCH'

def main():
    """Main entry point."""
    # Skip argparse when running in Blender to avoid argument parsing issues
    # Blender passes script args after '--'
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]

    parser = argparse.ArgumentParser(description="Build a petroleum refinery model.")
    parser.add_argument("--decommissioned", action="store_true",
                       help="Build decommissioned refinery with rust effects")
    parser.add_argument("--out", required=True,
                       help="Output path for GLB file")
    parser.add_argument("--preview", required=False,
                       help="Output path for preview PNG (optional)")

    # Parse known args only to avoid errors
    args, unknown = parser.parse_known_args(argv)

    # Extract output path from unknown args if needed
    for arg in unknown:
        if arg.startswith('--out='):
            args.out = arg.replace('--out=', '')
        elif arg.startswith('--preview='):
            args.preview = arg.replace('--preview=', '')

    # Initialize and build refinery
    builder = RefineryBuilder(decommissioned=args.decommissioned)
    builder.output_path = os.path.abspath(args.out)
    builder.preview_path = os.path.abspath(args.preview) if args.preview else None
    os.makedirs(os.path.dirname(builder.output_path), exist_ok=True)
    if builder.preview_path:
        os.makedirs(os.path.dirname(builder.preview_path), exist_ok=True)
    builder.build_refinery()
    builder.export_model()

if __name__ == "__main__":
    main()
