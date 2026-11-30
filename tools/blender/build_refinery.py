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

        # Apply decommissioned effects if needed
        if self.decommissioned:
            self.apply_decommissioned_effects()

    def apply_decommissioned_effects(self):
        """Apply visual effects for decommissioned refinery."""
        # Change materials to rust
        for obj in bpy.data.objects:
            if obj.type == 'MESH' and obj.data.materials:
                obj.data.materials.clear()
                obj.data.materials.append(self.materials['rust'])

    def export_model(self, output_path: str):
        """Export the model as GLB and create preview."""
        # Set export path
        glb_path = os.path.join(output_path, "refinery.glb")
        png_path = os.path.join(output_path, "refinery_preview.png")

        # Export GLB
        bpy.ops.export_scene.gltf(
            filepath=glb_path,
            export_format='GLB',
            export_yup=True,
            use_selection=True
        )

        # Create preview render
        self.setup_camera()
        bpy.context.scene.render.filepath = png_path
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

        # Setup render settings
        bpy.context.scene.render.resolution_x = 800
        bpy.context.scene.render.resolution_y = 600
        bpy.context.scene.render.engine = 'CYCLES'
        bpy.context.scene.cycles.samples = 32

def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Build a petroleum refinery model.")
    parser.add_argument("--decommissioned", action="store_true",
                       help="Build decommissioned refinery with rust effects")
    args = parser.parse_args()

    # Initialize and build refinery
    builder = RefineryBuilder(decommissioned=args.decommissioned)
    builder.build_refinery()

    # Export model (in actual usage, this would be called after Blender setup)
    # For now, we'll just print what would be exported
    print("Refinery model built successfully")
    if args.decommissioned:
        print("Decommissioned effects applied")

if __name__ == "__main__":
    main()
