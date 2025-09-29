import torch


def index_vertices_by_faces(vertices_features, faces):
    """Index vertex features to convert per vertex tensor to per vertex per face tensor.

    Args:
        vertices_features (torch.FloatTensor):
            vertices features, of shape (num_points, knum),
            knum is feature dimension, the features could be xyz position,
            rgb color, or even neural network features.
        faces (torch.LongTensor):
            face index, of shape (num_faces, num_vertices).
    Returns:
        (torch.FloatTensor):
            the face features, of shape (num_faces, num_vertices, knum).
    """
    assert vertices_features.ndim == 2, \
        "vertices_features must have 2 dimensions of shape (num_points, knum)"
    assert faces.ndim == 2, "faces must have 2 dimensions of shape (num_faces, num_vertices)"

    num_faces, num_vertices = faces.shape
    knum = vertices_features.shape[-1]

    # Use advanced indexing to gather vertex features for each face
    face_features = vertices_features[faces]  # Shape: (num_faces, num_vertices, knum)
    
    assert face_features.shape == (num_faces, num_vertices, knum), \
        f"face_features must have shape ({num_faces}, {num_vertices}, {knum}), got {face_features.shape}"
    
    return face_features