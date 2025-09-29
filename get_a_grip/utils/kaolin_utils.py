import torch

def index_vertices_by_faces(vertices_features, faces):
    """Index vertex features to convert per vertex tensor to per vertex per face tensor.

    Args:
        vertices_features (torch.FloatTensor):
            vertices features, of shape
            (num_points, knum),
            knum is feature dimension, the features could be xyz position,
            rgb color, or even neural network features.
        faces (torch.LongTensor):
            face index, of shape (num_faces, num_vertices).
    Returns:
        (torch.FloatTensor):
            the face features, of shape
            (num_faces, num_vertices, knum).
    """
    assert vertices_features.ndim == 2, \
        "vertices_features must have 2 dimensions of shape (num_points, knum)"
    assert faces.ndim == 2, "faces must have 2 dimensions of shape (num_faces, num_vertices)"

    num_faces, num_vertices_per_face = faces.shape
    num_points, knum = vertices_features.shape

    # Expand faces to include feature dimension
    # faces: (num_faces, num_vertices_per_face) -> (num_faces, num_vertices_per_face, knum)
    faces_expanded = faces.unsqueeze(-1).expand(-1, -1, knum)
    
    # Use torch.gather to index vertices_features by faces
    # vertices_features: (num_points, knum) -> (num_faces, num_vertices_per_face, knum)
    face_features = torch.gather(
        vertices_features.unsqueeze(0).expand(num_faces, -1, -1),
        dim=1,
        index=faces_expanded
    )
    
    assert face_features.shape == (num_faces, num_vertices_per_face, knum), \
        f"Expected shape ({num_faces}, {num_vertices_per_face}, {knum}), got {face_features.shape}"
    
    return face_features