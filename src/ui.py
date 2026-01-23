import customtkinter as ctk
import pyperclip
from tkinter import messagebox
from .analytics import AnalyticsEngine
from .generator import PasswordGenerator
import pandas as pd
from tkinter import filedialog
from .manual_generator import ManualGenerator
import subprocess # To open the PDF automatically
import os

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class CipherKeepApp(ctk.CTk):
    def __init__(self, db_manager, crypto_manager):
        super().__init__()
        self.db = db_manager
        self.crypto = crypto_manager
        self.analytics = AnalyticsEngine(self.db, self.crypto)
        self.generator = PasswordGenerator() # Initialize here
        
        self.title("CipherKeep | Secure Vault")
        self.geometry("900x600")

        # Layout Configuration
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_label = ctk.CTkLabel(self.sidebar_frame, text="CipherKeep", font=ctk.CTkFont(size=20, weight="bold"))
        self.sidebar_label.grid(row=0, column=0, padx=20, pady=20)

        self.btn_vault = ctk.CTkButton(self.sidebar_frame, text="My Vault", command=self.show_vault)
        self.btn_vault.grid(row=1, column=0, padx=20, pady=10)
        
        self.btn_stats = ctk.CTkButton(self.sidebar_frame, text="Analytics Dashboard", command=self.show_stats)
        self.btn_stats.grid(row=2, column=0, padx=20, pady=10)

        self.btn_export = ctk.CTkButton(self.sidebar_frame, text="Export CSV", fg_color="#555", command=self.export_csv)
        self.btn_export.grid(row=4, column=0, padx=20, pady=10)

        self.btn_help = ctk.CTkButton(self.sidebar_frame, text="Help / Manual", fg_color="#444", command=self.generate_manual)
        self.btn_help.grid(row=5, column=0, padx=20, pady=10)

        self.btn_add = ctk.CTkButton(self.sidebar_frame, text="+ Add New", fg_color="green", command=self.open_add_dialog)
        self.btn_add.grid(row=3, column=0, padx=20, pady=10)

        # Main Content Area
        self.main_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.main_frame.grid(row=0, column=1, sticky="nsew")

        self.show_vault()

    def clear_main_frame(self):
        for widget in self.main_frame.winfo_children():
            widget.destroy()

    def show_vault(self):
        self.clear_main_frame()
        
        # Header
        header = ctk.CTkLabel(self.main_frame, text="Credentials Vault", font=ctk.CTkFont(size=24))
        header.pack(pady=20, padx=20, anchor="w")

        # Scrollable list
        self.scroll_frame = ctk.CTkScrollableFrame(self.main_frame, width=600, height=400)
        self.scroll_frame.pack(fill="both", expand=True, padx=20, pady=10)

        entries = self.db.get_entries()
        
        if not entries:
            ctk.CTkLabel(self.scroll_frame, text="No passwords saved yet.").pack(pady=20)
        
        for entry in entries:
            eid, site, user, enc_pass, cat, date = entry
            
            card = ctk.CTkFrame(self.scroll_frame)
            card.pack(fill="x", pady=5, padx=5)
            
            # Site info
            ctk.CTkLabel(card, text=f"{site} ({cat})", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=10)
            ctk.CTkLabel(card, text=user).pack(side="left", padx=10)
            
            # Buttons
            btn_del = ctk.CTkButton(card, text="Del", width=40, fg_color="red", command=lambda i=eid: self.delete_entry(i))
            btn_del.pack(side="right", padx=5, pady=5)
            
            btn_copy = ctk.CTkButton(card, text="Copy Pass", width=80, command=lambda p=enc_pass: self.copy_pass(p))
            btn_copy.pack(side="right", padx=5, pady=5)

    def show_stats(self):
        self.clear_main_frame()
        
        # --- Header ---
        header = ctk.CTkLabel(self.main_frame, text="Security Analytics", font=ctk.CTkFont(size=24, weight="bold"))
        header.pack(pady=(20, 10), padx=20, anchor="w")

        # --- Scrollable Container for the whole dashboard ---
        dashboard_scroll = ctk.CTkScrollableFrame(self.main_frame, fg_color="transparent")
        dashboard_scroll.pack(fill="both", expand=True, padx=10, pady=10)

        # --- Charts Section ---
        charts_frame = ctk.CTkFrame(dashboard_scroll, fg_color="transparent")
        charts_frame.pack(fill="x", pady=10)

        try:
            # Pie Chart
            chart1 = self.analytics.create_category_pie_chart(charts_frame)
            if chart1: chart1.pack(side="left", fill="both", expand=True, padx=5)
            
            # Bar Chart
            chart2 = self.analytics.create_strength_bar_chart(charts_frame)
            if chart2: chart2.pack(side="right", fill="both", expand=True, padx=5)
            
            if not chart1 and not chart2:
                ctk.CTkLabel(charts_frame, text="Add passwords to see analytics.").pack(pady=40)

        except Exception as e:
            ctk.CTkLabel(charts_frame, text=f"Could not load charts: {e}").pack()

        # --- Divider ---
        ctk.CTkFrame(dashboard_scroll, height=2, fg_color="gray").pack(fill="x", pady=20)

        # --- Duplicate Password Detection Section ---
        risk_label = ctk.CTkLabel(dashboard_scroll, text="⚠ Risk Assessment: Duplicate Passwords", 
                                  font=ctk.CTkFont(size=18, weight="bold"), text_color="#D35B58")
        risk_label.pack(anchor="w", padx=10)

        duplicates = self.analytics.get_duplicate_warnings()

        if not duplicates:
            # Good news message
            ctk.CTkLabel(dashboard_scroll, text="✅ Great job! No duplicate passwords detected.", 
                         text_color="green", font=ctk.CTkFont(size=14)).pack(anchor="w", padx=20, pady=10)
        else:
            # Bad news message
            ctk.CTkLabel(dashboard_scroll, text=f"Found {len(duplicates)} group(s) of sites sharing passwords.", 
                         text_color="orange").pack(anchor="w", padx=20)
            
            # List the specific sites
            for group in duplicates:
                group_str = ", ".join(group)
                warn_frame = ctk.CTkFrame(dashboard_scroll, border_width=1, border_color="#D35B58")
                warn_frame.pack(fill="x", padx=10, pady=5)
                
                ctk.CTkLabel(warn_frame, text="REUSED PASSWORD FOUND ON:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=10, pady=(5,0))
                ctk.CTkLabel(warn_frame, text=group_str, text_color="#ffcccb", wraplength=500).pack(anchor="w", padx=10, pady=(0,5))

    def open_add_dialog(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Add Credential")
        dialog.geometry("450x500")
        
        # Make modal (force focus)
        dialog.transient(self)
        dialog.grab_set()
        
        ctk.CTkLabel(dialog, text="Site Name").pack(pady=5)
        entry_site = ctk.CTkEntry(dialog, width=300)
        entry_site.pack(pady=5)
        
        ctk.CTkLabel(dialog, text="Username").pack(pady=5)
        entry_user = ctk.CTkEntry(dialog, width=300)
        entry_user.pack(pady=5)
        
        ctk.CTkLabel(dialog, text="Password").pack(pady=5)
        
        # Frame for Password Entry + Generate Button
        pass_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        pass_frame.pack(pady=5)
        
        entry_pass = ctk.CTkEntry(pass_frame, show="*", width=200)
        entry_pass.pack(side="left", padx=5)
        
        def generate_fill():
            """Generates a password and fills the entry."""
            try:
                # Generate a 16-char strong password
                secure_pass = self.generator.generate(length=16, use_symbols=True)
                
                # Clear current and insert new
                entry_pass.delete(0, 'end')
                entry_pass.insert(0, secure_pass)
                
                # Show password momentarily so user sees it worked
                entry_pass.configure(show="") 
                dialog.after(2000, lambda: entry_pass.configure(show="*")) # Hide after 2s
            except Exception as e:
                messagebox.showerror("Error", str(e))

        btn_gen = ctk.CTkButton(pass_frame, text="⚡ Generate", width=80, fg_color="#D35B58", command=generate_fill)
        btn_gen.pack(side="left", padx=5)
        
        ctk.CTkLabel(dialog, text="Category").pack(pady=5)
        entry_cat = ctk.CTkOptionMenu(dialog, values=["Social", "Work", "Finance", "General"])
        entry_cat.pack(pady=5)
        
        def save():
            site = entry_site.get()
            user = entry_user.get()
            pwd = entry_pass.get()
            cat = entry_cat.get()
            
            if site and user and pwd:
                enc_pwd = self.crypto.encrypt_data(pwd)
                self.db.add_entry(site, user, enc_pwd, cat)
                self.show_vault() 
                dialog.destroy()
            else:
                messagebox.showwarning("Missing Info", "Please fill all fields.")
            
        ctk.CTkButton(dialog, text="Save Entry", width=200, height=40, command=save).pack(pady=30)
        

    def copy_pass(self, enc_pass):
        try:
            dec_pass = self.crypto.decrypt_data(enc_pass)
            pyperclip.copy(dec_pass)
            messagebox.showinfo("Success", "Password copied to clipboard!")
        except Exception as e:
            messagebox.showerror("Error", "Decryption failed.")

    def delete_entry(self, entry_id):
        if messagebox.askyesno("Confirm", "Delete this entry?"):
            self.db.delete_entry(entry_id)
            self.show_vault()

    def export_csv(self):
        """Exports the decrypted vault to a CSV file."""
        # Security Warning
        confirm = messagebox.askyesno(
            "Security Warning", 
            "This will export your passwords in PLAIN TEXT to a CSV file.\n\n"
            "Anyone with access to this file can see your passwords.\n"
            "Do you want to proceed?"
        )
        if not confirm:
            return

        # Open Save Dialog
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
            title="Save Vault Backup"
        )
        
        if not filename:
            return

        try:
            # 1. Fetch Data
            entries = self.db.get_entries()
            
            # 2. Process Data (Decrypting)
            data_list = []
            for entry in entries:
                eid, site, user, enc_pass, cat, date = entry
                try:
                    decrypted_pass = self.crypto.decrypt_data(enc_pass)
                except:
                    decrypted_pass = "[ERROR: DECRYPTION FAILED]"
                
                data_list.append({
                    "Site Name": site,
                    "Username": user,
                    "Password": decrypted_pass,
                    "Category": cat,
                    "Date Created": date
                })
            
            # 3. Create DataFrame and Write to CSV
            df = pd.DataFrame(data_list)
            df.to_csv(filename, index=False)
            
            messagebox.showinfo("Success", f"Vault exported successfully to:\n{filename}")
            
        except Exception as e:
            messagebox.showerror("Export Failed", f"An error occurred:\n{str(e)}")

    def generate_manual(self):
        try:
            gen = ManualGenerator()
            path = gen.generate()
            
            # Ask if user wants to open it immediately
            if messagebox.askyesno("Manual Generated", f"PDF Manual saved to:\n{path}\n\nOpen it now?"):
                if os.name == 'nt':  # Windows
                    os.startfile(path)
                elif os.name == 'posix':  # macOS/Linux
                    subprocess.call(['open', path])
        except Exception as e:
            messagebox.showerror("Error", f"Could not generate manual: {e}")        