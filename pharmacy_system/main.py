import tkinter as tk
from tkinter import messagebox, ttk, filedialog
import pandas as pd
from .backend import Backend

class PharmacyApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Eczane Envanter Sayım Sistemi")
        self.geometry("1000x700")
        self.backend = Backend()

        self.container = tk.Frame(self)
        self.container.pack(side="top", fill="both", expand=True)

        self.frames = {}

        self.show_login()

    def show_login(self):
        self.clear_frames()
        login_frame = LoginFrame(self.container, self)
        login_frame.pack(fill="both", expand=True)
        self.frames["Login"] = login_frame

    def show_main_menu(self):
        self.clear_frames()
        menu_frame = MainMenuFrame(self.container, self)
        menu_frame.pack(fill="both", expand=True)
        self.frames["Menu"] = menu_frame

        # Create menu bar
        menubar = tk.Menu(self)
        filemenu = tk.Menu(menubar, tearoff=0)
        filemenu.add_command(label="Çıkış", command=self.quit)
        menubar.add_cascade(label="Dosya", menu=filemenu)
        self.config(menu=menubar)

    def show_frame(self, frame_class, *args):
        self.clear_frames()
        frame = frame_class(self.container, self, *args)
        frame.pack(fill="both", expand=True)
        self.frames[frame_class.__name__] = frame

    def clear_frames(self):
        for frame in self.frames.values():
            frame.destroy()
        self.frames = {}

class LoginFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        tk.Label(self, text="Giriş Yap", font=("Arial", 24)).pack(pady=50)

        tk.Label(self, text="Kullanıcı Adı:").pack()
        self.username_entry = tk.Entry(self)
        self.username_entry.pack()
        self.username_entry.insert(0, "admin") # Default for convenience

        tk.Label(self, text="Şifre:").pack()
        self.password_entry = tk.Entry(self, show="*")
        self.password_entry.pack()
        self.password_entry.insert(0, "1234") # Default for convenience

        tk.Button(self, text="Giriş", command=self.login).pack(pady=20)

    def login(self):
        user = self.username_entry.get()
        pwd = self.password_entry.get()
        if self.controller.backend.login(user, pwd):
            self.controller.show_main_menu()
        else:
            messagebox.showerror("Hata", "Kullanıcı adı veya şifre hatalı.")

class MainMenuFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        tk.Label(self, text="Ana Menü", font=("Arial", 24)).pack(pady=30)

        btn_frame = tk.Frame(self)
        btn_frame.pack(pady=20)

        tk.Button(btn_frame, text="Ürün Yönetimi", width=20, height=2,
                  command=lambda: controller.show_frame(ProductManagementFrame)).grid(row=0, column=0, padx=10, pady=10)

        tk.Button(btn_frame, text="Eczane Yönetimi", width=20, height=2,
                  command=lambda: controller.show_frame(PharmacyManagementFrame)).grid(row=0, column=1, padx=10, pady=10)

        tk.Button(btn_frame, text="Kullanıcı Yönetimi", width=20, height=2,
                  command=lambda: controller.show_frame(UserManagementFrame)).grid(row=1, column=0, padx=10, pady=10)

        tk.Button(btn_frame, text="SAYIM EKRANI", width=20, height=2, bg="green", fg="white",
                  command=lambda: controller.show_frame(CountingFrame)).grid(row=1, column=1, padx=10, pady=10)

# --- Management Frames ---

class UserManagementFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        tk.Label(self, text="Kullanıcı Yönetimi", font=("Arial", 18)).pack(pady=10)
        tk.Button(self, text="Geri", command=controller.show_main_menu).pack(anchor="nw", padx=10)

        # Form
        form_frame = tk.Frame(self)
        form_frame.pack(pady=10)

        tk.Label(form_frame, text="Kullanıcı Adı:").grid(row=0, column=0)
        self.uname_entry = tk.Entry(form_frame)
        self.uname_entry.grid(row=0, column=1)

        tk.Label(form_frame, text="Şifre:").grid(row=1, column=0)
        self.pwd_entry = tk.Entry(form_frame)
        self.pwd_entry.grid(row=1, column=1)

        tk.Label(form_frame, text="Tam Ad:").grid(row=2, column=0)
        self.name_entry = tk.Entry(form_frame)
        self.name_entry.grid(row=2, column=1)

        tk.Button(form_frame, text="Ekle", command=self.add_user).grid(row=3, column=0, columnspan=2, pady=10)

        # List
        self.tree = ttk.Treeview(self, columns=("ID", "Username", "Name", "Role"), show="headings")
        self.tree.heading("ID", text="ID")
        self.tree.heading("Username", text="Kullanıcı Adı")
        self.tree.heading("Name", text="Ad Soyad")
        self.tree.heading("Role", text="Rol")
        self.tree.pack(fill="both", expand=True, padx=20, pady=10)

        self.refresh_list()

    def refresh_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        users = self.controller.backend.get_users()
        for u in users:
            self.tree.insert("", "end", values=(u['id'], u['username'], u['full_name'], u['role']))

    def add_user(self):
        success, msg = self.controller.backend.add_user(
            self.uname_entry.get(), self.pwd_entry.get(), self.name_entry.get()
        )
        if success:
            self.refresh_list()
            self.uname_entry.delete(0, "end")
            self.pwd_entry.delete(0, "end")
            self.name_entry.delete(0, "end")
        else:
            messagebox.showerror("Hata", msg)

class PharmacyManagementFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        tk.Label(self, text="Eczane Yönetimi", font=("Arial", 18)).pack(pady=10)
        tk.Button(self, text="Geri", command=controller.show_main_menu).pack(anchor="nw", padx=10)

        form_frame = tk.Frame(self)
        form_frame.pack(pady=10)

        tk.Label(form_frame, text="Eczane Adı:").grid(row=0, column=0)
        self.name_entry = tk.Entry(form_frame)
        self.name_entry.grid(row=0, column=1)

        tk.Label(form_frame, text="İl:").grid(row=1, column=0)
        self.city_entry = tk.Entry(form_frame)
        self.city_entry.grid(row=1, column=1)

        tk.Label(form_frame, text="İlçe:").grid(row=2, column=0)
        self.town_entry = tk.Entry(form_frame)
        self.town_entry.grid(row=2, column=1)

        tk.Label(form_frame, text="Semt:").grid(row=3, column=0)
        self.dist_entry = tk.Entry(form_frame)
        self.dist_entry.grid(row=3, column=1)

        tk.Button(form_frame, text="Ekle", command=self.add_pharmacy).grid(row=4, column=0, columnspan=2, pady=10)

        self.tree = ttk.Treeview(self, columns=("ID", "Name", "City", "Town", "District"), show="headings")
        self.tree.heading("ID", text="ID")
        self.tree.heading("Name", text="Ad")
        self.tree.heading("City", text="İl")
        self.tree.heading("Town", text="İlçe")
        self.tree.heading("District", text="Semt")
        self.tree.pack(fill="both", expand=True, padx=20, pady=10)

        self.refresh_list()

    def refresh_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        pharmacies = self.controller.backend.get_pharmacies()
        for p in pharmacies:
            self.tree.insert("", "end", values=(p['id'], p['name'], p['city'], p['town'], p['district']))

    def add_pharmacy(self):
        self.controller.backend.add_pharmacy(
            self.name_entry.get(), self.dist_entry.get(), self.city_entry.get(), self.town_entry.get()
        )
        self.refresh_list()
        self.name_entry.delete(0, "end")
        self.dist_entry.delete(0, "end")
        self.city_entry.delete(0, "end")
        self.town_entry.delete(0, "end")

class ProductManagementFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        tk.Label(self, text="Ürün Yönetimi", font=("Arial", 18)).pack(pady=10)
        tk.Button(self, text="Geri", command=controller.show_main_menu).pack(anchor="nw", padx=10)

        form_frame = tk.Frame(self)
        form_frame.pack(pady=10)

        tk.Label(form_frame, text="Barkod:").grid(row=0, column=0)
        self.barcode_entry = tk.Entry(form_frame)
        self.barcode_entry.grid(row=0, column=1)

        tk.Label(form_frame, text="Ürün Adı:").grid(row=1, column=0)
        self.name_entry = tk.Entry(form_frame)
        self.name_entry.grid(row=1, column=1)

        tk.Label(form_frame, text="Seri No (SN):").grid(row=2, column=0)
        self.sn_entry = tk.Entry(form_frame)
        self.sn_entry.grid(row=2, column=1)

        tk.Label(form_frame, text="SKT:").grid(row=3, column=0)
        self.exp_entry = tk.Entry(form_frame)
        self.exp_entry.grid(row=3, column=1)

        tk.Label(form_frame, text="Parti No:").grid(row=4, column=0)
        self.batch_entry = tk.Entry(form_frame)
        self.batch_entry.grid(row=4, column=1)

        tk.Button(form_frame, text="Ekle/Kaydet", command=self.add_product).grid(row=5, column=0, columnspan=2, pady=10)

        self.tree = ttk.Treeview(self, columns=("ID", "Barcode", "Name", "SN", "Exp", "Batch"), show="headings")
        self.tree.heading("ID", text="ID")
        self.tree.heading("Barcode", text="Barkod")
        self.tree.heading("Name", text="Ürün Adı")
        self.tree.heading("SN", text="Seri No")
        self.tree.heading("Exp", text="SKT")
        self.tree.heading("Batch", text="Parti No")
        self.tree.pack(fill="both", expand=True, padx=20, pady=10)

        self.refresh_list()

    def refresh_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        products = self.controller.backend.get_products()
        for p in products:
            self.tree.insert("", "end", values=(p['id'], p['barcode'], p['name'], p['serial_no'], p['expiration_date'], p['batch_no']))

    def add_product(self):
        success, msg = self.controller.backend.add_product(
            self.name_entry.get(), self.barcode_entry.get(), self.sn_entry.get(), self.exp_entry.get(), self.batch_entry.get()
        )
        if success:
            self.refresh_list()
            self.name_entry.delete(0, "end")
            self.barcode_entry.delete(0, "end")
            self.sn_entry.delete(0, "end")
            self.exp_entry.delete(0, "end")
            self.batch_entry.delete(0, "end")
        else:
            messagebox.showerror("Hata", msg)

# --- Counting Frame (The Core) ---

class CountingFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.session_id = None

        top_bar = tk.Frame(self)
        top_bar.pack(fill="x", pady=5, padx=10)

        tk.Button(top_bar, text="Ana Menü", command=controller.show_main_menu).pack(side="left")
        tk.Label(top_bar, text="SAYIM EKRANI", font=("Arial", 16, "bold")).pack(side="left", padx=20)

        # Session Setup (Select Pharmacy)
        self.setup_frame = tk.Frame(self)
        self.setup_frame.pack(pady=20)

        tk.Label(self.setup_frame, text="Sayım yapılacak Eczaneyi Seçiniz:").pack()
        self.pharmacy_var = tk.StringVar()
        self.pharmacy_combo = ttk.Combobox(self.setup_frame, textvariable=self.pharmacy_var)
        self.pharmacy_combo.pack(pady=5)

        pharmacies = self.controller.backend.get_pharmacies()
        self.pharmacy_map = {f"{p['name']} ({p['city']})": p['id'] for p in pharmacies}
        self.pharmacy_combo['values'] = list(self.pharmacy_map.keys())

        tk.Button(self.setup_frame, text="Sayımı Başlat", command=self.start_session).pack(pady=10)

        # Counting Interface (Hidden initially)
        self.counting_interface = tk.Frame(self)

        # Input Area
        input_frame = tk.Frame(self.counting_interface)
        input_frame.pack(fill="x", padx=10, pady=10)

        tk.Label(input_frame, text="BARKOD OKUT:", font=("Arial", 14)).pack(side="left")
        self.barcode_entry = tk.Entry(input_frame, font=("Arial", 14))
        self.barcode_entry.pack(side="left", padx=10, fill="x", expand=True)
        self.barcode_entry.bind("<Return>", self.on_barcode_scan)
        self.barcode_entry.focus_set()

        # Bulk Entry
        tk.Label(input_frame, text="Toplu Adet:").pack(side="left", padx=5)
        self.bulk_qty_entry = tk.Entry(input_frame, width=5)
        self.bulk_qty_entry.pack(side="left")
        tk.Button(input_frame, text="Ekle", command=self.add_bulk_qty).pack(side="left", padx=5)

        # List Area
        self.tree = ttk.Treeview(self.counting_interface, columns=("Product", "Barcode", "SN", "Batch", "Qty"), show="headings")
        self.tree.heading("Product", text="Ürün Adı")
        self.tree.heading("Barcode", text="Barkod")
        self.tree.heading("SN", text="Seri No")
        self.tree.heading("Batch", text="Parti No")
        self.tree.heading("Qty", text="Adet")
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

        # Footer (Export/Import)
        footer = tk.Frame(self.counting_interface)
        footer.pack(fill="x", padx=10, pady=10)

        tk.Button(footer, text="Excel'e Aktar", command=self.export_excel).pack(side="right", padx=5)
        tk.Button(footer, text="Excel'den Yükle", command=self.import_excel).pack(side="right", padx=5)

    def start_session(self):
        selection = self.pharmacy_var.get()
        if not selection:
            messagebox.showwarning("Uyarı", "Lütfen bir eczane seçin.")
            return

        pharm_id = self.pharmacy_map[selection]
        self.session_id = self.controller.backend.create_session(pharm_id)

        self.setup_frame.pack_forget()
        self.counting_interface.pack(fill="both", expand=True)
        self.barcode_entry.focus_set()

    def on_barcode_scan(self, event):
        code = self.barcode_entry.get()
        if not code:
            return

        parsed = self.controller.backend.parse_barcode(code)

        # Add to list
        self.controller.backend.add_inventory_item(self.session_id, parsed)

        self.barcode_entry.delete(0, "end")
        self.refresh_list()

    def add_bulk_qty(self):
        qty_str = self.bulk_qty_entry.get()
        if not qty_str.isdigit():
            messagebox.showerror("Hata", "Geçerli bir sayı girin.")
            return

        qty = int(qty_str)
        success, msg = self.controller.backend.update_last_item_quantity(self.session_id, qty)
        if success:
            self.bulk_qty_entry.delete(0, "end")
            self.refresh_list()
        else:
            messagebox.showerror("Hata", msg)

    def refresh_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        items = self.controller.backend.get_session_items(self.session_id)
        for item in items:
            self.tree.insert("", "end", values=(
                item['product_name'], item['barcode'], item['serial_no'], item['batch_no'], item['quantity']
            ))

    def export_excel(self):
        items = self.controller.backend.get_session_items(self.session_id)
        if not items:
            messagebox.showwarning("Uyarı", "Liste boş.")
            return

        filename = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel Files", "*.xlsx")])
        if filename:
            df = pd.DataFrame(items)
            # Drop technical columns
            df = df[['product_name', 'barcode', 'serial_no', 'batch_no', 'quantity', 'full_qr_text']]
            df.to_excel(filename, index=False)
            messagebox.showinfo("Başarılı", "Dosya kaydedildi.")

    def import_excel(self):
        if not self.session_id:
             messagebox.showwarning("Uyarı", "Önce bir sayım oturumu başlatmalısınız.")
             return

        filename = filedialog.askopenfilename(filetypes=[("Excel Files", "*.xlsx")])
        if filename:
            try:
                df = pd.read_excel(filename)
                # Convert NaN to empty strings for text fields
                df = df.fillna("")
                items_list = df.to_dict('records')

                self.controller.backend.import_items_from_excel(self.session_id, items_list)

                self.refresh_list()
                messagebox.showinfo("Başarılı", "Veriler içe aktarıldı.")
            except Exception as e:
                messagebox.showerror("Hata", f"İçe aktarma hatası: {str(e)}")

if __name__ == "__main__":
    app = PharmacyApp()
    app.mainloop()
