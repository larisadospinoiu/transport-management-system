import tkinter as tk
from tkinter import ttk, messagebox

class AdaugaMasinaDialog:
    """Dialog pentru adăugarea/editarea unei mașini"""
    def __init__(self, parent, id_firma, masina_data=None):
        from app import get_firma_connection
        self.get_firma_connection = get_firma_connection
        self.id_firma = id_firma
        self.masina_data = masina_data  # Dict cu date pentru editare
        self.result = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Editează mașină" if masina_data else "Adaugă mașină")
        self.dialog.geometry("500x400")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Frame principal
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Titlu
        title_text = "✏️ Editează mașină" if masina_data else "🚗 Adaugă mașină nouă"
        ttk.Label(main_frame, text=title_text, 
                  font=('Arial', 14, 'bold')).grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Model
        ttk.Label(main_frame, text="Model:*").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.model_entry = ttk.Entry(main_frame, width=40)
        self.model_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5)
        
        # Număr înmatriculare
        ttk.Label(main_frame, text="Nr. înmatriculare:*").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.nr_inmatriculare_entry = ttk.Entry(main_frame, width=40)
        self.nr_inmatriculare_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5)
        
        # Tip combustibil
        ttk.Label(main_frame, text="Tip combustibil:*").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.combustibil_combo = ttk.Combobox(main_frame, width=37, 
                                              values=['Benzină', 'Motorină', 'GPL', 'Hibrid', 'Electric'],
                                              state='readonly')
        self.combustibil_combo.grid(row=3, column=1, sticky=(tk.W, tk.E), pady=5)
        self.combustibil_combo.current(0)
        
        # RCA
        ttk.Label(main_frame, text="RCA valabil până:*").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.rca_entry = ttk.Entry(main_frame, width=40)
        self.rca_entry.grid(row=4, column=1, sticky=(tk.W, tk.E), pady=5)
        self.rca_entry.insert(0, "2025-12-31")
        
        # CASCO
        ttk.Label(main_frame, text="CASCO valabil până:*").grid(row=5, column=0, sticky=tk.W, pady=5)
        self.casco_entry = ttk.Entry(main_frame, width=40)
        self.casco_entry.grid(row=5, column=1, sticky=(tk.W, tk.E), pady=5)
        self.casco_entry.insert(0, "2025-12-31")
        
        # ITP
        ttk.Label(main_frame, text="ITP valabil până:*").grid(row=6, column=0, sticky=tk.W, pady=5)
        self.itp_entry = ttk.Entry(main_frame, width=40)
        self.itp_entry.grid(row=6, column=1, sticky=(tk.W, tk.E), pady=5)
        self.itp_entry.insert(0, "2025-12-31")
        
        # Dacă editare, populează câmpurile
        if masina_data:
            self.model_entry.delete(0, tk.END)
            self.model_entry.insert(0, masina_data.get('model', ''))
            self.nr_inmatriculare_entry.delete(0, tk.END)
            self.nr_inmatriculare_entry.insert(0, masina_data.get('nr_inmatriculare', ''))
            
            combustibil = masina_data.get('combustibil', 'Benzină')
            try:
                idx = ['Benzină', 'Motorină', 'GPL', 'Hibrid', 'Electric'].index(combustibil)
                self.combustibil_combo.current(idx)
            except ValueError:
                self.combustibil_combo.current(0)
            
            self.rca_entry.delete(0, tk.END)
            self.rca_entry.insert(0, masina_data.get('rca', '2025-12-31'))
            self.casco_entry.delete(0, tk.END)
            self.casco_entry.insert(0, masina_data.get('casco', '2025-12-31'))
            self.itp_entry.delete(0, tk.END)
            self.itp_entry.insert(0, masina_data.get('itp', '2025-12-31'))
        
        # Info despre câmpurile obligatorii
        ttk.Label(main_frame, text="* Câmpuri obligatorii", 
                  font=('Arial', 8, 'italic'), foreground='gray').grid(row=7, column=0, columnspan=2, pady=(10, 0))
        
        # Butoane
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=8, column=0, columnspan=2, pady=(20, 0))
        
        ttk.Button(btn_frame, text="✅ Salvează", 
                   command=self.save, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="❌ Anulează", 
                   command=self.dialog.destroy, width=15).pack(side=tk.LEFT, padx=5)
        
        # Configurare grid
        main_frame.columnconfigure(1, weight=1)
        self.dialog.columnconfigure(0, weight=1)
        self.dialog.rowconfigure(0, weight=1)
        
        # Focus pe primul câmp
        self.model_entry.focus()
    
    def save(self):
        """Salvează mașina în baza de date (INSERT sau UPDATE)"""
        # Validare
        model = self.model_entry.get().strip()
        nr_inmatriculare = self.nr_inmatriculare_entry.get().strip().upper()
        combustibil = self.combustibil_combo.get()
        rca = self.rca_entry.get().strip()
        casco = self.casco_entry.get().strip()
        itp = self.itp_entry.get().strip()
        
        if not all([model, nr_inmatriculare, combustibil, rca, casco, itp]):
            messagebox.showwarning("Atenție", "Te rog completează toate câmpurile obligatorii!")
            return
        
        try:
            conn = self.get_firma_connection(self.id_firma)
            cursor = conn.cursor()
            
            if self.masina_data:  # Editare
                # Verifică dacă numărul de înmatriculare există la altă mașină
                cursor.execute("SELECT id_masina FROM MASINI WHERE numar_inmatriculare = ? AND id_masina != ?", 
                             (nr_inmatriculare, self.masina_data['id_masina']))
                if cursor.fetchone():
                    messagebox.showerror("Eroare", f"O altă mașină cu numărul {nr_inmatriculare} există deja!")
                    conn.close()
                    return
                
                # UPDATE
                cursor.execute('''
                    UPDATE MASINI 
                    SET model = ?, numar_inmatriculare = ?, tip_combustibil = ?,
                        RCA = ?, CASCO = ?, ITP = ?
                    WHERE id_masina = ?
                ''', (model, nr_inmatriculare, combustibil, rca, casco, itp, self.masina_data['id_masina']))
                
                messagebox.showinfo("Succes", f"Mașina {model} a fost actualizată cu succes!")
            else:  # Adăugare
                # Verifică dacă numărul de înmatriculare există deja
                cursor.execute("SELECT id_masina FROM MASINI WHERE numar_inmatriculare = ?", (nr_inmatriculare,))
                if cursor.fetchone():
                    messagebox.showerror("Eroare", f"Mașina cu numărul {nr_inmatriculare} există deja!")
                    conn.close()
                    return
                
                # INSERT
                cursor.execute('''
                    INSERT INTO MASINI (model, numar_inmatriculare, tip_combustibil, 
                                       RCA, CASCO, ITP)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (model, nr_inmatriculare, combustibil, rca, casco, itp))
                
                messagebox.showinfo("Succes", f"Mașina {model} a fost adăugată cu succes!")
            
            conn.commit()
            conn.close()
            
            self.result = True
            self.dialog.destroy()
            
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la salvarea mașinii: {e}")
