from tkinter import *
from tkinter import messagebox, ttk
import pymysql
import qrcode

import pandas as pd
from PIL import Image, ImageTk
from datetime import datetime
# ---------------- DATABASE CONNECTION ----------------


db = pymysql.connect(
    host="kamal",
    user="root",
    password="Kamal@2007",
    database="hotel_aroma"
)
# except:
#     db = pymysql.connect(
#         host="localhost",
#         user="root",
#         password="Kamal@2007",
#         database="hotel_aroma"
#     )
cursor = db.cursor()

# ---------------- CUSTOMER CLASS (UNCHANGED LOGIC) ----------------

class Customer:

    booked_tables = []
    booked_lounge = []
    booked_rooms = []

    complaints = []
    reviews = []

    prices = {

        "dinein": {
            1: 500,
            2: 300,
            3: 350,
            4: 600,
            5: 800
        },

        "lounge": {
            1: 1000,
            2: 600,
            3: 500,
            4: 1200,
            5: 1500
        },

        "room": {
            **{i: 2000 for i in range(101, 111)},
            **{i: 3000 for i in range(111, 121)},
            **{i: 4000 for i in range(121, 131)},
            **{i: 5000 for i in range(131, 141)},
            **{i: 7000 for i in range(141, 151)}
        }
    }

    def __init__(self, name, phone, city):
        self.name = name
        self.phone = phone
        self.city = city

    def save_customer(self, booking_type, booking_number, amount):
        now = datetime.now()

        booking_date = now.date()
        booking_time = now.time()

        query = """
        INSERT INTO bookings
        (name, phone, city, booking_type,
         booking_number, amount,
         booking_date, booking_time)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
        """

        values = (
            self.name,
            self.phone,
            self.city,
            booking_type,
            booking_number,
            amount,
            booking_date,
            booking_time
        )

        cursor.execute(query, values)

        db.commit()

        # print("Booking confirmed with date & time!")

    def show_price(self, booking_type, number):

        return Customer.prices[booking_type].get(number)

    def generate_payment_qr(self, amount):

        upi_link = f"upi://pay?pa=hotelaroma@upi&pn=Hotel+Aroma&am={amount}&cu=INR"

        qr = qrcode.make(upi_link)

        filename = f"{self.name}_payment.png"

        qr.save(filename)

        return filename

    # GUI VERSION OF PAYMENT PROCESS (same logic as your console version)

    def payment_process(self, booking_type, number):

        amount = self.show_price(booking_type, number)

        file = self.generate_payment_qr(amount)

        return amount, file

# ---------------- OWNER CLASS ----------------

class Owner:

    password = "1234"

    @staticmethod
    def login(pwd):
        return pwd == Owner.password

# ---------------- GUI START ----------------

root = Tk()
root.title("HOTEL AROMA PREMIUM BOOKING SYSTEM")
root.geometry("900x600")
root.configure(bg="#E8F6F3")

customer_obj = None

# ---------------- CUSTOMER LOGIN ----------------

login_frame = Frame(root, bg="#E8F6F3")
login_frame.pack(pady=40)

Label(login_frame,
      text="HOTEL AROMA",
      font=("Helvetica", 32, "bold"),
      bg="#E8F6F3",
      fg="#1A5276").grid(row=0, columnspan=2, pady=20)

Label(login_frame, text="Name", font=("Arial", 14), bg="#E8F6F3").grid(row=1, column=0)
name_entry = Entry(login_frame, font=("Arial", 14))
name_entry.grid(row=1, column=1)

Label(login_frame, text="Phone", font=("Arial", 14), bg="#E8F6F3").grid(row=2, column=0)
phone_entry = Entry(login_frame, font=("Arial", 14))
phone_entry.grid(row=2, column=1)

Label(login_frame, text="City", font=("Arial", 14), bg="#E8F6F3").grid(row=3, column=0)
city_entry = Entry(login_frame, font=("Arial", 14))
city_entry.grid(row=3, column=1)

# ---------------- DASHBOARD ----------------

def open_dashboard():

    global customer_obj

    name = name_entry.get()
    phone = phone_entry.get()
    city = city_entry.get()

    if not name or not phone:
        messagebox.showerror("Error", "Please enter required details")
        return

    customer_obj = Customer(name, phone, city)

    dashboard = Toplevel(root)
    dashboard.title("Customer Dashboard")
    dashboard.geometry("600x500")
    dashboard.configure(bg="#FDFEFE")
    Label(
        dashboard,
        text=f"Tables Available: {5 - len(Customer.booked_tables)} / 5",
        font=("Arial", 12, "bold"),
        bg="#FDFEFE",
        fg="#1A5276"
    ).pack()

    Label(
        dashboard,
        text=f"Lounges Available: {5 - len(Customer.booked_lounge)} / 5",
        font=("Arial", 12, "bold"),
        bg="#FDFEFE",
        fg="#117864"
    ).pack()

    Label(
        dashboard,
        text=f"Rooms Available: {50 - len(Customer.booked_rooms)} / 50",
        font=("Arial", 12, "bold"),
        bg="#FDFEFE",
        fg="#B7950B"
    ).pack()
    Label(dashboard,
          text="Customer Dashboard",
          font=("Helvetica", 22, "bold"),
          bg="#FDFEFE",
          fg="#117864").pack(pady=20)

    Button(dashboard,
           text="Dine‑In Booking",
           font=("Arial", 14),
           width=20,
           bg="#AED6F1",
           command=lambda: booking_window("dinein")).pack(pady=8)

    Button(dashboard,
           text="Lounge Booking",
           font=("Arial", 14),
           width=20,
           bg="#A9DFBF",
           command=lambda: booking_window("lounge")).pack(pady=8)

    Button(dashboard,
           text="Room Booking",
           font=("Arial", 14),
           width=20,
           bg="#F9E79F",
           command=lambda: booking_window("room")).pack(pady=8)

    Button(dashboard,
           text="Help",
           font=("Arial", 14),
           width=20,
           bg="#D7BDE2",
           command=help_section).pack(pady=8)

    Button(dashboard,
           text="Review",
           font=("Arial", 14),
           width=20,
           bg="#F5B7B1",
           command=review_section).pack(pady=8)

# ---------------- BOOKING WINDOW ----------------

def booking_window(booking_type):

    win = Toplevel(root)
    win.title("Booking Options")
    win.geometry("600x500")
    win.configure(bg="#F8F9F9")

    Label(win,
          text=f"Select {booking_type.upper()} Option",
          font=("Arial", 18, "bold"),
          bg="#F8F9F9").pack(pady=15)

    option_frame = Frame(win, bg="#F8F9F9")
    option_frame.pack()

        # ---------- COUNTER PAYMENT NOTICE FRAME ----------

    notice_frame = Frame(win, bg="#FEF9E7", bd=2, relief=RIDGE)
    notice_frame.pack(pady=10, padx=20, fill=X)

    Label(
        notice_frame,
        text="NOTE: Payment is to be completed at the hotel counter during arrival.",
        font=("Arial", 11, "bold"),
        fg="#AF601A",
        bg="#FEF9E7"
    ).pack(pady=5)

    # ---------- CREATE OPTION BUTTON ----------

    def create_option(number, label_text):

        price = customer_obj.show_price(booking_type, number)

        if booking_type == "dinein":
            available = number not in Customer.booked_tables

        elif booking_type == "lounge":
            available = number not in Customer.booked_lounge

        else:
            available = number not in Customer.booked_rooms

        status = "Available" if available else "Booked"

        def handle_click():

            if not available:
                messagebox.showerror("Unavailable", "Already booked")
                return

            confirm_booking = messagebox.askyesno(
                "Confirm Booking",
                f"Selected: {label_text}\nPrice: ₹{price}\n\nProceed with booking?\n(Payment will be collected at counter.)"
            )

            if confirm_booking:

                customer_obj.save_customer(
                    booking_type,
                    number,
                    price
                )

                if booking_type == "dinein":
                    Customer.booked_tables.append(number)

                elif booking_type == "lounge":
                    Customer.booked_lounge.append(number)

                else:
                    Customer.booked_rooms.append(number)

                messagebox.showinfo(
                    "Success",
                    "Booking Confirmed!\nPlease pay at hotel counter during arrival."
                )

                win.destroy()

        Button(option_frame,
               text=f"{label_text}  |  ₹{price}  |  {status}",
               width=50,
               command=handle_click,
               bg="#D4EFDF" if available else "#F5B7B1",
               font=("Arial", 11)).pack(pady=4)

    # ---------- DINEIN OPTIONS ----------

    if booking_type == "dinein":

        table_types = {
            1: "Family Table",
            2: "Couple Table",
            3: "Window Table",
            4: "AC Premium Table",
            5: "Party Table"
        }

        for num, name in table_types.items():
            create_option(num, name)

    # ---------- LOUNGE OPTIONS ----------

    elif booking_type == "lounge":

        lounge_types = {
            1: "VIP Sofa",
            2: "Couple Sofa",
            3: "Window Seat",
            4: "Premium Recliner",
            5: "Group Lounge"
        }

        for num, name in lounge_types.items():
            create_option(num, name)

    # ---------- ROOM OPTIONS ----------

    elif booking_type == "room":

        for room_no in range(101, 151):
            create_option(room_no, f"Room {room_no}")

# ---------------- HELP SECTION ----------------

def help_section():

    messagebox.showinfo(
        "Help Section",
        """Owner Name : Kamaljeet Kaur
Hotel Name : Hotel Aroma
Contact : 9876543210
Email : hotelaroma@gmail.com"""
    )

# ---------------- REVIEW SECTION ----------------

def review_section():

    rev = Toplevel(root)

    Label(rev, text="Rating (1‑5)").pack()

    rating = Entry(rev)
    rating.pack()

    Label(rev, text="Review Message").pack()

    msg = Entry(rev)
    msg.pack()

    def submit():

        Customer.reviews.append(
            (customer_obj.name,
             rating.get(),
             msg.get())
        )

        messagebox.showinfo(
            "Success",
            "Review Submitted"
        )

    Button(rev,
           text="Submit",
           command=submit).pack()

# ---------------- OWNER LOGIN ----------------

Label(root,
      text="Owner Password",
      font=("Arial", 14),
      bg="#E8F6F3").pack()

owner_entry = Entry(root)
owner_entry.pack()

def export_csv(df):

    df.to_csv("hotel_bookings.csv", index=False)

    messagebox.showinfo(
        "Success",
        "Bookings exported successfully as hotel_bookings.csv"
    )

def owner_login():

    pwd = owner_entry.get()

    if Owner.login(pwd):

        # FETCH DATA FROM DATABASE
        query = """
        SELECT name, phone, city,
               booking_type,
               booking_number,
               amount,
               booking_date,
               booking_time
        FROM bookings
        """

        cursor.execute(query)

        data = cursor.fetchall()

        # CREATE OWNER DASHBOARD WINDOW
        show = Toplevel(root)

        show.title("Owner Dashboard")

        # FIX WINDOW SIZE
        show.geometry("900x500")

        # MAKE WINDOW NON-RESIZABLE
        show.resizable(False, False)

        Label(
            show,
            text="Hotel Aroma Booking Records",
            font=("Helvetica", 18, "bold")
        ).pack(pady=10)

        if not data:

            Label(
                show,
                text="No bookings available",
                font=("Arial", 14)
            ).pack()

            return

        # CREATE PANDAS DATAFRAME
        df = pd.DataFrame(data, columns=[
            "Name",
            "Phone",
            "City",
            "Type",
            "Number",
            "Amount",
            "Date",
            "Time"
        ])
        Button(
            show,
            text="Export Bookings to CSV",
            font=("Arial", 12),
            bg="#AED6F1",
            command=lambda: export_csv(df)
        ).pack(pady=10)
        # FRAME FOR TABLE DISPLAY
        table_frame = Frame(show)

        table_frame.pack(fill=BOTH, expand=True)

        # ADD SCROLLBAR
        scrollbar = Scrollbar(table_frame)

        scrollbar.pack(side=RIGHT, fill=Y)

        # TEXT BOX TO DISPLAY DATAFRAME
        text_box = Text(
            table_frame,
            font=("Consolas", 11),
            yscrollcommand=scrollbar.set
        )

        text_box.pack(fill=BOTH, expand=True)

        scrollbar.config(command=text_box.yview)

        # INSERT DATAFRAME INTO TEXTBOX
        text_box.insert(END, df.to_string(index=False))

    else:

        messagebox.showerror("Error", "Wrong Password")

Button(root,
       text="Customer Login",
       font=("Arial", 14),
       command=open_dashboard).pack(pady=10)

Button(root,
       text="Owner Login",
       font=("Arial", 14),
       command=owner_login).pack()

root.mainloop()
