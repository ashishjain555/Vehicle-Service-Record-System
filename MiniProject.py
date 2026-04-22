import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3, time

# ================= DATABASE =================
conn = sqlite3.connect("vehicle_service.db")
cur = conn.cursor()

cur.execute("""CREATE TABLE IF NOT EXISTS users(
id INTEGER PRIMARY KEY,
username TEXT UNIQUE,
password TEXT)""")

cur.execute("""CREATE TABLE IF NOT EXISTS vehicles(
id INTEGER PRIMARY KEY,
owner TEXT,
vehicle_no TEXT UNIQUE,
model TEXT)""")
cur.execute("""CREATE TABLE IF NOT EXISTS services(
id INTEGER PRIMARY KEY,
vehicle_no TEXT,
date TEXT,
km INTEGER,
cost REAL,
type TEXT)""")

conn.commit()
try:
    cur.execute("INSERT INTO users VALUES(NULL,'Admin','Admin')")
    conn.commit()
except:
    pass

# ================= COLOR SYSTEM =================
DARK = "#0f172a"
SIDEBAR = "#020617"
BG = "#f8fafc"
CARD = "#ffffff"
BORDER = "#e5e7eb"
BLUE = "#2563eb"
BLUE_H = "#1d4ed8"
GREEN = "#16a34a"
GREEN_H = "#15803d"
PURPLE = "#7c3aed"
TEXT = "#020617"

# ================= APP =================
root = tk.Tk()
root.title("Vehicle Service Management System")
root.geometry("1400x780")
root.configure(bg=SIDEBAR)
status = tk.StringVar(value="Ready")

# ================= UTILS =================
def clear_main():
    for w in main.winfo_children():
        w.destroy()

def shadow_card(parent):
    shadow = tk.Frame(parent, bg="#cbd5e1")
    shadow.pack(pady=18)
    card = tk.Frame(shadow, bg=CARD, padx=30, pady=30, highlightbackground=BORDER, highlightthickness=1)
    card.pack(padx=4, pady=4)
    return card

def hover(btn, normal, hover):
    btn.bind("<Enter>", lambda e: btn.config(bg=hover))
    btn.bind("<Leave>", lambda e: btn.config(bg=normal))

# ================= SPLASH =================
def splash():
    s = tk.Toplevel()
    s.overrideredirect(True)
    s.geometry("460x280+500+250")
    s.configure(bg=DARK)

    tk.Label(s,text="Vehicle Service System",
             fg="white",bg=DARK,
             font=("Segoe UI",22,"bold")).pack(pady=80)
    tk.Label(s,text="Loading modules...",
             fg="#94a3b8",bg=DARK).pack()

    s.update()
    time.sleep(2)
    s.destroy()

# ================= LOGIN =================
def login_screen():
    login = tk.Frame(root,bg=SIDEBAR)
    login.place(relwidth=1,relheight=1)

    tk.Label(login,text="Sign in to your account",
             fg="white",bg=SIDEBAR,
             font=("Segoe UI",26,"bold")).pack(pady=60)

    card = shadow_card(login)

    tk.Label(card,text="Username",bg=CARD,fg=TEXT).pack(anchor="w")
    u = tk.Entry(card,width=40)
    u.pack(pady=8)

    tk.Label(card,text="Password",bg=CARD,fg=TEXT).pack(anchor="w")
    p = tk.Entry(card,width=40,show="*")
    p.pack(pady=8)

    def do_login():
        cur.execute("SELECT * FROM users WHERE username=? AND password=?", (u.get(),p.get()))
        if cur.fetchone():
            login.destroy()
            build_app()
        else:
            messagebox.showerror("Error","Invalid credentials")

    btn = tk.Button(card,text="Sign In",
                    bg=BLUE,fg="white",
                    relief="flat",
                    font=("Segoe UI",11),
                    width=35,command=do_login)
    btn.pack(pady=25)
    hover(btn, BLUE, BLUE_H)

# ================= MAIN APP =================
def build_app():
    global main

    sidebar = tk.Frame(root,bg=SIDEBAR,width=260)
    sidebar.pack(side="left",fill="y")

    tk.Label(sidebar,text="🚗 VSMS",
             fg="white",bg=SIDEBAR,
             font=("Segoe UI",22,"bold")).pack(pady=35)

    def nav(txt,cmd):
        b = tk.Button(sidebar,text=txt,
                      fg="white",bg=SIDEBAR,
                      font=("Segoe UI",11),
                      anchor="w",padx=35,
                      relief="flat",
                      activebackground=DARK,
                      command=cmd)
        b.pack(fill="x",pady=4)
        hover(b, SIDEBAR, DARK)

    nav("🏠  Dashboard",dashboard)
    nav("🚘  Vehicles",vehicle_page)
    nav("🔧  Services",service_page)
    nav("📋  Records",records_page)
    nav("🚪  Logout",root.destroy)

    main = tk.Frame(root,bg=BG)
    main.pack(side="right",fill="both",expand=True)

    tk.Label(root,textvariable=status,
             bg=SIDEBAR,fg="white",
             anchor="w").pack(side="bottom",fill="x")

    dashboard()

# ================= PAGES =================
def dashboard():
    clear_main()
    tk.Label(main,text="Dashboard",
             bg=BG,
             font=("Segoe UI",28,"bold")).pack(pady=35)

    row = tk.Frame(main,bg=BG)
    row.pack()

    def stat(title,query):
        c = shadow_card(row)
        cur.execute(query)
        val = cur.fetchone()[0]
        tk.Label(c,text=title,bg=CARD,
                 fg="#475569",
                 font=("Segoe UI",11)).pack(pady=10)
        tk.Label(c,text=val,bg=CARD,
                 fg=TEXT,
                 font=("Segoe UI",28,"bold")).pack()

    stat("Total Vehicles","SELECT COUNT(*) FROM vehicles")
    stat("Total Services","SELECT COUNT(*) FROM services")
    stat("System Status","SELECT 1")

def vehicle_page():
    clear_main()
    tk.Label(main,text="Add Vehicle",
             bg=BG,
             font=("Segoe UI",26,"bold")).pack(pady=30)

    c = shadow_card(main)
    fields={}
    for lbl in ["Owner Name","Vehicle Number","Model"]:
        tk.Label(c,text=lbl,bg=CARD).pack(anchor="w")
        e=tk.Entry(c,width=45)
        e.pack(pady=10)
        fields[lbl]=e

    def save():
        if "" in [v.get() for v in fields.values()]:
            messagebox.showerror("Error","All fields required")
            return
        cur.execute("INSERT INTO vehicles VALUES(NULL,?,?,?)",
                    (fields["Owner Name"].get(),
                     fields["Vehicle Number"].get(),
                     fields["Model"].get()))
        conn.commit()
        status.set("Vehicle added successfully")

    btn = tk.Button(c,text="Save Vehicle",
                    bg=BLUE,fg="white",
                    relief="flat",
                    font=("Segoe UI",11),
                    width=35,command=save)
    btn.pack(pady=25)
    hover(btn, BLUE, BLUE_H)

def service_page():
    clear_main()
    tk.Label(main,text="Add Service",
             bg=BG,
             font=("Segoe UI",26,"bold")).pack(pady=30)

    c = shadow_card(main)
    fields={}
    for lbl in ["Vehicle Number","Date","KM","Cost","Service Type"]:
        tk.Label(c,text=lbl,bg=CARD).pack(anchor="w")
        e=tk.Entry(c,width=45)
        e.pack(pady=10)
        fields[lbl]=e

    def save():
        cur.execute("INSERT INTO services VALUES(NULL,?,?,?,?,?)",
                    (fields["Vehicle Number"].get(),
                     fields["Date"].get(),
                     fields["KM"].get(),
                     fields["Cost"].get(),
                     fields["Service Type"].get()))
        conn.commit()
        status.set("Service record added")

    btn = tk.Button(c,text="Save Service",
                    bg=GREEN,fg="white",
                    relief="flat",
                    font=("Segoe UI",11),
                    width=35,command=save)
    btn.pack(pady=25)
    hover(btn, GREEN, GREEN_H)

def records_page():
    clear_main()
    tk.Label(main,text="Service Records",
             bg=BG,
             font=("Segoe UI",26,"bold")).pack(pady=30)

    c = shadow_card(main)

    tree = ttk.Treeview(c,
        columns=("Date","KM","Cost","Type"),
        show="headings",height=12)

    for col in ("Date","KM","Cost","Type"):
        tree.heading(col,text=col)
        tree.column(col,anchor="center")

    tree.pack(fill="both",expand=True)

# ================= RUN =================
splash()
login_screen()
root.mainloop()
