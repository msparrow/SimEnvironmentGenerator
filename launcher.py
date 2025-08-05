import subprocess
import os
import glob

if __name__ == '__main__':
    # Run the room generator, but hide the crash output from the user
    process = subprocess.Popen(
        ['python3', 'main.py'],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL # This hides the crash traceback
    )
    try:
        # Print the normal output from the script in real-time
        if process.stdout:
            for line in iter(process.stdout.readline, b''):
                print(line.decode('utf-8'), end='')
        process.wait()
    except KeyboardInterrupt:
        process.terminate()
        process.wait()
    finally:
        print("\nLauncher: Main window closed. Cleaning up generated files...")
        # Use glob to find all generated .glb files
        for f in glob.glob("generated_room_*.glb"):
            try:
                os.remove(f)
                print(f"Launcher: Deleted {f}")
            except OSError as e:
                print(f"Launcher: Error deleting file {f}: {e}")
        print("Launcher: Cleanup complete.")
