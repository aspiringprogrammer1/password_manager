import hashlib
import customtkinter as ctk
from tkinter import messagebox
from src.db_manager import DatabaseManager
from src.crypto_manager import CryptoManager
from src.ui import CipherKeepApp

def login_screen():
    db = DatabaseManager()
    crypto = CryptoManager()
    
    app = ctk.CTk()
    app.title("Login - CipherKeep")
    app.geometry("400x300")
    
    existing_hash = db.get_master_hash()
    
    ctk.CTkLabel(app, text="Welcome to CipherKeep", font=("Arial", 20)).pack(pady=20)
    
    pass_entry = ctk.CTkEntry(app, placeholder_text="Master Password", show="*", width=200)
    pass_entry.pack(pady=10)
    
    def attempt_login():
        pwd = pass_entry.get()
        # Hash input for comparison
        pwd_hash = hashlib.sha256(pwd.encode()).hexdigest()
        
        if existing_hash:
            if pwd_hash == existing_hash:
                # Success: Generate Encryption Key
                crypto.generate_key(pwd)
                app.destroy()
                # Launch Main App
                main_app = CipherKeepApp(db, crypto)
                main_app.mainloop()
            else:
                messagebox.showerror("Error", "Invalid Password")
        else:
            # Registration Mode
            db.set_master_hash(pwd_hash)
            crypto.generate_key(pwd)
            messagebox.showinfo("Setup", "Master Password Set! Don't forget it.")
            app.destroy()
            main_app = CipherKeepApp(db, crypto)
            main_app.mainloop()

    btn_text = "Login" if existing_hash else "Create Vault"
    ctk.CTkButton(app, text=btn_text, command=attempt_login).pack(pady=20)
    
    app.mainloop()

if __name__ == "__main__":
    login_screen()