import json
import tkinter as tk
from tkinter import messagebox
from tkinter.filedialog import askopenfilename
import os
import cv2
from signature import match
from tkinter import PhotoImage
from PIL import Image, ImageTk  # Import PIL for non-PNG image formats


# Match Threshold
THRESHOLD = 90

# Login window
class LoginWindow:
    def __init__(self, master):  # Corrected method name with double underscores
        self.master = master
        self.master.title("Login")
        self.master.state("zoomed")  # Make the window full screen
        
        # Load and display the background image
        self.canvas = tk.Canvas(master, width=master.winfo_screenwidth(), height=master.winfo_screenheight())
        self.canvas.pack(fill="both", expand=True)

        # Use PhotoImage for PNG or ImageTk.PhotoImage for other formats
        bg_image = Image.open("circuit1.png")  # Replace with your image file
        bg_image = bg_image.resize((master.winfo_screenwidth(), master.winfo_screenheight()), Image.Resampling.LANCZOS)
        self.bg_photo = ImageTk.PhotoImage(bg_image)
        self.canvas.create_image(0, 0, anchor="nw", image=self.bg_photo)

        # Container for the login form, ensure it is on top of the background
        container = tk.Frame(master, bg="white", bd=10)
        container.place(relx=0.5, rely=0.5, anchor="center", width=400, height=350)

        # Username and password labels and entry fields inside the container
        self.label1 = tk.Label(container, text="Username:", font=("Arial", 14), bg="white")
        self.label1.pack(pady=10)
        self.username_entry = tk.Entry(container, font=("Arial", 14))
        self.username_entry.pack(pady=5)

        self.label2 = tk.Label(container, text="Password:", font=("Arial", 14), bg="white")
        self.label2.pack(pady=10)
        self.password_entry = tk.Entry(container, show="*", font=("Arial", 14))
        self.password_entry.pack(pady=5)

        # Login button inside the container
        self.login_button = tk.Button(container, text="Login", font=("Arial", 14), command=self.check_login)
        self.login_button.pack(pady=10)

    def check_login(self):
        # Add your login validation logic here
        username = self.username_entry.get()
        password = self.password_entry.get()

        if username == "admin" and password == "password123":  # Example credentials
            messagebox.showinfo("Login Successful", "Welcome!")
            self.master.destroy()  # Close the login window
            open_main_window()  # Open the main application
        else:
            messagebox.showerror("Login Failed", "Invalid username or password!")


# Functions for the main window
def browsefunc(ent):
    filename = askopenfilename(filetypes=([
        ("image", ".jpeg"),
        ("image", ".png"),
        ("image", ".jpg"),
    ]))
    ent.delete(0, tk.END)
    ent.insert(tk.END, filename)


def capture_image_from_cam_into_temp(sign=1):
    cam = cv2.VideoCapture(0)
    if not cam.isOpened():
        messagebox.showerror("Camera Error", "Unable to access the camera.")
        return False

    cv2.namedWindow("Capture Signature")
    while True:
        ret, frame = cam.read()
        if not ret:
            print("Failed to grab frame")
            break

        cv2.imshow("Capture Signature", frame)

        k = cv2.waitKey(30)  # Wait 30ms between frames
        if k == 27:  # ESC key
            print("Escape hit, closing...")
            break
        elif k == 32:  # SPACE key
            if not os.path.exists('temp'):
                os.makedirs('temp', mode=0o777)  # Safely create 'temp' directory
            img_name = f"./temp/test_img{sign}.png"
            cv2.imwrite(img_name, frame)
            print(f"{img_name} written!")
            break

    cam.release()
    cv2.destroyAllWindows()
    return True


def captureImage(ent, sign=1):
    """Capture the image via webcam and update the entry widget with the file path."""
    messagebox.showinfo(
        "Capture Image",
        "Press SPACE to capture the image or ESC to exit."
    )
    success = capture_image_from_cam_into_temp(sign)
    if success:
        filename = os.path.abspath(f"./temp/test_img{sign}.png")
        ent.delete(0, tk.END)
        ent.insert(tk.END, filename)
    else:
        messagebox.showerror("Error", "Failed to capture image.")


def checkSimilarity(window, path1, path2):
    ssim_value, contour_diff, contour_match_score = match(path1=path1, path2=path2)

    if ssim_value <= THRESHOLD:
        messagebox.showerror(
            "Failure: Signatures Do Not Match",
            f"Signatures are {ssim_value:.2f}% similar!!\n"
            f"Difference in number of contours: {contour_diff}\n"
            f"Contour Match Score: {contour_match_score:.2f}%"
        )
    else:
        messagebox.showinfo(
            "Success: Signatures Match",
            f"Signatures are {ssim_value:.2f}% similar!!\n"
            f"Difference in number of contours: {contour_diff}\n"
            f"Contour Match Score: {contour_match_score:.2f}%"
        )

    return True

def show_help():
    """Display a help message with instructions on how to use the system."""
    help_text = (
        "How to Use the Signature Matching System:\n\n"
        "1. Click 'Capture' to take a picture of the signature using your camera.\n"
        "2. Alternatively, click 'Browse' to select an image from your files.\n"
        "3. Make sure to input two images for comparison.\n"
        "4. Click 'Compare' to check if the signatures match.\n"
        "5. If signatures are similar above the threshold, a success message will appear.\n"
        "6. Otherwise, it will notify you of the difference.\n\n"
        "Press OK to return."
    )
    messagebox.showinfo("Help - How to Use the System", help_text)

# Main application window
def open_main_window():
    root = tk.Tk()
    root.title("Signature Verification System")

    # Maximize the window without covering the taskbar
    root.state('zoomed')

    # Load background image
    bg_image = PhotoImage(file="circuit.png")  # Replace with your image path
    bg_label = tk.Label(root, image=bg_image)
    bg_label.place(relwidth=1, relheight=1)

    # Create a container (Frame) to hold all the widgets
    container = tk.Frame(root, bg="white", bd=10)
    container.place(relx=0.5, rely=0.5, anchor="center", width=600, height=500)

    # Center the columns for better alignment inside the container
    container.columnconfigure(0, weight=1)
    container.columnconfigure(1, weight=1)
    container.columnconfigure(2, weight=1)
    container.columnconfigure(3, weight=1)

    uname_label = tk.Label(container, text="Compare Two Signatures:", font=10, bg="white")
    uname_label.grid(row=0, column=0, columnspan=4, pady=20)

    img1_message = tk.Label(container, text="Signature 1", font=10, bg="white")
    img1_message.grid(row=1, column=0, padx=10, pady=10)

    image1_path_entry = tk.Entry(container, font=10, width=30)
    image1_path_entry.grid(row=1, column=1, columnspan=2, padx=10)

    img1_capture_button = tk.Button(
        container, text="Capture", font=10, command=lambda: captureImage(ent=image1_path_entry, sign=1))
    img1_capture_button.grid(row=1, column=3, padx=10)

    img1_browse_button = tk.Button(
        container, text="Browse", font=10, command=lambda: browsefunc(ent=image1_path_entry))
    img1_browse_button.grid(row=2, column=3, padx=10)

    img2_message = tk.Label(container, text="Signature 2", font=10, bg="white")
    img2_message.grid(row=3, column=0, padx=10, pady=10)

    image2_path_entry = tk.Entry(container, font=10, width=30)
    image2_path_entry.grid(row=3, column=1, columnspan=2, padx=10)

    img2_capture_button = tk.Button(
        container, text="Capture", font=10, command=lambda: captureImage(ent=image2_path_entry, sign=2))
    img2_capture_button.grid(row=3, column=3, padx=10)

    img2_browse_button = tk.Button(
        container, text="Browse", font=10, command=lambda: browsefunc(ent=image2_path_entry))
    img2_browse_button.grid(row=4, column=3, padx=10)

    compare_button = tk.Button(
        container, text="Compare", font=10, command=lambda: checkSimilarity(window=root,
                                                                           path1=image1_path_entry.get(),
                                                                           path2=image2_path_entry.get(),))
    compare_button.grid(row=5, column=1, columnspan=2, pady=20)

    # Add the Help button
    help_button = tk.Button(container, text="Help", font=10, command=show_help)
    help_button.grid(row=6, column=1, columnspan=2, pady=20)

    root.mainloop()

# Start with the login window
if __name__ == "__main__":  # Corrected the block name
    login_root = tk.Tk()
    app = LoginWindow(master=login_root)
    login_root.mainloop()
