from djitellopy import Tello
import time
import cv2

def safe_flight():
    tello = Tello()
    try:
        print("Connecting to Tello...")
        tello.connect()
        battery = tello.get_battery()
        print(f"[✓] Connected. Battery level: {battery}%")
        if battery < 20:
            print("[!] Battery too low for flight.")
            return

        print("[✓] Starting video stream...")
        tello.streamoff()  # Always turn off first to reset state
        tello.streamon()

        print("[✓] Takeoff initiated...")
        tello.takeoff()
        time.sleep(2)

        print("[✓] Moving forward...")
        tello.move_forward(50)
        time.sleep(1)

        print("[✓] Landing...")
        tello.land()

    except Exception as e:
        print(f"[✗] Error occurred: {e}")
        try:
            tello.land()
        except:
            print("[!] Could not land safely, already grounded?")
    finally:
        print("[✓] Disconnecting...")
        tello.end()  # more robust than just disconnect
        print("[✓] Script completed.")


def view_camera():
    tello = Tello()

    try:
        print("Connecting...")
        tello.connect()
        print(f"Battery: {tello.get_battery()}%")

        print("Starting video stream...")
        tello.streamoff()
        tello.streamon()
        frame_read = tello.get_frame_read()

        print("Press 'q' to quit.")
        while True:
            frame = frame_read.frame
            if frame is not None:
                cv2.imshow("Tello Camera", frame)
            else:
                print("[!] No frame received.")
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    except Exception as e:
        print(f"[✗] Error: {e}")
    finally:
        tello.streamoff()
        tello.end()
        cv2.destroyAllWindows()
        print("[✓] Closed cleanly.")



if __name__ == "__main__":
    # safe_flight()
    view_camera()
