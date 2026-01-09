import tkinter as tk
from djitellopy import Tello
import threading

class DroneControlApp:
    def __init__(self, master):
        self.master = master
        master.title("Tello Drone Control")

        self.drone = None
        self.connection_status = tk.StringVar(value="Disconnected")
        self.battery_level = tk.StringVar(value="N/A")

        # Connection Frame
        conn_frame = tk.Frame(master)
        conn_frame.pack()
        tk.Label(conn_frame, text="Drone IP:").pack(side=tk.LEFT)
        self.ip_entry = tk.Entry(conn_frame)
        self.ip_entry.insert(0, "192.168.10.1") # Default Tello IP
        self.ip_entry.pack(side=tk.LEFT)
        self.connect_button = tk.Button(conn_frame, text="Connect", command=self.connect_drone)
        self.connect_button.pack(side=tk.LEFT)
        tk.Label(conn_frame, textvariable=self.connection_status).pack(side=tk.LEFT)
        tk.Label(conn_frame, text="Battery:").pack(side=tk.LEFT)
        tk.Label(conn_frame, textvariable=self.battery_level).pack(side=tk.LEFT)

        # Command Frame
        cmd_frame = tk.Frame(master)
        cmd_frame.pack()
        tk.Button(cmd_frame, text="Takeoff", command=self.takeoff_drone).pack(side=tk.LEFT)
        tk.Button(cmd_frame, text="Land", command=self.land_drone).pack(side=tk.LEFT)
        # ... Add more command buttons ...

    def connect_drone(self):
        ip_address = self.ip_entry.get()
        self.drone = Tello(host=ip_address)
        try:
            self.drone.connect()
            self.connection_status.set("Connected")
            battery = self.drone.get_battery()
            self.battery_level.set(f"{battery}%")
            # Start a thread to continuously get state (optional)
            threading.Thread(target=self.update_state, daemon=True).start()
        except Exception as e:
            self.connection_status.set(f"Error: {e}")
            self.drone = None

    def disconnect_drone(self):
        if self.drone:
            self.drone.disconnect()
            self.connection_status.set("Disconnected")
            self.battery_level.set("N/A")
            self.drone = None

    def takeoff_drone(self):
        if self.drone and self.drone.is_connected:
            self.drone.takeoff()

    def land_drone(self):
        if self.drone and self.drone.is_connected:
            self.drone.land()

    def update_state(self):
        while self.drone and self.drone.is_connected:
            try:
                battery = self.drone.get_battery()
                self.battery_level.set(f"{battery}%")
                # Get other state information as needed
            except Exception as e:
                print(f"Error getting state: {e}")
                break
            import time
            time.sleep(1) # Update every second

root = tk.Tk()
app = DroneControlApp(root)
root.mainloop()