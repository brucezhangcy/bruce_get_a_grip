import math
import pathlib
from dataclasses import dataclass
from typing import Any, Dict, Tuple

import numpy as np
import plotly.graph_objects as go
import trimesh
import tyro
from plotly.subplots import make_subplots

from get_a_grip import get_data_folder


@dataclass
class VisualizeObjsArgs:
    meshdata_root_path: pathlib.Path = get_data_folder() / "meshdata"
    max_num_objects_to_visualize: int = 10
    save_to_html: bool = False


def load_obj_mesh(path: pathlib.Path) -> Tuple[np.ndarray, np.ndarray]:
    mesh = trimesh.load(path)
    
    # Handle Scene objects by extracting the first mesh
    if isinstance(mesh, trimesh.Scene):
        # Get the first mesh from the scene
        mesh = list(mesh.geometry.values())[0]
    
    vertices = np.array(mesh.vertices)
    faces = np.array(mesh.faces)
    return vertices, faces


def get_scene_dict() -> Dict[str, Any]:
    return dict(
        xaxis=dict(title="X"),
        yaxis=dict(title="Y"),
        zaxis=dict(title="Z"),
        aspectmode="data",
    )


def get_yup_camera() -> Dict[str, Any]:
    return dict(
        up=dict(x=0, y=1, z=0),
        center=dict(x=0, y=0, z=0),
        eye=dict(x=2.0, y=2.0, z=0.0),
    )


def create_mesh_3d(
    vertices: np.ndarray, faces: np.ndarray, opacity: float = 1.0
) -> go.Mesh3d:
    return go.Mesh3d(
        x=vertices[:, 0],
        y=vertices[:, 1],
        z=vertices[:, 2],
        i=faces[:, 0],
        j=faces[:, 1],
        k=faces[:, 2],
        opacity=opacity,
    )


def main() -> None:
    args = tyro.cli(tyro.conf.FlagConversionOff[VisualizeObjsArgs])
    print("=" * 80)
    print(f"{pathlib.Path(__file__).name} args: {args}")
    print("=" * 80 + "\n")

    assert (
        args.meshdata_root_path.exists()
    ), f"args.meshdata_root_path {args.meshdata_root_path} does not exist"

    # Check if meshdata_root_path points to a specific object directory
    if (args.meshdata_root_path / "coacd" / "decomposed.obj").exists():
        # Single object directory
        obj_files = [args.meshdata_root_path / "coacd" / "decomposed.obj"]
    else:
        # Multiple objects directory
        obj_files = sorted(
            [
                path / "coacd" / "decomposed.obj"
                for path in args.meshdata_root_path.iterdir()
                if (path / "coacd" / "decomposed.obj").exists()
            ]
        )
        obj_files = obj_files[: args.max_num_objects_to_visualize]

    # Create subplots
    N = len(obj_files)
    nrows = math.ceil(math.sqrt(N))
    ncols = math.ceil(N / nrows)
    fig = make_subplots(
        rows=nrows,
        cols=ncols,
        specs=[[{"type": "mesh3d"} for _ in range(ncols)] for _ in range(nrows)],
        subplot_titles=[obj_file.parent.parent.name for obj_file in obj_files],
    )

    # Add each obj file to the subplot
    for index, obj_file in enumerate(obj_files):
        row, col = divmod(index, ncols)
        vertices, faces = load_obj_mesh(obj_file)
        fig.add_trace(
            create_mesh_3d(vertices, faces),
            row=row + 1,
            col=col + 1,
        )

    # plotly uses scene, scene2, scene3, ...
    new_scene_dict = {}
    for i in range(len(obj_files)):
        scene_name = f"scene{i+1}" if i > 0 else "scene"
        new_scene_dict[scene_name] = {
            **get_scene_dict(),
            "camera": get_yup_camera(),
        }

    # Update layout and show figure
    fig.update_layout(
        title=f"3D Models in {args.meshdata_root_path.name}",
        showlegend=False,
        **new_scene_dict,
    )
    
    # Output
    if args.save_to_html:
        import os
        output_folder = "../html_outputs"
        filename = f"objs_visualization_{args.meshdata_root_path.name}.html"
        os.makedirs(output_folder, exist_ok=True)
        output_filepath = os.path.join(output_folder, filename)
        print(f"Saving to {output_filepath}")
        fig.write_html(output_filepath)
    else:
        fig.show()


if __name__ == "__main__":
    main()
