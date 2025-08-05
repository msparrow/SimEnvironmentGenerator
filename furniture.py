import trimesh
from trimesh import transformations

def create_table(table_top_size=(1.2, 0.8, 0.05), leg_height=0.7, leg_radius=0.05):
    """Creates a simple table mesh."""
    table_top = trimesh.creation.box(extents=table_top_size)
    table_top.visual.face_colors = [139, 69, 19, 255]  # Brown

    legs = []
    for i in [-1, 1]:
        for j in [-1, 1]:
            leg_transform = transformations.translation_matrix([
                i * (table_top_size[0] / 2 - leg_radius),
                j * (table_top_size[1] / 2 - leg_radius),
                -leg_height / 2
            ])
            leg = trimesh.creation.cylinder(radius=leg_radius, height=leg_height, transform=leg_transform)
            leg.visual.face_colors = [139, 69, 19, 255]
            legs.append(leg)

    table = trimesh.util.concatenate([table_top] + legs)
    return table

def create_chair(seat_size=(0.5, 0.5, 0.05), leg_height=0.4, back_height=0.5, leg_radius=0.04):
    """Creates a simple chair mesh."""
    seat = trimesh.creation.box(extents=seat_size)
    seat.visual.face_colors = [160, 82, 45, 255] # Sienna

    legs = []
    for i in [-1, 1]:
        for j in [-1, 1]:
            leg_transform = transformations.translation_matrix([
                i * (seat_size[0] / 2 - leg_radius),
                j * (seat_size[1] / 2 - leg_radius),
                -leg_height / 2
            ])
            leg = trimesh.creation.cylinder(radius=leg_radius, height=leg_height, transform=leg_transform)
            leg.visual.face_colors = [160, 82, 45, 255]
            legs.append(leg)
    
    back_transform = transformations.translation_matrix([
        0, -seat_size[1]/2 + 0.02, back_height/2
    ])
    backrest = trimesh.creation.box(extents=(seat_size[0], 0.04, back_height), transform=back_transform)
    backrest.visual.face_colors = [160, 82, 45, 255]

    chair = trimesh.util.concatenate([seat] + legs + [backrest])
    return chair

def create_sofa(sofa_size=(2.0, 0.9, 0.8), seat_height=0.4, back_height=0.4):
    """Creates a simple sofa mesh."""
    base = trimesh.creation.box(extents=(sofa_size[0], sofa_size[1], seat_height))
    base.visual.face_colors = [100, 100, 100, 255] # Grey

    back_transform = transformations.translation_matrix([
        0, -sofa_size[1]/2 + 0.1, seat_height/2 + back_height/2
    ])
    backrest = trimesh.creation.box(extents=(sofa_size[0], 0.2, back_height), transform=back_transform)
    backrest.visual.face_colors = [100, 100, 100, 255]

    sofa = trimesh.util.concatenate([base, backrest])
    return sofa

def create_bookshelf(shelf_size=(1.0, 0.3, 1.8), shelf_thickness=0.05):
    """Creates a simple bookshelf mesh."""
    sides = []
    for i in [-1, 1]:
        side_transform = transformations.translation_matrix([i * (shelf_size[0] / 2 - shelf_thickness / 2), 0, 0])
        side = trimesh.creation.box(extents=(shelf_thickness, shelf_size[1], shelf_size[2]), transform=side_transform)
        side.visual.face_colors = [139, 69, 19, 255]
        sides.append(side)

    shelves = []
    for i in range(4):
        shelf_transform = transformations.translation_matrix([0, 0, i * (shelf_size[2] / 3) - shelf_size[2]/2 + shelf_thickness])
        shelf = trimesh.creation.box(extents=(shelf_size[0] - shelf_thickness*2, shelf_size[1], shelf_thickness), transform=shelf_transform)
        shelf.visual.face_colors = [139, 69, 19, 255]
        shelves.append(shelf)

    bookshelf = trimesh.util.concatenate(sides + shelves)
    return bookshelf
