import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import re

class AnalyticsEngine:
    def __init__(self, db_manager, crypto_manager):
        self.db = db_manager
        self.crypto = crypto_manager

    def fetch_data_frame(self):
        """Loads DB data into a Pandas DataFrame."""
        rows = self.db.get_entries()
        if not rows:
            return pd.DataFrame()
        
        df = pd.DataFrame(rows, columns=['ID', 'Site', 'Username', 'Encrypted_Pass', 'Category', 'Date'])
        
        # Decrypt passwords for analysis (in memory only)
        # Note: In a real production app, be careful analyzing raw passwords. 
        # This is for the 'scientific/engineering' requirement demonstration.
        try:
            df['Password'] = df['Encrypted_Pass'].apply(lambda x: self.crypto.decrypt_data(x))
            df['Length'] = df['Password'].apply(len)
            df['Strength'] = df['Password'].apply(self._assess_strength)
        except Exception as e:
            print(f"Error decrypting for analytics: {e}")
            return pd.DataFrame()
            
        return df

    def _assess_strength(self, password):
        """Simple heuristic for password strength."""
        score = 0
        if len(password) >= 8: score += 1
        if len(password) >= 12: score += 1
        if re.search(r"\d", password): score += 1
        if re.search(r"[A-Z]", password): score += 1
        if re.search(r"[!@#$%^&*]", password): score += 1
        
        if score <= 2: return "Weak"
        elif score <= 4: return "Medium"
        else: return "Strong"

    def create_category_pie_chart(self, parent_frame):
        """Generates a Matplotlib Pie Chart of account categories."""
        df = self.fetch_data_frame()
        if df.empty: return None

        # Pandas usage
        category_counts = df['Category'].value_counts()

        # Matplotlib usage
        fig, ax = plt.subplots(figsize=(5, 4), dpi=100)
        fig.patch.set_facecolor('#2b2b2b') # Dark mode bg
        ax.set_facecolor('#2b2b2b')
        
        colors = plt.cm.Paired(np.linspace(0, 1, len(category_counts)))
        
        wedges, texts, autotexts = ax.pie(
            category_counts, 
            labels=category_counts.index, 
            autopct='%1.1f%%', 
            colors=colors,
            startangle=140,
            textprops=dict(color="white")
        )
        
        ax.set_title("Vault Distribution by Category", color='white')
        
        # Embed in Tkinter
        canvas = FigureCanvasTkAgg(fig, master=parent_frame)
        canvas.draw()
        return canvas.get_tk_widget()

    def create_strength_bar_chart(self, parent_frame):
        """Generates a Bar Chart of password strengths."""
        df = self.fetch_data_frame()
        if df.empty: return None

        strength_counts = df['Strength'].value_counts().reindex(["Weak", "Medium", "Strong"], fill_value=0)

        fig, ax = plt.subplots(figsize=(5, 4), dpi=100)
        fig.patch.set_facecolor('#2b2b2b')
        ax.set_facecolor('#2b2b2b')

        bars = ax.bar(strength_counts.index, strength_counts.values, color=['#ff4d4d', '#ffcc00', '#00cc66'])
        
        ax.set_ylabel('Count', color='white')
        ax.set_title('Password Health Check', color='white')
        ax.tick_params(colors='white')
        ax.spines['bottom'].set_color('white')
        ax.spines['left'].set_color('white')
        
        canvas = FigureCanvasTkAgg(fig, master=parent_frame)
        canvas.draw()
        return canvas.get_tk_widget()
    

    def get_duplicate_warnings(self):
        """
        Identifies sites that share the same password.
        Returns a list of lists, where each inner list contains sites sharing a password.
        """
        df = self.fetch_data_frame()
        if df.empty:
            return []

        # Find all rows where the password is duplicated (keep=False marks all duplicates as True)
        dupes = df[df.duplicated(subset=['Password'], keep=False)]
        
        if dupes.empty:
            return []

        # Group by the actual password to cluster the sites together
        # We don't return the password itself for security, just the list of sites
        grouped_sites = dupes.groupby('Password')['Site'].apply(list).tolist()
        
        return grouped_sites