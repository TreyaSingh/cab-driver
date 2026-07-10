import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
import mysql.connector
import random

# Global variables for state management
fare_value = 0.0
drivers_list = []

# ==========================================
# 1. DATABASE CONNECTION SETUP
# ==========================================
try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="manya@2805",  # Leave empty string for XAMPP default, or add 'treya2468' if configured
        database="treyaproj"
    )
    cursor = conn.cursor()
    print("Database connected successfully!")
except mysql.connector.Error as err:
    print(f"Database Connection Warning: {err}")
    conn = None
    cursor = None

# ==========================================
# 2. CORE BACKEND LOGIC FUNCTIONS
# ==========================================

def auto_calculate_fare():
    """Calculates the fare automatically based on dropdown configurations."""
    global fare_value
    pickup = pickup_var.get()
    destination = destination_var.get()
    car_type = car_type_var.get()
    
    # Only calculate when all fields are populated
    if not pickup or not destination or not car_type:
        return

    # Database Query for Distance
    if cursor:
        try:
            query = "SELECT distance_km FROM location_distances WHERE source=%s AND destination=%s"
            cursor.execute(query, (pickup, destination))
            result = cursor.fetchone()
            if result:
                distance = result[0]
            else:
                fare_label.config(text="Route Distance N/A", fg="#c0392b") # Crimson Red Error
                fare_value = 0
                return
        except mysql.connector.Error as err:
            print(f"Error calculating fare: {err}")
            return
    else:
        # Fallback pricing mechanism if local server is down
        distance = random.randint(10, 35)

    # Pricing Structure per Vehicle Class
    fare_rates = {
        "Hatchback": 10,
        "Sedan": 15,
        "SUV": 20
    }
    rate_per_km = fare_rates.get(car_type, 10)
    
    fare_value = distance * rate_per_km
    # Clean UI text refresh with active formatting
    fare_label.config(
        text=f"Fare: ₹{fare_value:.2f} ({distance} km)", 
        fg="#27ae60", 
        font=("Arial", 12, "bold")
    )


def confirm_booking():
    """Handles transitions between the setup screen and active trip confirmation."""
    global drivers_list
    pickup = pickup_var.get()
    destination = destination_var.get()
    car_type = car_type_var.get()
    
    if not (pickup and destination and car_type and fare_value > 0):
        messagebox.showerror("Error", "Please complete your selections and verify that a valid route fare is calculated!")
        return

    # Hide initial setup panel
    booking_frame.pack_forget()
    # Reveal core confirmation summary panel
    confirmation_frame.pack(fill="both", expand=True)
    
    # Visual updates to labels
    confirmation_label.config(text=f"Thank you for booking a {car_type}!", fg="#1b4f72")
    car_details_label.config(text=f"Pickup: {pickup}  |  Destination: {destination}  |  Total Fare: ₹{fare_value:.2f}", fg="#2b2b2b")
    arrival_time_label.config(text="Status: Driver is arriving soon...", fg="#e67e22")
    
    # Query drivers list asynchronously 
    if cursor:
        try:
            cursor.execute("SELECT driver_id, name, phone_no, rating FROM driver_table")
            drivers_list = cursor.fetchall()
        except mysql.connector.Error as err:
            print(f"Error querying active drivers: {err}")
            drivers_list = []
            
    display_available_drivers()


def display_available_drivers():
    """Spawns an auxiliary matching prompt matching available drivers."""
    available_drivers_window = tk.Toplevel(root)
    available_drivers_window.title("Available Drivers")
    available_drivers_window.geometry("400x300")
    
    if not drivers_list:
        tk.Label(available_drivers_window, text="No active drivers found matching criteria.", fg="red").pack(pady=20)
        return

    tk.Label(available_drivers_window, text="Available Drivers Nearby:", font=("Arial", 11, "bold")).pack(pady=10)
    
    for driver in drivers_list:
        driver_details = f"ID: {driver[0]} | Name: {driver[1]} | Phone: {driver[2]} | Rating: ⭐ {driver[3]}"
        tk.Label(available_drivers_window, text=driver_details, font=("Arial", 9)).pack(pady=3)

    def select_driver():
        # Pick a randomized driver profile safely out of the pool
        selected_driver = random.choice(drivers_list)
        d_id, name, phone, rating = selected_driver
        
        selected_driver_details = f"Driver Assigned: {name} | Contact: {phone} | Rating: ⭐ {rating}"
        driver_details_label.config(text=selected_driver_details, fg="#34495e", font=("Arial", 11, "bold"))
        
        available_drivers_window.destroy()

    tk.Button(
        available_drivers_window, 
        text="Allocate Random Driver", 
        bg="#2ecc71", 
        fg="white",
        font=("Arial", 10, "bold"),
        command=select_driver
    ).pack(pady=15)


def end_ride():
    """Closes down active map panel loops and displays the post-trip rating frame."""
    confirmation_frame.pack_forget()
    end_ride_frame.pack(fill="both", expand=True)


def rate_ride():
    """Processes post-trip profile metrics and resets screen variables back to standard state."""
    rating = rating_var.get()
    messagebox.showinfo("Rating Submitted", f"Thank you for rating your experience {rating} stars!")
    
    # Wipe old variables clean
    pickup_var.set('')
    destination_var.set('')
    car_type_var.set('')
    fare_label.config(text="Fare: ₹0.00", fg="black", font=("Arial", 12))
    driver_details_label.config(text="")
    
    # Route view layouts back home
    end_ride_frame.pack_forget()
    profile_frame.pack(side="left", fill="y")
    booking_frame.pack(fill="both", expand=True)

# ==========================================
# 3. AUXILIARY PROFILE INTERFACES (LEFT RAIL)
# ==========================================

def submit_registration(name, email, phone, age):
    registration_window = tk.Toplevel(root)
    registration_window.title("Registration Success")
    tk.Label(registration_window, text=f"Account Created for {name} successfully!", font=("Arial", 11), fg="green").pack(pady=20)

def login():
    selected_name = sign_up_var.get().strip()
    if not selected_name:
        messagebox.showerror("Error", "Please enter a valid user login name profile token.")
        return
    
    reg_window = tk.Toplevel(root)
    reg_window.title("Registration Context Setup")
    reg_window.geometry("300x250")
    
    email_var = tk.StringVar()
    phone_var = tk.StringVar()
    age_var = tk.StringVar()
    
    tk.Label(reg_window, text="Email:").pack(pady=2)
    tk.Entry(reg_window, textvariable=email_var).pack(pady=2)
    tk.Label(reg_window, text="Phone:").pack(pady=2)
    tk.Entry(reg_window, textvariable=phone_var).pack(pady=2)
    tk.Label(reg_window, text="Age:").pack(pady=2)
    tk.Entry(reg_window, textvariable=age_var).pack(pady=2)
    
    tk.Button(
        reg_window, 
        text="Submit Profile",
        command=lambda: [reg_window.destroy(), submit_registration(selected_name, email_var.get(), phone_var.get(), age_var.get())]
    ).pack(pady=15)

def display_wallet():
    wallet_window = tk.Toplevel(root)
    wallet_window.title("Digital Wallet Balance")
    wallet_window.geometry("200x100")
    tk.Label(wallet_window, text="Available Balance:", font=("Arial", 10)).pack(pady=5)
    tk.Label(wallet_window, text="₹ 60,000.00", font=("Arial", 14, "bold"), fg="#27ae60").pack(pady=2)
    root.after(2500, lambda: wallet_window.destroy())

def display_ride_history():
    history_window = tk.Toplevel(root)
    history_window.title("User History Logs")
    history_window.geometry("450x150")
    ride_history = [
        "Ride 1: 12 Jan, 10:00 AM, Source: Home, Destination: Office",
        "Ride 2: 13 Jan, 5:00 PM, Source: Office, Destination: Home"
    ]
    tk.Label(history_window, text="Recent Trips History Logs:", font=("Arial", 11, "bold")).pack(pady=5)
    for r in ride_history:
        tk.Label(history_window, text=r, fg="#555555").pack(pady=2)
    root.after(4000, lambda: history_window.destroy())

def update_username_loop():
    selected_name = sign_up_var.get().strip()
    if selected_name:
        username_label.config(text=f"Username: {selected_name}")
    else:
        username_label.config(text="Username: Guest")
    root.after(500, update_username_loop)

# ==========================================
# 4. PRIMARY MAIN WINDOW GRAPHICS & LAYOUT
# ==========================================
root = tk.Tk()
root.title("Cab Management Dashboard App System")
root.geometry("850x600")

# --- Left Sidebar Frame (Profile Canvas) ---
profile_frame = tk.Frame(root, bg="#2c3e50", width=220)
profile_frame.pack(side="left", fill="y")
profile_frame.pack_propagate(False)

profile_label = tk.Label(profile_frame, text="My Profile Panel", bg="#2c3e50", fg="white", font=("Arial", 14, "bold"))
profile_label.pack(pady=20)

sign_up_var = tk.StringVar()
sign_up_entry = tk.Entry(profile_frame, textvariable=sign_up_var, font=("Arial", 11), width=18)
sign_up_entry.pack(pady=5)

login_button = tk.Button(profile_frame, text="Login / Register", font=("Arial", 10), bg="#34495e", fg="white", width=15, command=login)
login_button.pack(pady=5)

username_label = tk.Label(profile_frame, text="Username: Guest", bg="#2c3e50", fg="white", font=("Arial", 10))
username_label.pack(pady=10)

wallet_button = tk.Button(profile_frame, text="Check Wallet", font=("Arial", 10), bg="#1abc9c", fg="white", width=15, command=display_wallet)
wallet_button.pack(pady=5)

ride_history_button = tk.Button(profile_frame, text="Ride History", font=("Arial", 10), bg="#3498db", fg="white", width=15, command=display_ride_history)
ride_history_button.pack(pady=5)

# --- Right Main Frame Layout (Booking Selection Workspace) ---
booking_frame = tk.Frame(root, bg="#f8f9fa")
booking_frame.pack(side="right", fill="both", expand=True)

welcome_lbl = tk.Label(booking_frame, text="Book Your Route Instantly", font=("Arial", 16, "bold"), bg="#f8f9fa", fg="#2c3e50")
welcome_lbl.pack(pady=15)

location_frame = tk.Frame(booking_frame, bg="#f8f9fa")
location_frame.pack(pady=10)

# Dropdowns Setup
tk.Label(location_frame, text="Pickup Location:", font=("Arial", 11), bg="#f8f9fa").grid(row=0, column=0, padx=10, pady=8, sticky="w")
pickup_var = tk.StringVar()
pickup_dropdown = ttk.Combobox(location_frame, textvariable=pickup_var, width=25, state="readonly",
                               values=["Dwarka", "Rohini", "Karol Bagh", "Hauz Khas", "Noida", "Home", "Office"])
pickup_dropdown.grid(row=0, column=1, padx=10, pady=8)
pickup_dropdown.bind("<<ComboboxSelected>>", lambda e: auto_calculate_fare())

tk.Label(location_frame, text="Destination Point:", font=("Arial", 11), bg="#f8f9fa").grid(row=1, column=0, padx=10, pady=8, sticky="w")
destination_var = tk.StringVar()
destination_dropdown = ttk.Combobox(location_frame, textvariable=destination_var, width=25, state="readonly",
                                    values=["Red Fort", "India Gate", "Qutub Minar", "Connaught Place", "Lotus Temple"])
destination_dropdown.grid(row=1, column=1, padx=10, pady=8)
destination_dropdown.bind("<<ComboboxSelected>>", lambda e: auto_calculate_fare())

car_type_frame = tk.Frame(booking_frame, bg="#f8f9fa")
car_type_frame.pack(pady=10)

tk.Label(car_type_frame, text="Select Vehicle Type:", font=("Arial", 11), bg="#f8f9fa").grid(row=0, column=0, padx=10, pady=8, sticky="w")
car_type_var = tk.StringVar()
car_type_dropdown = ttk.Combobox(car_type_frame, textvariable=car_type_var, width=25, state="readonly",
                                 values=["Hatchback", "Sedan", "SUV"])
car_type_dropdown.grid(row=0, column=1, padx=10, pady=8)
car_type_dropdown.bind("<<ComboboxSelected>>", lambda e: auto_calculate_fare())

# Fare readout
fare_label = tk.Label(booking_frame, text="Fare: ₹0.00", font=("Arial", 12), bg="#f8f9fa")
fare_label.pack(pady=15)

confirm_btn = tk.Button(
    booking_frame, 
    text="Confirm Booking Request", 
    font=("Arial", 12, "bold"), 
    bg="#2980b9", 
    fg="white", 
    padx=20, 
    pady=8, 
    command=confirm_booking
)
confirm_btn.pack(pady=10)

# --- Active Ride Confirmation Panel Framework ---
confirmation_frame = tk.Frame(root, bg="#ffffff")

confirmation_label = tk.Label(confirmation_frame, text="Thank You For Booking With Us!", font=("Arial", 16, "bold"), bg="#ffffff")
confirmation_label.pack(pady=20)

car_details_label = tk.Label(confirmation_frame, text="", font=("Arial", 12), bg="#ffffff")
car_details_label.pack(pady=5)

arrival_time_label = tk.Label(confirmation_frame, text="", font=("Arial", 12, "italic"), bg="#ffffff")
arrival_time_label.pack(pady=5)

emergency_label = tk.Label(confirmation_frame, text="🚨 Emergency Security Support Hotline: 901234678", font=("Arial", 11, "bold"), fg="#c0392b", bg="#ffffff")
emergency_label.pack(pady=15)

driver_header_lbl = tk.Label(confirmation_frame, text="--- Allocated Driver Details ---", font=("Arial", 12, "underline"), fg="#2c3e50", bg="#ffffff")
driver_header_lbl.pack(pady=(10, 5))

driver_details_label = tk.Label(confirmation_frame, text="Locating nearby drivers...", font=("Arial", 11), fg="#7f8c8d", bg="#ffffff")
driver_details_label.pack(pady=5)

# End Ride button positioned right beneath details panel elements
end_ride_btn = tk.Button(
    confirmation_frame, 
    text="End Active Ride", 
    font=("Arial", 12, "bold"), 
    bg="#c0392b", 
    fg="white", 
    padx=30, 
    pady=8, 
    command=end_ride
)
end_ride_btn.pack(pady=25)

# --- Post-Trip Experience Feedback Panel Framework ---
end_ride_frame = tk.Frame(root, bg="#f8f9fa")

rate_lbl = tk.Label(end_ride_frame, text="Rate Your Experience", font=("Arial", 16, "bold"), bg="#f8f9fa", fg="#2c3e50")
rate_lbl.pack(pady=20)

rating_var = tk.IntVar(value=5)
for index in range(1, 6):
    tk.Radiobutton(
        end_ride_frame, 
        text=f"{index} Stars Rating", 
        variable=rating_var, 
        value=index, 
        font=("Arial", 11), 
        bg="#f8f9fa"
    ).pack(pady=4)

submit_rating_btn = tk.Button(
    end_ride_frame, 
    text="Submit Rating Info", 
    font=("Arial", 11, "bold"), 
    bg="#f39c12", 
    fg="white", 
    padx=15, 
    pady=6, 
    command=rate_ride
)
submit_rating_btn.pack(pady=20)

complaint_label = tk.Label(end_ride_frame, text="Report a System Problem / File Complaint", font=("Arial", 11, "underline"), fg="#2980b9", bg="#f8f9fa", cursor="hand2")
complaint_label.pack(pady=10)
complaint_label.bind("<Button-1>", lambda e: messagebox.showinfo("Customer Care Support", "Please describe your support ticket issues to care@cabmanagement.com."))

# Window clean close handles
def on_closing():
    if cursor:
        cursor.close()
    if conn:
        conn.close()
    root.destroy()

root.protocol("WM_DELETE_WINDOW", on_closing)

# Fire up live loop threads
update_username_loop()
root.mainloop()