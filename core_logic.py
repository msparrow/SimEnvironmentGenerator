import trimesh
import random
import numpy
from trimesh import transformations
from trimesh.viewer import SceneViewer
from trimesh.scene import lighting
from PIL import Image
from furniture import create_table, create_chair, create_sofa, create_bookshelf

active_viewers = []

def create_door_and_window(wall, wall_width, wall_height, wall_thickness):
    """
    Creates a door and a window and subtracts them from the wall.
    Returns the modified wall and the frames for the door and window.
    """
    # Door dimensions
    door_width = 0.9
    door_height = 2.1
    door_position = random.uniform(door_width / 2 + 0.1, wall_width - door_width / 2 - 0.1)

    # Window dimensions
    window_width = 1.2
    window_height = 1.0
    window_bottom = 1.0

    # Ensure door and window do not overlap
    while True:
        window_position = random.uniform(window_width / 2 + 0.1, wall_width - window_width / 2 - 0.1)
        # Check for overlap with a buffer
        if abs(door_position - window_position) > (door_width / 2 + window_width / 2 + 0.5):
            break

    # Create cutting boxes
    door_cut = trimesh.creation.box(bounds=([door_position - door_width / 2, -wall_thickness, 0],
                                           [door_position + door_width / 2, wall_thickness * 2, door_height]))
    window_cut = trimesh.creation.box(bounds=([window_position - window_width / 2, -wall_thickness, window_bottom],
                                             [window_position + window_width / 2, wall_thickness * 2, window_bottom + window_height]))

    # Subtract door and window from the wall
    wall_with_openings = wall.difference(door_cut)
    wall_with_openings = wall_with_openings.difference(window_cut)

    # Create frames
    door_frame = trimesh.creation.box(bounds=([door_position - door_width / 2 - 0.05, -wall_thickness, 0],
                                              [door_position + door_width / 2 + 0.05, wall_thickness, door_height + 0.05]))
    door_frame = door_frame.difference(door_cut)
    door_frame.visual.face_colors = [139, 69, 19, 255]  # Brown

    window_frame = trimesh.creation.box(bounds=([window_position - window_width / 2 - 0.05, -wall_thickness, window_bottom - 0.05],
                                                 [window_position + window_width / 2 + 0.05, wall_thickness, window_bottom + window_height + 0.05]))
    window_frame = window_frame.difference(window_cut)
    window_frame.visual.face_colors = [139, 69, 19, 255]  # Brown

    return wall_with_openings, door_frame, window_frame, door_position, door_width

def create_room_mesh(room_layout, wall_height=3.0, wall_thickness=0.1):
    """
    Creates a 3D mesh for a single room from its 2D layout.
    """
    x, y, width, height = room_layout
    
    # Create floor
    floor = trimesh.creation.box(bounds=([x, y, 0], [x + width, y + height, wall_thickness]))
    
    # USER ACTION: Download a seamless wood texture and save it as floor.jpg in the project directory
    try:
        floor_texture = Image.open("floor.jpg")
        floor.visual = trimesh.visual.TextureVisuals(image=floor_texture)
    except FileNotFoundError:
        print("Could not find floor.jpg, using a plain color instead.")
        floor.visual.face_colors = [210, 180, 140, 255] # Tan color for the floor

    # Create walls
    wall1 = trimesh.creation.box(bounds=([x, y, 0], [x + width, y + wall_thickness, wall_height]))
    wall2 = trimesh.creation.box(bounds=([x, y + height - wall_thickness, 0], [x + width, y + height, wall_height]))
    wall3 = trimesh.creation.box(bounds=([x, y, 0], [x + wall_thickness, y + height, wall_height]))
    wall4 = trimesh.creation.box(bounds=([x + width - wall_thickness, y, 0], [x + width, y + height, wall_height]))

    # Add door and window to one of the walls
    wall1_with_openings, door_frame, window_frame, door_pos, door_w = create_door_and_window(wall1, width, wall_height, wall_thickness)

    room_mesh = trimesh.util.concatenate([floor, wall1_with_openings, wall2, wall3, wall4, door_frame, window_frame])
    return room_mesh, door_pos, door_w

def generate_and_show_room():
    """
    Generates a new room and displays it in a new window.
    """
    # 1. Generate a single random room layout
    room_width = random.randint(8, 20)
    room_height = random.randint(8, 20)
    room_layout = (0, 0, room_width, room_height)
    print(f"\nGenerated a new room with dimensions: width={room_width}, height={room_height}")

    # 2. Create the 3D mesh for the room
    room_mesh, door_pos, door_w = create_room_mesh(room_layout)
    furniture_meshes = []
    placed_furniture_bounds = []

    # --- Furniture Placement Logic ---
    safe_margin = 0.5 # Margin from the walls
    door_clearance = 1.5 # Margin from the door
    door_box = trimesh.creation.box(extents=[door_w + door_clearance, 1.0, 2.0],
                                         transform=transformations.translation_matrix([door_pos, 0, 1.0]))

    collision_manager = trimesh.collision.CollisionManager()
    collision_manager.add_object("door_clearance", door_box)

    furniture_types = [create_table, create_sofa, create_bookshelf]

    for _ in range(random.randint(2, 5)): # Add 2 to 5 furniture items
        furniture_func = random.choice(furniture_types)
        for _ in range(20): # 20 attempts to place an item
            furniture = furniture_func()
            angle = random.uniform(0, 2 * numpy.pi)
            z_offset = -furniture.bounds[0][2]
            position = [random.uniform(safe_margin + furniture.extents[0]/2, room_width - safe_margin - furniture.extents[0]/2),
                        random.uniform(safe_margin + furniture.extents[1]/2, room_height - safe_margin - furniture.extents[1]/2),
                        z_offset]
            
            transform = transformations.compose_matrix(angles=[0,0,angle], translate=position)
            
            if not collision_manager.in_collision_single(furniture, transform=transform):
                furniture_copy = furniture.copy()
                furniture_copy.apply_transform(transform)
                furniture_meshes.append(furniture_copy)
                collision_manager.add_object(f"furniture_{len(furniture_meshes)}", furniture, transform=transform)

                if furniture_func == create_table:
                    # Add chairs around the table
                    for _ in range(random.randint(1, 4)): # 1 to 4 chairs per table
                        for _ in range(10): # 10 attempts to place a chair
                            chair = create_chair()
                            chair_angle = random.uniform(0, 2 * numpy.pi)
                            chair_offset = 0.7
                            chair_position = [position[0] + numpy.cos(chair_angle) * chair_offset,
                                              position[1] + numpy.sin(chair_angle) * chair_offset,
                                              -chair.bounds[0][2]]
                            
                            chair_transform = transformations.compose_matrix(angles=[0,0,chair_angle], translate=chair_position)

                            if not collision_manager.in_collision_single(chair, transform=chair_transform):
                                chair_copy = chair.copy()
                                chair_copy.apply_transform(chair_transform)
                                furniture_meshes.append(chair_copy)
                                collision_manager.add_object(f"chair_{len(furniture_meshes)}", chair, transform=chair_transform)
                                break
                break

    # 3. Create a scene containing the room and furniture
    scene = trimesh.Scene([room_mesh] + furniture_meshes)

    # Create a directional light
    light = lighting.DirectionalLight(name='sun', color=[255, 255, 255], intensity=10.0)

    # Create a transform to aim the light from an angle
    angle_rad = numpy.radians(60)
    transform = transformations.rotation_matrix(angle_rad, [0, 1, 0])
    transform = numpy.dot(transformations.rotation_matrix(angle_rad, [1, 0, 0]), transform)

    # Add the light to the scene graph
    scene.graph.update(frame_to=light.name, matrix=transform)
    scene.lights = [light]

    # 4. Export to GLB
    try:
        export_path = f'generated_room_{random.randint(1000,9999)}.glb'
        scene.export(export_path)
        print(f"Successfully exported single room to {export_path}")
    except Exception as e:
        print(f"Error exporting to GLB: {e}")

    # 5. Show the scene in a new, non-blocking window
    viewer = SceneViewer(scene, start_loop=False, smooth=True)
    active_viewers.append(viewer)
