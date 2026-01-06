"""
Dialog pentru adăugarea datelor suplimentare necesare generării documentelor
"""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime


class AdaugaDateDialog:
    """Dialog pentru completarea informațiilor suplimentare pentru documente"""
    
    def __init__(self, parent, tip_document, firma, sofer, masina=None):
        """
        Args:
            parent: Fereastra părinte
            tip_document: 'foaie_parcurs', 'ordin', 'decont', 'dispozitie'
            firma: Dictionary cu datele firmei
            sofer: Numele șoferului selectat
            masina: Număr înmatriculare mașină (opțional)
        """
        self.parent = parent
        self.tip_document = tip_document
        self.firma = firma
        self.sofer = sofer
        self.masina = masina
        self.rezultat = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(f"Date Suplimentare - {self.get_titlu_document()}")
        self.dialog.geometry("700x600")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.create_widgets()
    
    def get_titlu_document(self):
        """Returnează titlul documentului"""
        titluri = {
            'foaie_parcurs': 'Foaie de Parcurs',
            'ordin': 'Ordin de Deplasare',
            'decont': 'Decont Cheltuieli',
            'dispozitie': 'Dispoziție Plată'
        }
        return titluri.get(self.tip_document, 'Document')
    
    def create_widgets(self):
        """Creează interfața dialogului"""
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Titlu
        ttk.Label(main_frame, text=f"📝 {self.get_titlu_document()}", 
                  font=('Arial', 14, 'bold')).grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        row = 1
        
        # === INFO SELECTATE ===
        info_frame = ttk.LabelFrame(main_frame, text="Informații Selectate", padding="10")
        info_frame.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 15))
        
        ttk.Label(info_frame, text=f"Firmă: {self.firma['DENUMIRE_SOCIETATE']}", 
                  font=('Arial', 9)).pack(anchor=tk.W)
        ttk.Label(info_frame, text=f"Șofer: {self.sofer}", 
                  font=('Arial', 9)).pack(anchor=tk.W)
        if self.masina:
            ttk.Label(info_frame, text=f"Mașină: {self.masina}", 
                      font=('Arial', 9)).pack(anchor=tk.W)
        
        row += 1
        
        # === CÂMPURI COMUNE PENTRU TOATE DOCUMENTELE ===
        row = self.create_common_fields(main_frame, row)
        
        # === BUTOANE ===
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=row, column=0, columnspan=2, pady=(20, 0))
        
        ttk.Button(btn_frame, text="✅ Generează Document", 
                   command=self.salveaza, width=20).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="❌ Anulează", 
                   command=self.dialog.destroy, width=15).pack(side=tk.LEFT, padx=5)
        
        # Configurare grid
        main_frame.columnconfigure(1, weight=1)
        self.dialog.columnconfigure(0, weight=1)
        self.dialog.rowconfigure(0, weight=1)
    
    def create_common_fields(self, parent, start_row):
        """Câmpuri comune pentru toate documentele"""
        row = start_row
        
        # === PERIOADA ===
        ttk.Label(parent, text="📅 Data start (plecare):*").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.data_start = ttk.Entry(parent, width=50)
        self.data_start.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
        self.data_start.insert(0, datetime.now().strftime("%Y-%m-%d"))
        row += 1
        
        ttk.Label(parent, text="🕐 Ora start (plecare):").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.ora_start = ttk.Entry(parent, width=50)
        self.ora_start.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
        self.ora_start.insert(0, "08:00")
        row += 1
        
        ttk.Label(parent, text="📅 Data stop (sosire):*").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.data_stop = ttk.Entry(parent, width=50)
        self.data_stop.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
        self.data_stop.insert(0, datetime.now().strftime("%Y-%m-%d"))
        row += 1
        
        ttk.Label(parent, text="🕐 Ora stop (sosire):").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.ora_stop = ttk.Entry(parent, width=50)
        self.ora_stop.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
        self.ora_stop.insert(0, "18:00")
        row += 1
        
        ttk.Separator(parent, orient='horizontal').grid(row=row, column=0, columnspan=2, pady=15, sticky=(tk.W, tk.E))
        row += 1
        
        # === RUTĂ / TRASEU ===
        ttk.Label(parent, text="🗺️ Rută/Traseu:*").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.traseu = ttk.Entry(parent, width=50)
        self.traseu.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
        self.traseu.insert(0, "București - Constanța - București")
        row += 1
        
        # === KM (doar pentru foaie parcurs) ===
        if self.tip_document == 'foaie_parcurs':
            ttk.Label(parent, text="📏 Km parcurși:").grid(row=row, column=0, sticky=tk.W, pady=5)
            self.km_parcursi = ttk.Entry(parent, width=50)
            self.km_parcursi.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
            self.km_parcursi.insert(0, "0")
            row += 1
        
        # === SCOP / DESCRIERE ===
        ttk.Label(parent, text="📋 Scop/Descriere:*").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.scop = tk.Text(parent, width=50, height=4)
        self.scop.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
        row += 1
        
        ttk.Separator(parent, orient='horizontal').grid(row=row, column=0, columnspan=2, pady=15, sticky=(tk.W, tk.E))
        row += 1
        
        # === SUME (pentru ordin, decont, dispozitie) ===
        if self.tip_document in ['ordin', 'decont', 'dispozitie']:
            ttk.Label(parent, text="💰 Sumă totală (cifre):*").grid(row=row, column=0, sticky=tk.W, pady=5)
            self.suma_cifre = ttk.Entry(parent, width=50)
            self.suma_cifre.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
            self.suma_cifre.insert(0, "0.00")
            row += 1
            
            ttk.Label(parent, text="📝 Sumă totală (litere):*").grid(row=row, column=0, sticky=tk.W, pady=5)
            self.suma_litere = ttk.Entry(parent, width=50)
            self.suma_litere.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
            row += 1
        
        # === CÂMPURI SUPLIMENTARE SPECIFICE ===
        if self.tip_document == 'decont':
            ttk.Label(parent, text="📋 Nr. Ordin de deplasare:").grid(row=row, column=0, sticky=tk.W, pady=5)
            self.nr_ordin = ttk.Entry(parent, width=50)
            self.nr_ordin.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
            row += 1
            
            ttk.Label(parent, text="💳 Metodă plată:").grid(row=row, column=0, sticky=tk.W, pady=5)
            self.metoda_plata = ttk.Combobox(parent, width=47, state='readonly',
                                              values=['Cash', 'Card', 'Transfer'])
            self.metoda_plata.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
            self.metoda_plata.current(0)
            row += 1
        
        # === OBSERVAȚII (pentru foaie parcurs) ===
        if self.tip_document == 'foaie_parcurs':
            ttk.Label(parent, text="📝 Observații:").grid(row=row, column=0, sticky=tk.W, pady=5)
            self.observatii = tk.Text(parent, width=50, height=3)
            self.observatii.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
            row += 1
        
        return row
    
    def salveaza(self):
        """Validare și returnare date"""
        try:
            # Colectare date comune
            data = {
                'DATA_START': self.data_start.get().strip(),
                'DATA_STOP': self.data_stop.get().strip(),
                'ORA_PL': self.ora_start.get().strip(),
                'ORA_SOS': self.ora_stop.get().strip(),
                'TRASEU': self.traseu.get().strip(),
                'SCOP': self.scop.get('1.0', tk.END).strip(),
            }
            
            # Validare câmpuri obligatorii
            if not all([data['DATA_START'], data['DATA_STOP'], data['TRASEU'], data['SCOP']]):
                messagebox.showwarning("Atenție", "Completează toate câmpurile obligatorii!")
                return
            
            # Adaugă câmpuri specifice după tip document
            if self.tip_document == 'foaie_parcurs':
                data.update({
                    'data_plecare': data['DATA_START'],
                    'ora_plecare': data['ORA_PL'],
                    'data_sosire': data['DATA_STOP'],
                    'ora_sosire': data['ORA_SOS'],
                    'ruta': data['TRASEU'],
                    'scop_deplasare': data['SCOP'],
                    'km_parcursi': self.km_parcursi.get().strip() if hasattr(self, 'km_parcursi') else '0',
                    'observatii': self.observatii.get('1.0', tk.END).strip() if hasattr(self, 'observatii') else '',
                })
            
            elif self.tip_document in ['ordin', 'decont', 'dispozitie']:
                data['SUMA_TOTALA_CIFRE'] = self.suma_cifre.get().strip()
                data['suma_totala_litere'] = self.suma_litere.get().strip()
                
                if not data['SUMA_TOTALA_CIFRE']:
                    messagebox.showwarning("Atenție", "Completează suma totală!")
                    return
            
            # Câmpuri specifice decont
            if self.tip_document == 'decont':
                data.update({
                    'NR_ORDIN': self.nr_ordin.get().strip() if hasattr(self, 'nr_ordin') else '',
                    'metoda_plata': self.metoda_plata.get() if hasattr(self, 'metoda_plata') else 'Cash',
                    'descriere_chelt': data['SCOP'],
                    'suma_cheltuiala': data['SUMA_TOTALA_CIFRE'],
                    'nr_crt_chelt': '1',
                    'data_doc': data['DATA_START'],
                    'nr_document': '',
                    'moneda': 'RON',
                })
            
            # Câmpuri specifice dispoziție
            if self.tip_document == 'dispozitie':
                data['data_disp'] = data['DATA_START']
                data['scop_incasare'] = data['SCOP']
            
            self.rezultat = data
            self.dialog.destroy()
            
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la validarea datelor: {str(e)}")
    
