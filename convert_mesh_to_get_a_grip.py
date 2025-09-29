#!/usr/bin/env python3
"""
Script to convert downloaded mesh to get_a_grip format
"""

import trimesh
import os
import shutil
import argparse
from pathlib import Path

def convert_mesh_to_get_a_grip(input_mesh_path, object_name, meshdata_root, filter_large_surfaces=True):
    """
    Convert a mesh file to get_a_grip format
    
    Args:
        input_mesh_path: Path to input mesh file (GLB/GLTF)
        object_name: Name for the object (will be used as directory name)
        meshdata_root: Root directory for meshdata
        filter_large_surfaces: Whether to filter out large flat surfaces (like desks)
    """
    
    print(f"Converting {input_mesh_path} to get_a_grip format...")
    
    # Load the mesh
    mesh = trimesh.load(input_mesh_path)
    
    # Handle Scene objects by extracting the first mesh
    if hasattr(mesh, 'geometry'):
        mesh = list(mesh.geometry.values())[0]
    
    # Filter out large surfaces if requested
    if filter_large_surfaces:
        print("Filtering out large surfaces...")
        # Get mesh bounds
        bounds = mesh.bounds
        size = bounds[1] - bounds[0]
        
        # If the mesh is very large in X or Z compared to Y, try to filter
        if (size[0] > 8 or size[2] > 8) and size[1] < 4:
            # Split mesh into connected components
            components = mesh.split(only_watertight=False)
            if len(components) > 1:
                print(f"Found {len(components)} components, selecting the most compact one...")
                # Select the component with the best volume to surface area ratio (more compact)
                best_component = None
                best_ratio = 0
                
                for component in components:
                    if component.is_watertight and component.volume > 0:
                        ratio = component.volume / component.area
                        if ratio > best_ratio:
                            best_ratio = ratio
                            best_component = component
                
                if best_component is not None:
                    mesh = best_component
                    print(f"Selected component with volume/area ratio: {best_ratio:.4f}")
                else:
                    # Fallback: select smallest component by bounding box volume
                    mesh = min(components, key=lambda c: (c.bounds[1] - c.bounds[0]).prod())
                    print("Selected smallest component by bounding box")
    
    # Create directory structure
    object_dir = Path(meshdata_root) / object_name
    coacd_dir = object_dir / "coacd"
    coacd_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"Created directory: {coacd_dir}")
    
    # Export as OBJ (decomposed.obj)
    decomposed_path = coacd_dir / "decomposed.obj"
    mesh.export(str(decomposed_path))
    print(f"Exported decomposed.obj to: {decomposed_path}")
    
    # Create a simple convex piece (for now, just copy the main mesh)
    convex_piece_path = coacd_dir / "coacd_convex_piece_0.obj"
    shutil.copy(str(decomposed_path), str(convex_piece_path))
    print(f"Created convex piece: {convex_piece_path}")
    
    # Create model.config
    model_config_content = f"""<?xml version="1.0"?>
<model>
  <name>{object_name}</name>
  <version>1.0</version>
  <sdf version="1.4">coacd.urdf</sdf>
  <author>
    <name>Auto-generated</name>
    <email>auto@example.com</email>
  </author>
  <description>
    {object_name} mesh converted for get_a_grip
  </description>
</model>
"""
    
    model_config_path = coacd_dir / "model.config"
    with open(model_config_path, 'w') as f:
        f.write(model_config_content)
    print(f"Created model.config: {model_config_path}")
    
    # Create simple URDF
    urdf_content = f"""<robot name="root">
  <link name="link_coacd_convex_piece_0">
    <inertial>
      <origin xyz="0 0 0" rpy="0 0 0"/>
      <inertia ixx="1.0E-03" ixy="0" ixz="0" iyy="1.0E-03" iyz="0" izz="1.0E-03"/>
    </inertial>
    <visual>
      <origin xyz="0 0 0" rpy="0 0 0"/>
      <geometry>
        <mesh filename="coacd_convex_piece_0.obj" scale="1.0 1.0 1.0"/>
      </geometry>
      <material name="">
        <color rgba="0.75 0.75 0.75 1"/>
      </material>
    </visual>
    <collision>
      <origin xyz="0 0 0" rpy="0 0 0"/>
      <geometry>
        <mesh filename="coacd_convex_piece_0.obj" scale="1.0 1.0 1.0"/>
      </geometry>
    </collision>
  </link>
</robot>
"""
    
    urdf_path = coacd_dir / "coacd.urdf"
    with open(urdf_path, 'w') as f:
        f.write(urdf_content)
    print(f"Created URDF: {urdf_path}")
    
    # Create decomposed_log.txt
    log_content = f"""Mesh conversion log for {object_name}
Original file: {input_mesh_path}
Converted on: $(date)
Vertices: {len(mesh.vertices) if hasattr(mesh, 'vertices') else 'Unknown'}
Faces: {len(mesh.faces) if hasattr(mesh, 'faces') else 'Unknown'}
"""
    
    log_path = coacd_dir / "decomposed_log.txt"
    with open(log_path, 'w') as f:
        f.write(log_content)
    print(f"Created log: {log_path}")
    
    print(f"\nSuccessfully converted {object_name} to get_a_grip format!")
    print(f"Object directory: {object_dir}")
    
    return str(object_dir)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Convert mesh files to get_a_grip format')
    parser.add_argument('input_mesh', help='Path to input mesh file (GLB/GLTF/OBJ)')
    parser.add_argument('object_name', help='Name for the object (will be used as directory name)')
    parser.add_argument('--meshdata_root', default='/Users/zhangchangyang/Downloads/get_a_grip/data/meshdata', 
                       help='Root directory for meshdata (default: ./data/meshdata)')
    parser.add_argument('--no-filter', action='store_true', help='Disable filtering of large surfaces')
    
    args = parser.parse_args()
    
    convert_mesh_to_get_a_grip(args.input_mesh, args.object_name, args.meshdata_root,
                              filter_large_surfaces=not args.no_filter)