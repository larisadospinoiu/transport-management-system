import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime


class DateDeCompletatDialog:
    """Dialog pentru completarea tuturor placeholderelor necesare documentelor"""
    
    def __init__(self, parent, firma):
        self.firma = firma
        self.rezultat = None
        self.placeholder_entries = {}
        
        # Creează fereastra dialog
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Completare Date Document")
        self.dialog.geometry("700x600")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Frame principal
        main_frame = ttk.Frame(self.dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Titlu
        ttk.Label(main_frame, text="📝 Completare Date Document", 
                  font=('Arial', 14, 'bold')).pack(pady=(0, 10))
        
        ttk.Label(main_frame, text="Completează câmpurile necesare pentru generarea documentelor", 
                  font=('Arial', 9)).pack(pady=(0, 10))
        
        ttk.Separator(main_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        
        # Frame cu scrollbar pentru formular
        canvas_frame = ttk.Frame(main_frame)
        canvas_frame.pack(fill=tk.BOTH, expand=True)
        
        # Canvas și scrollbar
        self.canvas = tk.Canvas(canvas_frame, highlightthickness=0)
        scrollbar = ttk.Scrollbar(canvas_frame, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = ttk.Frame(self.canvas)
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        
        # Bind mouse wheel pentru scroll (doar pe canvas)
        self.canvas.bind("<Enter>", lambda e: self.canvas.bind_all("<MouseWheel>", self._on_mousewheel))
        self.canvas.bind("<Leave>", lambda e: self.canvas.unbind_all("<MouseWheel>"))
        
        # Cleanup la închidere
        self.dialog.protocol("WM_DELETE_WINDOW", self.on_close)
        
        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Creare formular
        self.creeaza_formular()
        
        ttk.Separator(main_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        
        # Butoane
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(btn_frame, text="✅ Salvează", 
                   command=self.salveaza, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🔄 Resetează", 
                   command=self.reseteaza, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="❌ Anulează", 
                   command=self.on_close, width=15).pack(side=tk.RIGHT, padx=5)
    
    def _on_mousewheel(self, event):
        """Handler pentru scroll cu mouse wheel"""
        try:
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        except tk.TclError:
            # Canvas-ul a fost distrus
            pass
    
    def on_close(self):
        """Cleanup la închiderea dialogului"""
        try:
            self.canvas.unbind_all("<MouseWheel>")
        except:
            pass
        self.dialog.destroy()
    
    def creeaza_formular(self):
        """Creează formularul cu toate placeholderele"""
        # Placeholdere care sunt deja salvate în baza de date (nu trebuie afișate)
        placeholdere_salvate = {
            'DENUMIRE_SOCIETATE', 'C_F_SOCIETATE', 'R_C_SOCIETATE', 
            'CAPITAL_SOCIETATE', 'ADRESA_SOCIETATE', 'TELEFON_SOCIETATE',
            'nume_prenume', 'functie', 'numar_inmatriculare',
            'JUD_CAR', 'NR_CAR', 'LETTERS_CAR'  # derivate din numar_inmatriculare
        }
        
        # Toate placeholderele necesare pentru documente (40 identificate)
        toate_placeholderele = {
            # Date temporale
            'DATA_START': 'Data start (YYYY-MM-DD)',
            'DATA_STOP': 'Data stop (YYYY-MM-DD)',
            'ORA_PL': 'Ora plecare (HH:MM)',
            'ORA_SOS': 'Ora sosire (HH:MM)',
            # ZIUA_EMI, LUNA_EI, ANUL_EMI, ZIUA_INV, LUNA_INV, ANUL_INV - calculate automat din DATA_START/DATA_STOP
            
            # Traseu și destinație
            'TRASEU': 'Traseu/Rută',
            'LOC_PLEC': 'Loc plecare',
            'LOC_DESTI': 'Loc destinație',
            'SCOP': 'Scop deplasare/Descriere',
            
            # Kilometri și consum
            'KM_PLEC': 'Kilometri plecare',
            'KM_INV': 'Kilometri întoarcere',
            'KM_PARCURSI': 'Kilometri parcurși (total)',
            'CONSUM_LITRI': 'Consum combustibil (litri)',
            
            # Sume financiare
            'SUMA_TOTALA_CIFRE': 'Sumă totală (cifre)',
            'suma_totala_litere': 'Sumă totală (litere)',
            'suma_cheltuiala': 'Sumă cheltuială',
            'AVANS': 'Avans primit',
            'REST_PLATA': 'Rest de plată',
            
            # Documente
            'NR_ORDIN': 'Număr ordin',
            'nr_crt_chelt': 'Număr curent cheltuială',
            'data_doc': 'Data document',
            'nr_document': 'Număr document',
            
            # Descrieri
            'descriere_chelt': 'Descriere cheltuială',
            'scop_deplasare': 'Scop deplasare',
            'scop_incasare': 'Scop încasare',
            'observatii': 'Observații',
            
            # Metoda plată
            'metoda_plata': 'Metodă plată',
            'moneda': 'Monedă',
            
            # Date administrator/manager
            'ADMINISTRATOR': 'Administrator/Manager',
            'data_disp': 'Data dispoziție',
        }
        
        # Filtrează placeholderele care nu sunt salvate
        placeholdere_de_completat = {k: v for k, v in toate_placeholderele.items() 
                                       if k not in placeholdere_salvate}
        
        # Frame pentru formular
        form_frame = ttk.Frame(self.scrollable_frame, padding=10)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        row = 0
        
        # Secțiuni organizate
        sectiuni = [
            ("📅 Date temporale", ['DATA_START', 'DATA_STOP', 'ORA_PL', 'ORA_SOS']),
            ("🗺️ Traseu și destinație", ['TRASEU', 'SCOP']),
            ("📏 Kilometri", ['KM_PLEC', 'KM_INV', 'KM_PARCURSI']),
        ]
        
        for sectiune_nume, campuri in sectiuni:
            # Header secțiune
            ttk.Label(form_frame, text=sectiune_nume, 
                     font=('Arial', 10, 'bold')).grid(row=row, column=0, columnspan=2, 
                                                      sticky=tk.W, pady=(10, 5))
            row += 1
            
            # Câmpuri din secțiune
            for placeholder in campuri:
                if placeholder not in placeholdere_de_completat:
                    continue
                
                descriere = placeholdere_de_completat[placeholder]
                
                # Label
                ttk.Label(form_frame, text=f"{descriere}:", 
                         font=('Arial', 9)).grid(row=row, column=0, sticky=tk.W, pady=3, padx=5)
                
                # Entry sau Text în funcție de tipul câmpului
                if placeholder in ['SCOP', 'descriere_chelt', 'scop_deplasare', 'scop_incasare', 'observatii']:
                    # Text widget pentru câmpuri mai lungi
                    text_widget = tk.Text(form_frame, height=3, width=40, font=('Arial', 9))
                    text_widget.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=3, padx=5)
                    self.placeholder_entries[placeholder] = text_widget
                elif placeholder in ['metoda_plata']:
                    # Combobox pentru metodă plată
                    combo = ttk.Combobox(form_frame, values=['Cash', 'Card', 'Transfer'], 
                                        state='readonly', width=38)
                    combo.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=3, padx=5)
                    combo.current(0)
                    self.placeholder_entries[placeholder] = combo
                elif placeholder in ['moneda']:
                    # Combobox pentru monedă
                    combo = ttk.Combobox(form_frame, values=['RON', 'EUR', 'USD'], 
                                        state='readonly', width=38)
                    combo.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=3, padx=5)
                    combo.current(0)
                    self.placeholder_entries[placeholder] = combo
                else:
                    # Entry normal
                    entry = ttk.Entry(form_frame, width=40, font=('Arial', 9))
                    entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=3, padx=5)
                    
                    # Valori implicite pentru anumite câmpuri
                    if placeholder in ['DATA_START', 'DATA_STOP', 'data_doc', 'data_disp']:
                        entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
                    elif placeholder in ['ORA_PL']:
                        entry.insert(0, "08:00")
                    elif placeholder in ['ORA_SOS']:
                        entry.insert(0, "18:00")
                    elif placeholder in ['KM_PLEC', 'KM_INV', 'KM_PARCURSI', 'CONSUM_LITRI',
                                        'SUMA_TOTALA_CIFRE', 'suma_cheltuiala', 'AVANS', 'REST_PLATA']:
                        entry.insert(0, "0")
                    elif placeholder == 'nr_crt_chelt':
                        entry.insert(0, "1")
                    elif placeholder == 'ADMINISTRATOR':
                        try:
                            entry.insert(0, self.firma['DENUMIRE_SOCIETATE'])
                        except (KeyError, TypeError):
                            entry.insert(0, '')
                    
                    self.placeholder_entries[placeholder] = entry
                
                row += 1
        
        form_frame.columnconfigure(1, weight=1)
    
    def salveaza(self):
        """Colectează și returnează datele din formular"""
        date = {}
        
        for placeholder, widget in self.placeholder_entries.items():
            if isinstance(widget, tk.Text):
                # Text widget
                value = widget.get('1.0', tk.END).strip()
            elif isinstance(widget, ttk.Combobox):
                # Combobox
                value = widget.get()
            else:
                # Entry
                value = widget.get().strip()
            
            date[placeholder] = value
        
        # Validare câmpuri obligatorii de bază
        if not date.get('DATA_START') or not date.get('DATA_STOP'):
            messagebox.showwarning("Atenție", "Completează cel puțin datele de start și stop!")
            return
        
        # Calculează automat câmpurile derivate din DATA_START și DATA_STOP
        try:
            data_start = datetime.strptime(date['DATA_START'], "%Y-%m-%d")
            data_stop = datetime.strptime(date['DATA_STOP'], "%Y-%m-%d")
            
            # Ziua emitere = ziua din DATA_STOP
            date['ZIUA_EMI'] = str(data_stop.day)
            # Luna emitere = luna din DATA_START
            date['LUNA_EI'] = str(data_start.month)
            # Anul emitere = anul din DATA_START
            date['ANUL_EMI'] = str(data_start.year)
            
            # Ziua întoarcere = ziua din DATA_STOP
            date['ZIUA_INV'] = str(data_stop.day)
            # Luna întoarcere = luna din DATA_STOP
            date['LUNA_INV'] = str(data_stop.month)
            # Anul întoarcere = anul din DATA_STOP
            date['ANUL_INV'] = str(data_stop.year)
            
        except ValueError as e:
            messagebox.showerror("Eroare", f"Format dată incorect! Folosește YYYY-MM-DD\n{str(e)}")
            return
        
        self.rezultat = date
        self.on_close()
    
    def reseteaza(self):
        """Resetează toate câmpurile la valorile inițiale"""
        if messagebox.askyesno("Confirmare", "Sigur vrei să resetezi toate câmpurile?"):
            # Șterge toate widget-urile din frame
            for widget in self.scrollable_frame.winfo_children():
                widget.destroy()
            
            # Recreează formularul
            self.placeholder_entries = {}
            self.creeaza_formular()
