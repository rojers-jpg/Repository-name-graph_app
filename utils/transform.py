import math
import copy


def apply_linear_transform(point, matrix):
    """
    point  = (x, y)
    matrix = [[a, b],
              [c, d]]
    """

    x, y = point

    a = matrix[0][0]
    b = matrix[0][1]
    c = matrix[1][0]
    d = matrix[1][1]

    new_x = a * x + b * y
    new_y = c * x + d * y

    return (new_x, new_y)


def calculate_distance(point1, point2):
    x1, y1 = point1
    x2, y2 = point2

    return math.sqrt(
        (x2 - x1) ** 2 +
        (y2 - y1) ** 2
    )


def transform_graph(G, matrix):
    """
    Mengubah posisi node dan menghitung ulang
    seluruh bobot edge berdasarkan posisi baru.
    """

    H = copy.deepcopy(G)

    # Simpan posisi awal
    for node in H.nodes:
        if "base_pos" not in H.nodes[node]:
            H.nodes[node]["base_pos"] = H.nodes[node]["pos"]

    # Transformasi posisi node
    for node in H.nodes:
        original_pos = H.nodes[node]["base_pos"]

        transformed_pos = apply_linear_transform(
            original_pos,
            matrix
        )

        H.nodes[node]["pos"] = transformed_pos

    # Hitung ulang jarak setiap edge
    for u, v in H.edges:
        pos_u = H.nodes[u]["pos"]
        pos_v = H.nodes[v]["pos"]

        distance = calculate_distance(
            pos_u,
            pos_v
        )

        H[u][v]["weight"] = distance

    return H
    