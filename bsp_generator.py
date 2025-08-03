
import random

class BSPNode:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.left_child = None
        self.right_child = None
        self.room = None

def bsp_tree(node, min_size=5):
    """
    Recursively partitions a node using Binary Space Partitioning.
    """
    if node.left_child or node.right_child:
        # Node is already split
        return

    # Determine possible split directions
    can_split_horizontally = node.height >= min_size * 2
    can_split_vertically = node.width >= min_size * 2

    # If no split is possible, stop
    if not can_split_horizontally and not can_split_vertically:
        return

    # Decide which way to split
    split_horizontally = False
    if can_split_horizontally and not can_split_vertically:
        split_horizontally = True
    elif can_split_vertically and not can_split_horizontally:
        split_horizontally = False
    elif can_split_horizontally and can_split_vertically:
        # If both are possible, use aspect ratio or random choice
        if node.width > node.height and node.width / node.height >= 1.25:
            split_horizontally = False
        elif node.height > node.width and node.height / node.width >= 1.25:
            split_horizontally = True
        else:
            split_horizontally = random.choice([True, False])

    if split_horizontally:
        # Horizontal split
        # Ensure split_y is within a valid range to prevent partitions from being too small
        split_y = random.randint(min_size, node.height - min_size)
        node.left_child = BSPNode(node.x, node.y, node.width, split_y)
        node.right_child = BSPNode(node.x, node.y + split_y, node.width, node.height - split_y)
    else: # This implies can_split_vertically is True
        # Vertical split
        # Ensure split_x is within a valid range
        split_x = random.randint(min_size, node.width - min_size)
        node.left_child = BSPNode(node.x, node.y, split_x, node.height)
        node.right_child = BSPNode(node.x + split_x, node.y, node.width - split_x, node.height)

    bsp_tree(node.left_child, min_size)
    bsp_tree(node.right_child, min_size)

def get_rooms(node):
    """
    Traverses the BSP tree and returns a list of all rooms.
    """
    if not node:
        return []
    if node.room:
        return [node.room]
    
    rooms = []
    if node.left_child:
        rooms.extend(get_rooms(node.left_child))
    if node.right_child:
        rooms.extend(get_rooms(node.right_child))
    return rooms

def generate_rooms(root_node, min_padding=1):
    """
    Generates rooms within the leaf nodes of the BSP tree.
    """
    if not root_node.left_child and not root_node.right_child:
        # This is a leaf node, create a room
        room_width = random.randint(3, root_node.width - min_padding)
        room_height = random.randint(3, root_node.height - min_padding)
        room_x = root_node.x + random.randint(min_padding, root_node.width - room_width)
        room_y = root_node.y + random.randint(min_padding, root_node.height - room_height)
        root_node.room = (room_x, room_y, room_width, room_height)
        return

    if root_node.left_child:
        generate_rooms(root_node.left_child, min_padding)
    if root_node.right_child:
        generate_rooms(root_node.right_child, min_padding)

if __name__ == '__main__':
    # Example usage
    main_area = BSPNode(0, 0, 50, 50)
    bsp_tree(main_area, min_size=10)
    generate_rooms(main_area)
    rooms = get_rooms(main_area)
    print(f"Generated {len(rooms)} rooms:")
    for r in rooms:
        print(f"  - Room at ({r[0]}, {r[1]}) with size ({r[2]}, {r[3]})")
