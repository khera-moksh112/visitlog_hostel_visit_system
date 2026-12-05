"""
VisitLog - Hostel Visitor Management System
Pure Python desktop application. Uses Tkinter + SQLite from the standard library.
No Flask, Django, web server, JSON, or third-party packages.
"""
import hashlib
import os
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, date
from tracemalloc import start

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(APP_DIR, "visitlog.db")
PURPOSES = ["Family Visit", "Friend Visit", "Delivery", "Maintenance/Repair",
            "Official/Guest", "Vendor", "Other"]
BLOCKS = ["Block A", "Block B", "Block C", "Block D"]

BG = "#f3f6fb"
NAVY = "#172554"
BLUE = "#3157c8"
TEAL = "#0f8b8d"
WHITE = "#ffffff"
TEXT = "#172033"
MUTED = "#68758b"
BORDER = "#e2e8f0"


def password_hash(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def connect_db():
    con = sqlite3.connect(r"C:\Users\Dell\OneDrive\Desktop\main project\visitlog_moksh.db")
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con


def init_db():
    with connect_db() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL, username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'Warden'
        );
        CREATE TABLE IF NOT EXISTS residents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, roll_no TEXT UNIQUE NOT NULL,
            room_no TEXT NOT NULL, block TEXT NOT NULL,
            phone TEXT, course TEXT, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS visitors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            visitor_name TEXT NOT NULL, phone TEXT NOT NULL,
            id_proof TEXT, purpose TEXT NOT NULL,
            resident_id INTEGER NOT NULL, check_in TEXT NOT NULL,
            check_out TEXT, status TEXT NOT NULL DEFAULT 'Inside',
            notes TEXT, logged_by INTEGER,
            FOREIGN KEY (resident_id) REFERENCES residents(id),
            FOREIGN KEY (logged_by) REFERENCES users(id)
        );
        """)
        if con.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
            con.execute("INSERT INTO users(full_name,username,password,role) VALUES(?,?,?,?)",
                        ("Demo Warden", "warden", password_hash("warden123"), "Warden"))
            samples = [
                ("Aarav Sharma","R2023001","101","Block A","9876543210","B.Tech CSE"),
                ("Priya Nair","R2023002","205","Block B","9876500011","B.Sc Physics"),
                ("Rohan Mehta","R2022014","310","Block A","9876500022","MBA"),
                ("Isha Kapoor","R2023045","118","Block C","9876500033","B.Com"),
                ("Vikram Singh","R2021009","402","Block D","9876500044","M.Tech ECE"),
                ("Neha Verma","R2023077","220","Block B","9876500055","BA English"),
                ("Karan Patel","R2022033","150","Block C","9876500066","B.Tech Mech"),
            ]
            now = datetime.now().isoformat(timespec="seconds")
            for r in samples:
                con.execute("""INSERT INTO residents(name,roll_no,room_no,block,phone,course,created_at)
                            VALUES(?,?,?,?,?,?,?)""", (*r, now))


class VisitLogApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("VisitLog | Hostel Visitor Management")
        self.geometry("1220x760")
        self.minsize(1020, 650)
        self.configure(bg=BG)
        self.current_user = None
        self.selected_resident_id = None
        self.selected_visitor_id = None
        self.setup_style()
        self.show_login()

    def format_timestamp(self, value):
        if not value:
            return "Not checked out"
        dt = datetime.fromisoformat(value)
        return dt.strftime("%d-%m-%Y %I:%M:%S %p")
    
    def setup_style(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background=BG)
        style.configure("Card.TFrame", background=WHITE)
        style.configure("TLabel", background=BG, foreground=TEXT, font=("Segoe UI", 10))
        style.configure("Title.TLabel", font=("Segoe UI", 21, "bold"), foreground=NAVY, background=BG)
        style.configure("Sub.TLabel", font=("Segoe UI", 10), foreground=MUTED, background=BG)
        style.configure("CardTitle.TLabel", font=("Segoe UI", 10, "bold"), foreground=MUTED, background=WHITE)
        style.configure("Metric.TLabel", font=("Segoe UI", 24, "bold"), foreground=NAVY, background=WHITE)
        style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=(12, 8))
        style.configure("Primary.TButton", background=BLUE, foreground=WHITE)
        style.map("Primary.TButton", background=[("active", "#2445a8")])
        style.configure("Accent.TButton", background=TEAL, foreground=WHITE)
        style.map("Accent.TButton", background=[("active", "#0b6f71")])
        style.configure("Treeview", rowheight=30, font=("Segoe UI", 9), background=WHITE,
                        fieldbackground=WHITE, foreground=TEXT)
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"),
                        background="#eaf0fb", foreground=NAVY, padding=8)
        style.map("Treeview", background=[("selected", "#dbeafe")],
                foreground=[("selected", NAVY)])
        style.configure("TNotebook", background=BG, borderwidth=0)
        style.configure("TNotebook.Tab", padding=(18, 10), font=("Segoe UI", 10, "bold"))

    def clear(self):
        for child in self.winfo_children():
            child.destroy()

    def show_login(self):
        self.clear()
        outer = tk.Frame(self, bg=BG)
        outer.pack(expand=True, fill="both")
        panel = tk.Frame(outer, bg=WHITE, padx=42, pady=38, highlightbackground=BORDER, highlightthickness=1)
        panel.place(relx=.5, rely=.5, anchor="center", width=430, height=470)
        tk.Label(panel, text="VISITLOG", bg=WHITE, fg=BLUE, font=("Segoe UI", 25, "bold")).pack(pady=(10, 3))
        tk.Label(panel, text="HOSTEL VISITOR MANAGEMENT", bg=WHITE, fg=MUTED,
                font=("Segoe UI", 9, "bold")).pack(pady=(0, 28))
        tk.Label(panel, text="Welcome back", bg=WHITE, fg=NAVY, font=("Segoe UI", 17, "bold")).pack(anchor="w")
        tk.Label(panel, text="Sign in to manage hostel entry records.", bg=WHITE, fg=MUTED).pack(anchor="w", pady=(3, 20))
        self.login_user = self.field(panel, "Username", "warden")
        self.login_pass = self.field(panel, "Password", "", show="•")
        ttk.Button(panel, text="SIGN IN", style="Primary.TButton", command=self.login).pack(fill="x", pady=(22, 10))
        tk.Label(panel, text="Demo login: warden  |  warden123", bg=WHITE, fg=MUTED,
                font=("Segoe UI", 9)).pack()
        tk.Label(outer, text="Simple • Secure • Organized", bg=BG, fg=MUTED).pack(side="bottom", pady=22)

    def field(self, parent, label, value="", show=None, width=None):
        wrap = tk.Frame(parent, bg=WHITE)
        wrap.pack(fill="x", pady=7)
        tk.Label(wrap, text=label, bg=WHITE, fg=MUTED, font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0, 5))
        ent = ttk.Entry(wrap, show=show, width=width)
        ent.pack(fill="x", ipady=7)
        ent.insert(0, value)
        return ent

    def login(self):
        username, password = self.login_user.get().strip(), self.login_pass.get()
        with connect_db() as con:
            user = con.execute("SELECT * FROM users WHERE username=? AND password=?",
                            (username, password_hash(password))).fetchone()
        if not user:
            messagebox.showerror("Sign in failed", "Incorrect username or password.")
            return
        self.current_user = user
        self.show_main()

    def show_main(self):
        self.clear()
        shell = tk.Frame(self, bg=BG)
        shell.pack(fill="both", expand=True)
        sidebar = tk.Frame(shell, bg=NAVY, width=220)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        tk.Label(sidebar, text="VISITLOG", bg=NAVY, fg=WHITE,
                font=("Segoe UI", 22, "bold")).pack(anchor="w", padx=23, pady=(28, 2))
        tk.Label(sidebar, text="HOSTEL MANAGEMENT", bg=NAVY, fg="#aebce5",
                font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=24, pady=(0, 32))
        for label, tab in [("▦   Dashboard", 0), ("＋   Visitor Check-in", 1),
                        ("▤   Visitor Log", 2), ("♙   Residents", 3)]:
            ttk.Button(sidebar, text=label, command=lambda t=tab: self.tabs.select(t)).pack(fill="x", padx=14, pady=5)
        tk.Frame(sidebar, bg="#34436b", height=1).pack(fill="x", padx=18, pady=22)
        tk.Label(sidebar, text=f"Signed in as\n{self.current_user['full_name']}\n{self.current_user['role']}",
                bg=NAVY, fg="#d6def5", justify="left", font=("Segoe UI", 9)).pack(anchor="w", padx=24)
        ttk.Button(sidebar, text="Log out", command=self.logout).pack(side="bottom", fill="x", padx=14, pady=18)

        content = tk.Frame(shell, bg=BG, padx=26, pady=22)
        content.pack(side="left", fill="both", expand=True)
        top = tk.Frame(content, bg=BG)
        top.pack(fill="x", pady=(0, 18))
        tk.Label(top, text="Hostel Operations", bg=BG, fg=NAVY,
                font=("Segoe UI", 20, "bold")).pack(side="left")
        tk.Label(top, text=datetime.now().strftime("%A, %d %B %Y"), bg=BG, fg=MUTED,
                font=("Segoe UI", 10)).pack(side="right", pady=9)
        self.tabs = ttk.Notebook(content)
        self.tabs.pack(fill="both", expand=True)
        self.dashboard_tab = ttk.Frame(self.tabs, padding=16)
        self.checkin_tab = ttk.Frame(self.tabs, padding=16)
        self.visitors_tab = ttk.Frame(self.tabs, padding=16)
        self.residents_tab = ttk.Frame(self.tabs, padding=16)
        for frame, title in [(self.dashboard_tab,"Dashboard"),(self.checkin_tab,"Check-in"),
                            (self.visitors_tab,"Visitor Log"),(self.residents_tab,"Residents")]:
            self.tabs.add(frame, text=title)
        self.build_dashboard()
        self.build_checkin()
        self.build_visitors()
        self.build_residents()

    def logout(self):
        self.current_user = None
        self.show_login()

    def section_heading(self, parent, title, subtitle):
        tk.Label(parent, text=title, bg=BG, fg=NAVY, font=("Segoe UI", 17, "bold")).pack(anchor="w")
        tk.Label(parent, text=subtitle, bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", pady=(2, 14))

    def build_dashboard(self):
        f = self.dashboard_tab
        self.section_heading(f, "Dashboard overview", "A quick look at today's hostel visitor activity.")
        cards = tk.Frame(f, bg=BG)
        cards.pack(fill="x", pady=(0, 18))
        with connect_db() as con:
            total = con.execute("SELECT COUNT(*) FROM visitors").fetchone()[0]
            inside = con.execute("SELECT COUNT(*) FROM visitors WHERE status='Inside'").fetchone()[0]
            residents = con.execute("SELECT COUNT(*) FROM residents").fetchone()[0]
            today_count = con.execute("SELECT COUNT(*) FROM visitors WHERE date(check_in)=?", (date.today().isoformat(),)).fetchone()[0]
        for title, value, color in [("TOTAL VISITORS",total,BLUE),("CURRENTLY INSIDE",inside,TEAL),
                                    ("TOTAL RESIDENTS",residents,"#8b5cf6"),("VISITS TODAY",today_count,"#d97706")]:
            c = tk.Frame(cards, bg=WHITE, padx=18, pady=17, highlightbackground=BORDER, highlightthickness=1)
            c.pack(side="left", fill="both", expand=True, padx=(0, 12))
            tk.Label(c, text=title, bg=WHITE, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w")
            tk.Label(c, text=str(value), bg=WHITE, fg=color, font=("Segoe UI", 25, "bold")).pack(anchor="w", pady=(7, 0))
        lower = tk.Frame(f, bg=BG)
        lower.pack(fill="both", expand=True)
        left = tk.Frame(lower, bg=WHITE, padx=16, pady=14, highlightbackground=BORDER, highlightthickness=1)
        left.pack(side="left", fill="both", expand=True, padx=(0, 10))
        tk.Label(left, text="Recent visitor activity", bg=WHITE, fg=NAVY, font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 10))
        tree = self.make_tree(left, [("visitor","Visitor",150),("resident","Visiting resident",150),("status","Status",100),("time","Check-in",145)], height=9)
        with connect_db() as con:
            rows = con.execute("""SELECT v.visitor_name,r.name resident,v.status,v.check_in
                FROM visitors v JOIN residents r ON r.id=v.resident_id ORDER BY v.id DESC LIMIT 10""").fetchall()
        for r in rows:
            tree.insert("", "end", values=(r["visitor_name"],r["resident"],r["status"],r["check_in"].replace("T"," ")[:16]))
        right = tk.Frame(lower, bg="#eaf0fb", padx=18, pady=18)
        right.pack(side="right", fill="y")
        tk.Label(right, text="Quick actions", bg="#eaf0fb", fg=NAVY, font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 14))
        ttk.Button(right, text="＋  New visitor check-in", style="Primary.TButton",
                command=lambda: self.tabs.select(1)).pack(fill="x", pady=5)
        ttk.Button(right, text="▤  Open visitor log", command=lambda: self.tabs.select(2)).pack(fill="x", pady=5)
        ttk.Button(right, text="♙  Manage residents", command=lambda: self.tabs.select(3)).pack(fill="x", pady=5)

    def make_tree(self, parent, columns, height=12):
        holder = tk.Frame(parent, bg=WHITE)
        holder.pack(fill="both", expand=True)
        keys = [c[0] for c in columns]
        tree = ttk.Treeview(holder, columns=keys, show="headings", height=height)
        for key, label, width in columns:
            tree.heading(key, text=label)
            tree.column(key, width=width, minwidth=65, anchor="w")
        sy = ttk.Scrollbar(holder, orient="vertical", command=tree.yview)
        sx = ttk.Scrollbar(holder, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
        tree.grid(row=0,column=0,sticky="nsew")
        sy.grid(row=0,column=1,sticky="ns")
        sx.grid(row=1,column=0,sticky="ew")
        holder.rowconfigure(0,weight=1); holder.columnconfigure(0,weight=1)
        return tree

    def build_checkin(self):
        f = self.checkin_tab
        self.section_heading(f, "Register a visitor", "Enter visitor details and select the resident they are visiting.")
        form = tk.Frame(f, bg=WHITE, padx=24, pady=20, highlightbackground=BORDER, highlightthickness=1)
        form.pack(fill="x", anchor="n")
        self.v_name = self.form_entry(form, "Visitor full name", 0, 0)
        self.v_phone = self.form_entry(form, "Phone number", 0, 1)
        self.v_id = self.form_entry(form, "ID proof (optional)", 1, 0)
        self.v_purpose = self.form_combo(form, "Purpose of visit", PURPOSES, 1, 1)
        self.v_resident = self.form_combo(form, "Resident to visit", [], 2, 0, span=2)
        self.v_notes = self.form_entry(form, "Notes (optional)", 3, 0, span=2)
        self.refresh_resident_choices()
        actions = tk.Frame(f, bg=BG)
        actions.pack(fill="x", pady=16)
        ttk.Button(actions, text="Save check-in", style="Primary.TButton", command=self.save_checkin).pack(side="left")
        ttk.Button(actions, text="Clear form", command=self.clear_checkin).pack(side="left", padx=9)

    def form_entry(self, parent, label, row, col, span=1):
        box = tk.Frame(parent, bg=WHITE)
        box.grid(row=row, column=col, columnspan=span, sticky="ew", padx=(0, 18), pady=8)
        tk.Label(box, text=label, bg=WHITE, fg=MUTED, font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0,5))
        e = ttk.Entry(box)
        e.pack(fill="x", ipady=6)
        parent.columnconfigure(col, weight=1)
        return e

    def form_combo(self, parent, label, values, row, col, span=1):
        box = tk.Frame(parent, bg=WHITE)
        box.grid(row=row, column=col, columnspan=span, sticky="ew", padx=(0,18), pady=8)
        tk.Label(box, text=label, bg=WHITE, fg=MUTED, font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0,5))
        c = ttk.Combobox(box, values=values, state="readonly")
        c.pack(fill="x", ipady=5)
        parent.columnconfigure(col, weight=1)
        return c

    def refresh_resident_choices(self):
        with connect_db() as con:
            rows = con.execute("SELECT id,name,room_no,block FROM residents ORDER BY name").fetchall()
        self.resident_map = {f"{r['name']} | Room {r['room_no']} | {r['block']}": r["id"] for r in rows}
        self.v_resident["values"] = list(self.resident_map.keys())
        if self.resident_map and not self.v_resident.get():
            self.v_resident.current(0)

    def save_checkin(self):
        name, phone = self.v_name.get().strip(), self.v_phone.get().strip()
        resident = self.resident_map.get(self.v_resident.get())
        if not name or not phone or not self.v_purpose.get() or not resident:
            messagebox.showwarning("Missing details", "Please enter visitor name, phone, purpose and resident.")
            return
        with connect_db() as con:
            con.execute("""INSERT INTO visitors(visitor_name,phone,id_proof,purpose,resident_id,check_in,
                        status,notes,logged_by) VALUES(?,?,?,?,?,?,'Inside',?,?)""",
                        (name,phone,self.v_id.get().strip(),self.v_purpose.get(),resident,
                        datetime.now().isoformat(timespec="seconds"),self.v_notes.get().strip(),self.current_user["id"]))
        messagebox.showinfo("Success", f"{name} has been checked in.")
        self.clear_checkin()
        self.refresh_all()

    def clear_checkin(self):
        for e in (self.v_name,self.v_phone,self.v_id,self.v_notes):
            e.delete(0,"end")
        self.v_purpose.set("")
        self.v_resident.set("")

    def build_visitors(self):
        f = self.visitors_tab
        self.section_heading(f, "Visitor log", "Search records and check visitors out when they leave.")
        bar = tk.Frame(f, bg=BG)
        bar.pack(fill="x", pady=(0,10))
        self.vis_search = ttk.Entry(bar, width=34)
        self.vis_search.pack(side="left", ipady=6)
        self.vis_search.insert(0, "Search name, phone or resident")
        ttk.Button(bar, text="Search", command=self.load_visitors).pack(side="left", padx=7)
        ttk.Button(bar, text="Show all", command=self.reset_visitor_search).pack(side="left")
        ttk.Button(bar, text="Check out selected", style="Accent.TButton", command=self.checkout_selected).pack(side="right")
        ttk.Button(bar, text="Delete record", command=self.delete_visitor).pack(side="right", padx=7)
        self.vis_tree = self.make_tree(f,[("id","ID",50),("name","Visitor",150),("phone","Phone",110),
            ("resident","Resident",145),("room","Room",65),("purpose","Purpose",145),
            ("in","Check-in",145),("out","Check-out",145),("status","Status",100)],height=13)
        self.vis_tree.bind("<<TreeviewSelect>>", self.select_visitor)
        self.load_visitors()

    def reset_visitor_search(self):
        self.vis_search.delete(0,"end")
        self.load_visitors()

    def load_visitors(self):

        if not hasattr(self, "vis_tree"):
            return

        for item in self.vis_tree.get_children():
            self.vis_tree.delete(item)
        q = self.vis_search.get().strip()

        if q == "Search name, phone or resident":
            q = ""

        with connect_db() as con:
            rows = con.execute("""
                SELECT
                    v.*,
                    r.name AS resident,
                    r.room_no,
                    u.full_name AS warden_name

                FROM visitors v

                JOIN residents r
                    ON r.id = v.resident_id

                LEFT JOIN users u
                    ON u.id = v.logged_by

                WHERE
                    v.visitor_name LIKE ?
                    OR v.phone LIKE ?
                    OR r.name LIKE ?

                ORDER BY v.id DESC
            """, (f"%{q}%", f"%{q}%", f"%{q}%")).fetchall()

        for r in rows:
            check_in = self.format_timestamp(r["check_in"])
            check_out = self.format_timestamp(r["check_out"])

            duration = self.calculate_duration(
                r["check_in"],
                r["check_out"]
            )

            self.vis_tree.insert(
                "",
                "end",
                values=(
                    r["id"],
                    r["visitor_name"],
                    r["phone"],
                    r["resident"],
                    r["room_no"],
                    r["purpose"],
                    check_in,
                    check_out,
                    duration,
                    r["warden_name"] or "Unknown",
                    r["status"]
                )
            )

    def select_visitor(self, _event=None):
        sel = self.vis_tree.selection()
        self.selected_visitor_id = int(self.vis_tree.item(sel[0],"values")[0]) if sel else None

    def checkout_selected(self):
        if not self.selected_visitor_id:
            messagebox.showwarning("Select visitor","Choose a visitor record first."); return
        with connect_db() as con:
            row = con.execute("SELECT status,visitor_name FROM visitors WHERE id=?",(self.selected_visitor_id,)).fetchone()
            if not row: return
            if row["status"] != "Inside":
                messagebox.showinfo("Already checked out","This visitor has already checked out."); return
            con.execute("UPDATE visitors SET status='Checked Out',check_out=? WHERE id=?",
                        (datetime.now().isoformat(timespec="seconds"),self.selected_visitor_id))
        messagebox.showinfo("Check-out complete",f"{row['visitor_name']} has been checked out.")
        self.refresh_all()

    def delete_visitor(self):
        if not self.selected_visitor_id:
            messagebox.showwarning(
                "Select visitor",
                "Choose a visitor record first."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to permanently delete this visitor?"
        )
        if not confirm:
            return

        with connect_db() as con:
            con.execute(
                "DELETE FROM visitors WHERE id=?",
                (self.selected_visitor_id,)
            )

        self.reset_visitor_sequence()
        self.selected_visitor_id = None
        self.refresh_all()
        messagebox.showinfo(
            "Success",
            "Visitor record deleted successfully."
        )

    def build_residents(self):
        f = self.residents_tab
        self.section_heading(f, "Resident directory", "Maintain hostel resident information.")
        form = tk.Frame(f,bg=WHITE,padx=16,pady=13,highlightbackground=BORDER,highlightthickness=1)
        form.pack(fill="x",pady=(0,12))
        self.r_name=self.form_entry(form,"Full name",0,0)
        self.r_roll=self.form_entry(form,"Roll number",0,1)
        self.r_room=self.form_entry(form,"Room number",0,2)
        self.r_block=self.form_combo(form,"Hostel block",BLOCKS,0,3)
        self.r_phone=self.form_entry(form,"Phone",1,0)
        self.r_course=self.form_entry(form,"Course",1,1)
        buttons=tk.Frame(form,bg=WHITE)
        buttons.grid(row=1,column=2,columnspan=2,sticky="e",pady=8)
        ttk.Button(buttons,text="Add resident",style="Primary.TButton",command=self.add_resident).pack(side="left",padx=3)
        ttk.Button(buttons,text="Update selected",command=self.update_resident).pack(side="left",padx=3)
        ttk.Button(buttons,text="Delete selected",command=self.remove_resident).pack(side="left",padx=3)
        ttk.Button(buttons,text="Clear",command=self.clear_resident_form).pack(side="left",padx=3)
        self.res_tree=self.make_tree(f,[("id","ID",50),("name","Resident",180),("roll","Roll number",120),
            ("room","Room",75),("block","Block",100),("phone","Phone",120),("course","Course",160)],height=9)
        self.res_tree.bind("<<TreeviewSelect>>",self.select_resident)
        self.load_residents()

    def load_residents(self):
        if not hasattr(self,"res_tree"): return
        for i in self.res_tree.get_children(): self.res_tree.delete(i)
        with connect_db() as con:
            rows=con.execute("SELECT * FROM residents ORDER BY name").fetchall()
        for r in rows:
            self.res_tree.insert("","end",values=(r["id"],r["name"],r["roll_no"],r["room_no"],r["block"],r["phone"] or "",r["course"] or ""))

    def select_resident(self,_event=None):
        sel=self.res_tree.selection()
        if not sel:return
        vals=self.res_tree.item(sel[0],"values")
        self.selected_resident_id=int(vals[0])
        entries=[self.r_name,self.r_roll,self.r_room,self.r_phone,self.r_course]
        for e,v in zip(entries,[vals[1],vals[2],vals[3],vals[5],vals[6]]):
            e.delete(0,"end");e.insert(0,v)
        self.r_block.set(vals[4])

    def resident_values(self):
        vals=[self.r_name.get().strip(),self.r_roll.get().strip(),self.r_room.get().strip(),
            self.r_block.get(),self.r_phone.get().strip(),self.r_course.get().strip()]
        if not all(vals[:4]):
            messagebox.showwarning("Missing details","Name, roll number, room and block are required.");return None
        return vals

    def add_resident(self):
        v=self.resident_values()
        if not v:return
        try:
            with connect_db() as con:
                con.execute("""INSERT INTO residents(name,roll_no,room_no,block,phone,course,created_at)
                    VALUES(?,?,?,?,?,?,?)""",(*v,datetime.now().isoformat(timespec="seconds")))
        except sqlite3.IntegrityError:
            messagebox.showerror("Duplicate roll number","That roll number is already registered.");return
        self.clear_resident_form();self.refresh_all()

    def update_resident(self):
        if not self.selected_resident_id:
            messagebox.showwarning("Select resident","Choose a resident to update.");return
        v=self.resident_values()
        if not v:return
        try:
            with connect_db() as con:
                con.execute("""UPDATE residents SET name=?,roll_no=?,room_no=?,block=?,phone=?,course=? WHERE id=?""",
                            (*v,self.selected_resident_id))
        except sqlite3.IntegrityError:
            messagebox.showerror("Duplicate roll number","That roll number is already used.");return
        self.clear_resident_form();self.refresh_all()

    def remove_resident(self):
        if not self.selected_resident_id:
            messagebox.showwarning("Select resident","Choose a resident to delete.");return
        with connect_db() as con:
            count=con.execute("SELECT COUNT(*) FROM visitors WHERE resident_id=?",(self.selected_resident_id,)).fetchone()[0]
        if count:
            messagebox.showerror("Cannot delete","This resident has visitor history. Keep the record for data integrity.");return
        if messagebox.askyesno("Confirm delete","Delete the selected resident?"):
            with connect_db() as con:
                con.execute("DELETE FROM residents WHERE id=?",(self.selected_resident_id,))
            self.clear_resident_form();self.refresh_all()

    def clear_resident_form(self):
        for e in (self.r_name,self.r_roll,self.r_room,self.r_phone,self.r_course):e.delete(0,"end")
        self.r_block.set("");self.selected_resident_id=None
        if hasattr(self, "res_tree"):
            self.res_tree.selection_remove(self.res_tree.selection())

    def refresh_all(self):
        self.selected_visitor_id=None
        self.load_visitors()
        self.load_residents()
        self.refresh_resident_choices()
        # Rebuild dashboard metrics and recent activity.
        self.tabs.forget(0)
        self.dashboard_tab=ttk.Frame(self.tabs,padding=16)
        self.tabs.insert(0,self.dashboard_tab,text="Dashboard")
        self.build_dashboard()
        self.tabs.select(0)
    def calculate_duration(self, check_in, check_out):
        start = datetime.fromisoformat(check_in)
        if check_out:
            end = datetime.fromisoformat(check_out)
        else:
            end = datetime.now()
        duration = end - start
        total_seconds = int(duration.total_seconds())
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        return f"{hours}h {minutes}m"
    def reset_visitor_sequence(self):
        with connect_db() as con:
            count = con.execute(
                "SELECT COUNT(*) FROM visitors"
            ).fetchone()[0]

            if count == 0:
                con.execute(
                    "DELETE FROM sqlite_sequence WHERE name='visitors'"
                )

if __name__ == "__main__":
    init_db()
    VisitLogApp().mainloop()
