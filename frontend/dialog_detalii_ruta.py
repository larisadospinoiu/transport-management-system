import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import os


def get_firma_connection(id_firma):
    """Conectare la baza de date a firmei specifice"""
    db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), f'firma_{id_firma}.db')
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


class DialogDetaliiRutaWindow:
    """Dialog pentru selectarea detaliilor rutei înainte de a crea foaia de parcurs"""
    def __init__(self, parent, firma, masina_selectata, sofer_selectat):
        self.firma = firma
        self.id_firma = firma['id_firma']
        self.masina_selectata = masina_selectata
        self.sofer_selectat = sofer_selectat
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Detalii Rută - Foaie de Parcurs")
        self.dialog.geometry("600x450")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Frame principal
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Titlu
        ttk.Label(main_frame, text="🗺️ Detalii Rută", 
                  font=('Arial', 14, 'bold')).grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        row = 1
        
        # === ȘOFERI SUPLIMENTARI ===
        ttk.Label(main_frame, text="👥 Șoferi Suplimentari:", 
                  font=('Arial', 11, 'bold')).grid(row=row, column=0, columnspan=2, sticky=tk.W, pady=(0, 10))
        row += 1
        
        # Șofer 2
        ttk.Label(main_frame, text="Șofer 2:*").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.sofer2_combo = ttk.Combobox(main_frame, width=40, state='readonly')
        self.sofer2_combo.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
        row += 1
        
        # Șofer 3
        ttk.Label(main_frame, text="Șofer 3:*").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.sofer3_combo = ttk.Combobox(main_frame, width=40, state='readonly')
        self.sofer3_combo.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
        row += 1
        
        ttk.Separator(main_frame, orient='horizontal').grid(row=row, column=0, columnspan=2, pady=15, sticky=(tk.W, tk.E))
        row += 1
        
        # === DATE ===
        ttk.Label(main_frame, text="📅 Date:", 
                  font=('Arial', 11, 'bold')).grid(row=row, column=0, columnspan=2, sticky=tk.W, pady=(0, 10))
        row += 1
        
        # Data emiterii (plecare)
        ttk.Label(main_frame, text="Data emiterii (plecare):*").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.data_emitere_entry = ttk.Entry(main_frame, width=42)
        self.data_emitere_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
        self.data_emitere_entry.insert(0, "2026-01-05")
        row += 1
        
        # Data sosire
        ttk.Label(main_frame, text="Data sosire:*").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.data_sosire_entry = ttk.Entry(main_frame, width=42)
        self.data_sosire_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
        self.data_sosire_entry.insert(0, "2026-01-05")
        row += 1
        
        ttk.Separator(main_frame, orient='horizontal').grid(row=row, column=0, columnspan=2, pady=15, sticky=(tk.W, tk.E))
        row += 1
        
        # Info
        ttk.Label(main_frame, text="* Câmpuri obligatorii", 
                  font=('Arial', 8, 'italic'), foreground='gray').grid(row=row, column=0, columnspan=2, pady=(0, 10))
        row += 1
        
        # Butoane
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=row, column=0, columnspan=2, pady=(10, 0))
        
        ttk.Button(btn_frame, text="✅ Continuă", 
                   command=self.continua, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="❌ Anulează", 
                   command=self.dialog.destroy, width=15).pack(side=tk.LEFT, padx=5)
        
        # Configurare grid
        main_frame.columnconfigure(1, weight=1)
        self.dialog.columnconfigure(0, weight=1)
        self.dialog.rowconfigure(0, weight=1)
        
        # Încarcă șoferii
        self.incarca_soferi()
    
    def incarca_soferi(self):
        """Încarcă lista de șoferi"""
        try:
            conn = get_firma_connection(self.id_firma)
            cursor = conn.cursor()
            cursor.execute("SELECT nume_prenume FROM SOFERI ORDER BY nume_prenume")
            soferi = cursor.fetchall()
            conn.close()
            
            soferi_list = [s[0] for s in soferi]
            self.sofer2_combo['values'] = soferi_list
            self.sofer3_combo['values'] = soferi_list
            
            # Selectează primul șofer implicit
            if soferi_list:
                self.sofer2_combo.current(0)
                self.sofer3_combo.current(0)
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la încărcarea șoferilor: {e}")
    
    def continua(self):
        """Validează și deschide formularul complet"""
        # Import local pentru a evita circular imports
        from app import FormularFoaieParcursWindow
        
        sofer2 = self.sofer2_combo.get()
        sofer3 = self.sofer3_combo.get()
        data_emitere = self.data_emitere_entry.get().strip()
        data_sosire = self.data_sosire_entry.get().strip()
        
        if not all([sofer2, sofer3, data_emitere, data_sosire]):
            messagebox.showwarning("Atenție", "Te rog completează toate câmpurile obligatorii!")
            return
        
        # Închide dialogul
        self.dialog.destroy()
        
        # Deschide formularul complet cu datele selectate
        FormularFoaieParcursWindow(
            self.dialog.master,
            self.firma,
            self.masina_selectata,
            self.sofer_selectat,
            sofer2,
            sofer3,
            data_emitere,
            data_sosire
        )
