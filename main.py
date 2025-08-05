import pyglet
from core_logic import generate_and_show_room

def main():
    """
    Main function to create a controller window and handle key presses.
    """
    # Create the main controller window
    controller_window = pyglet.window.Window(width=400, height=100, caption="Room Generator Control")
    
    label = pyglet.text.Label('Press N to generate a new room in a new window.',
                              font_name='Arial',
                              font_size=12,
                              x=controller_window.width // 2,
                              y=controller_window.height // 2,
                              anchor_x='center', anchor_y='center')

    @controller_window.event
    def on_draw():
        controller_window.clear()
        label.draw()

    @controller_window.event
    def on_key_press(symbol, modifiers):
        if symbol == pyglet.window.key.N:
            generate_and_show_room()

    print("Starting controller window. Press 'N' to create a new room window.")
    print("Close the controller window to exit the program.")
    pyglet.app.run()
    print("\nProgram exited.")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\nProgram exited forcefully.")