import tkinter as tk
from tkinter import ttk, messagebox

class AdaugaSoferDialog:
    """Dialog pentru adăugarea/editarea unui șofer"""
    def __init__(self, parent, id_firma, sofer_data=None):
        from app import get_firma_connection
        self.get_firma_connection = get_firma_connection
        self.id_firma = id_firma
        self.sofer_data = sofer_data  # Dict cu date pentru editare: {'id_sofer', 'nume_prenume', 'functie'}
        self.result = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Editează șofer" if sofer_data else "Adaugă șofer")
        self.dialog.geometry("500x300")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Frame principal
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Titlu
        title_text = "✏️ Editează șofer" if sofer_data else "👤 Adaugă șofer nou"
        ttk.Label(main_frame, text=title_text, 
                  font=('Arial', 14, 'bold')).grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Nume și prenume
        ttk.Label(main_frame, text="Nume și prenume:*").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.nume_prenume_entry = ttk.Entry(main_frame, width=40)
        self.nume_prenume_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5)
        
        # Funcție
        ttk.Label(main_frame, text="Funcție:*").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.functie_combo = ttk.Combobox(main_frame, width=37,
                                          values=['Șofer', 'Administrator', 'Director', 'Contabil'],
                                          state='normal')
        self.functie_combo.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5)
        self.functie_combo.set('Șofer')
        
        # Dacă editare, populează câmpurile
        if sofer_data:
            self.nume_prenume_entry.insert(0, sofer_data.get('nume_prenume', ''))
            self.functie_combo.set(sofer_data.get('functie', 'Șofer'))
        
        # Info despre câmpurile obligatorii
        ttk.Label(main_frame, text="* Câmpuri obligatorii", 
                  font=('Arial', 8, 'italic'), foreground='gray').grid(row=3, column=0, columnspan=2, pady=(10, 0))
        
        # Butoane
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=(20, 0))
        
        ttk.Button(btn_frame, text="✅ Salvează", 
                   command=self.save, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="❌ Anulează", 
                   command=self.dialog.destroy, width=15).pack(side=tk.LEFT, padx=5)
        
        # Configurare grid
        main_frame.columnconfigure(1, weight=1)
        self.dialog.columnconfigure(0, weight=1)
        self.dialog.rowconfigure(0, weight=1)
        
        # Focus pe primul câmp
        self.nume_prenume_entry.focus()
    
    def save(self):
        """Salvează șoferul în baza de date (INSERT sau UPDATE)"""
        # Validare
        nume_prenume = self.nume_prenume_entry.get().strip()
        functie = self.functie_combo.get().strip()
        
        if not all([nume_prenume, functie]):
            messagebox.showwarning("Atenție", "Te rog completează toate câmpurile obligatorii!")
            return
        
        try:
            conn = self.get_firma_connection(self.id_firma)
            cursor = conn.cursor()
            
            if self.sofer_data:  # Editare
                # Verifică dacă numele nou există la alt șofer
                cursor.execute("SELECT id_sofer FROM SOFERI WHERE nume_prenume = ? AND id_sofer != ?", 
                             (nume_prenume, self.sofer_data['id_sofer']))
                if cursor.fetchone():
                    messagebox.showerror("Eroare", f"Un alt șofer cu numele {nume_prenume} există deja!")
                    conn.close()
                    return
                
                # UPDATE
                cursor.execute('''
                    UPDATE SOFERI 
                    SET nume_prenume = ?, functie = ?
                    WHERE id_sofer = ?
                ''', (nume_prenume, functie, self.sofer_data['id_sofer']))
                
                messagebox.showinfo("Succes", f"Șoferul {nume_prenume} a fost actualizat cu succes!")
            else:  # Adăugare
                # Verifică dacă șoferul există deja
                cursor.execute("SELECT id_sofer FROM SOFERI WHERE nume_prenume = ?", (nume_prenume,))
                if cursor.fetchone():
                    messagebox.showerror("Eroare", f"Șoferul {nume_prenume} există deja!")
                    conn.close()
                    return
                
                # INSERT
                cursor.execute('''
                    INSERT INTO SOFERI (nume_prenume, functie)
                    VALUES (?, ?)
                ''', (nume_prenume, functie))
                
                messagebox.showinfo("Succes", f"Șoferul {nume_prenume} a fost adăugat cu succes!")
            
            conn.commit()
            conn.close()
            
            self.result = True
            self.dialog.destroy()
            
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la salvarea șoferului: {e}")
