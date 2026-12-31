"""Read triangle positions, authored corner normals and material slots in Blender."""


def read_mesh(mesh, read):
    p = read(mesh.vertices, 'co', 3)
    mesh.calc_loop_triangles()
    ids = read(mesh.loop_triangles, 'vertices', 3, 'i')
    loop = read(mesh.loop_triangles, 'loops', 3, 'i')
    normals = read(mesh.corner_normals, 'vector', 3)[loop]
    slots = read(mesh.loop_triangles, 'material_index', 1, 'i').ravel()
    return p[ids], normals, slots
