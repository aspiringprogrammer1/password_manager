from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
import os
from datetime import datetime

class ManualGenerator:
    def __init__(self, filename="CipherKeep_User_Manual.pdf"):
        self.filename = filename
        self.c = canvas.Canvas(self.filename, pagesize=letter)
        self.width, self.height = letter

    def draw_header(self):
        """Draws the header on every page."""
        self.c.setFillColor(colors.darkblue)
        self.c.rect(0, self.height - 80, self.width, 80, fill=True, stroke=False)
        
        self.c.setFillColor(colors.white)
        self.c.setFont("Helvetica-Bold", 24)
        self.c.drawString(50, self.height - 50, "CipherKeep | User Manual")
        
        self.c.setFont("Helvetica", 12)
        date_str = datetime.now().strftime("%Y-%m-%d")
        self.c.drawString(450, self.height - 50, f"Date: {date_str}")

    def draw_section(self, title, content, y_position):
        """Helper to draw a section title and text block."""
        self.c.setFillColor(colors.black)
        self.c.setFont("Helvetica-Bold", 16)
        self.c.drawString(50, y_position, title)
        
        self.c.setFont("Helvetica", 11)
        text_object = self.c.beginText(50, y_position - 20)
        text_object.setFont("Helvetica", 11)
        
        # Simple text wrapping logic
        for line in content.split('\n'):
            text_object.textLine(line)
            
        self.c.drawText(text_object)
        
        # Return new Y position (rough estimate)
        lines = content.count('\n') + 1
        return y_position - 40 - (lines * 14)

    def generate(self):
        """Builds the PDF."""
        self.draw_header()
        
        y = self.height - 120
        
        # --- Introduction ---
        intro_text = (
            "Welcome to CipherKeep, your secure credential management system.\n"
            "This application uses AES-256 encryption to ensure your data remains private.\n"
            "This manual guides you through the core features of the application."
        )
        y = self.draw_section("1. Introduction", intro_text, y)
        
        # --- Features ---
        features_text = (
            "• My Vault: View, copy, and delete your saved passwords.\n"
            "• Add New: Save a new site credential. Use the 'Generate' button for strong passwords.\n"
            "• Analytics: Visualize your password strength and category distribution.\n"
            "• Export: Backup your data to a CSV file (Handle with care!)."
        )
        y = self.draw_section("2. Core Features", features_text, y)
        
        # --- Security ---
        security_text = (
            "CipherKeep uses a Master Password to derive a unique encryption key.\n"
            "• If you lose your Master Password, your data CANNOT be recovered.\n"
            "• The 'Salt' file in the /data folder is required to decrypt your vault.\n"
            "• Do not share your CSV exports as they are unencrypted."
        )
        y = self.draw_section("3. Security Protocols", security_text, y)

        # --- Troubleshooting ---
        trouble_text = (
            "Q: I forgot my Master Password.\n"
            "A: You must reset the database by deleting the 'data' folder. All data will be lost.\n\n"
            "Q: The charts are empty.\n"
            "A: You need to add at least one password entry to see analytics."
        )
        y = self.draw_section("4. Troubleshooting", trouble_text, y)
        
        # Footer
        self.c.setFont("Helvetica-Oblique", 10)
        self.c.setFillColor(colors.gray)
        self.c.drawString(50, 50, "Generated automatically by CipherKeep v1.0")
        
        self.c.save()
        return os.path.abspath(self.filename)