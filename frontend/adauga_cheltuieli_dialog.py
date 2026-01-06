import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime


class AdaugaCheltuieliDialog:
    """Dialog pentru adăugarea cheltuielilor la un decont"""
    
    def __init__(self, parent):
        self.cheltuieli = []
        self.rezultat = None
        
        # Creează fereastra dialog
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Adaugă Cheltuieli")
        self.dialog.geometry("900x600")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Frame principal
        main_frame = ttk.Frame(self.dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Titlu
        ttk.Label(main_frame, text="💰 Adăugare Cheltuieli", 
                  font=('Arial', 14, 'bold')).pack(pady=(0, 10))
        
        ttk.Separator(main_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        
        # Frame pentru formular și listă
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # ===== PARTEA STÂNGĂ: Formular =====
        form_frame = ttk.LabelFrame(content_frame, text="Adaugă Cheltuială Nouă", padding=10)
        form_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        # Nr. curent (calculat automat)
        ttk.Label(form_frame, text="Număr curent:", font=('Arial', 9)).grid(row=0, column=0, sticky=tk.W, pady=5, padx=5)
        self.nr_crt_label = ttk.Label(form_frame, text="1", font=('Arial', 9, 'bold'))
        self.nr_crt_label.grid(row=0, column=1, sticky=tk.W, pady=5, padx=5)
        
        # Număr document
        ttk.Label(form_frame, text="Număr document:", font=('Arial', 9)).grid(row=1, column=0, sticky=tk.W, pady=5, padx=5)
        self.nr_document_entry = ttk.Entry(form_frame, width=30, font=('Arial', 9))
        self.nr_document_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5, padx=5)
        
        # Data document
        ttk.Label(form_frame, text="Data document (YYYY-MM-DD):", font=('Arial', 9)).grid(row=2, column=0, sticky=tk.W, pady=5, padx=5)
        self.data_doc_entry = ttk.Entry(form_frame, width=30, font=('Arial', 9))
        self.data_doc_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5, padx=5)
        # Setare dată curentă implicit
        self.data_doc_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
        
        # Descriere cheltuială
        ttk.Label(form_frame, text="Descriere cheltuială:", font=('Arial', 9)).grid(row=3, column=0, sticky=tk.W, pady=5, padx=5)
        self.descriere_text = tk.Text(form_frame, height=4, width=30, font=('Arial', 9))
        self.descriere_text.grid(row=3, column=1, sticky=(tk.W, tk.E), pady=5, padx=5)
        
        # Sumă cheltuială
        ttk.Label(form_frame, text="Sumă cheltuială:", font=('Arial', 9)).grid(row=4, column=0, sticky=tk.W, pady=5, padx=5)
        self.suma_entry = ttk.Entry(form_frame, width=30, font=('Arial', 9))
        self.suma_entry.grid(row=4, column=1, sticky=(tk.W, tk.E), pady=5, padx=5)
        
        # Metodă plată
        ttk.Label(form_frame, text="Metodă plată:", font=('Arial', 9)).grid(row=5, column=0, sticky=tk.W, pady=5, padx=5)
        self.metoda_combo = ttk.Combobox(form_frame, values=['Cash', 'Card', 'Transfer'], 
                                         width=28, font=('Arial', 9), state='readonly')
        self.metoda_combo.set('Cash')
        self.metoda_combo.grid(row=5, column=1, sticky=(tk.W, tk.E), pady=5, padx=5)
        
        # Configurare grid
        form_frame.columnconfigure(1, weight=1)
        
        # Butoane pentru formular
        btn_form_frame = ttk.Frame(form_frame)
        btn_form_frame.grid(row=6, column=0, columnspan=2, pady=15)
        
        ttk.Button(btn_form_frame, text="➕ Adaugă Cheltuială", 
                   command=self.adauga_cheltuiala, width=20).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_form_frame, text="🔄 Resetează", 
                   command=self.reseteaza_formular, width=15).pack(side=tk.LEFT, padx=5)
        
        # ===== PARTEA DREAPTĂ: Lista cheltuielilor =====
        list_frame = ttk.LabelFrame(content_frame, text="Cheltuieli Adăugate", padding=10)
        list_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        # Treeview pentru cheltuieli
        tree_frame = ttk.Frame(list_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Treeview
        self.tree = ttk.Treeview(tree_frame, columns=('nr', 'nr_doc', 'data', 'descriere', 'suma', 'metoda'),
                                 show='headings', height=15, yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.tree.yview)
        
        # Coloane
        self.tree.heading('nr', text='Nr.')
        self.tree.heading('nr_doc', text='Nr. Doc')
        self.tree.heading('data', text='Data')
        self.tree.heading('descriere', text='Descriere')
        self.tree.heading('suma', text='Sumă')
        self.tree.heading('metoda', text='Metodă')
        
        self.tree.column('nr', width=40, anchor=tk.CENTER)
        self.tree.column('nr_doc', width=80, anchor=tk.CENTER)
        self.tree.column('data', width=90, anchor=tk.CENTER)
        self.tree.column('descriere', width=200, anchor=tk.W)
        self.tree.column('suma', width=80, anchor=tk.E)
        self.tree.column('metoda', width=80, anchor=tk.CENTER)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Buton pentru ștergere cheltuială selectată
        btn_delete_frame = ttk.Frame(list_frame)
        btn_delete_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(btn_delete_frame, text="🗑️ Șterge Cheltuială Selectată", 
                   command=self.sterge_cheltuiala).pack(side=tk.LEFT)
        
        # Label total
        self.total_label = ttk.Label(btn_delete_frame, text="Total: 0.00 RON", 
                                     font=('Arial', 10, 'bold'))
        self.total_label.pack(side=tk.RIGHT, padx=10)
        
        ttk.Separator(main_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        
        # Butoane finale
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(btn_frame, text="✅ Finalizează și Generează Decont", 
                   command=self.finalizeaza, width=30).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="❌ Anulează", 
                   command=self.anuleaza, width=15).pack(side=tk.RIGHT, padx=5)
    
    def adauga_cheltuiala(self):
        """Adaugă o cheltuială nouă în listă"""
        # Validare
        nr_document = self.nr_document_entry.get().strip()
        data_doc = self.data_doc_entry.get().strip()
        descriere = self.descriere_text.get("1.0", tk.END).strip()
        suma_str = self.suma_entry.get().strip()
        metoda = self.metoda_combo.get()
        
        if not nr_document:
            messagebox.showwarning("Atenție", "Te rog introdu numărul documentului!")
            return
        
        if not data_doc:
            messagebox.showwarning("Atenție", "Te rog introdu data documentului!")
            return
        
        if not descriere:
            messagebox.showwarning("Atenție", "Te rog introdu descrierea cheltuielii!")
            return
        
        if not suma_str:
            messagebox.showwarning("Atenție", "Te rog introdu suma cheltuielii!")
            return
        
        # Validare sumă
        try:
            suma = float(suma_str)
            if suma <= 0:
                raise ValueError("Suma trebuie să fie pozitivă")
        except ValueError as e:
            messagebox.showerror("Eroare", f"Suma este invalidă: {str(e)}")
            return
        
        # Calculare număr curent
        nr_crt = len(self.cheltuieli) + 1
        
        # Adaugă cheltuială în listă
        cheltuiala = {
            'nr_crt_chelt': nr_crt,
            'nr_document': nr_document,
            'data_doc': data_doc,
            'descriere_chelt': descriere,
            'suma_cheltuiala': suma,
            'metoda_plata': metoda
        }
        
        self.cheltuieli.append(cheltuiala)
        
        # Adaugă în Treeview
        self.tree.insert('', tk.END, values=(
            nr_crt,
            nr_document,
            data_doc,
            descriere[:30] + '...' if len(descriere) > 30 else descriere,
            f"{suma:.2f}",
            metoda
        ))
        
        # Actualizare total
        self.actualizeaza_total()
        
        # Resetează formularul
        self.reseteaza_formular()
        
        # Actualizare număr curent
        self.nr_crt_label.config(text=str(len(self.cheltuieli) + 1))
        
        messagebox.showinfo("Succes", f"Cheltuială #{nr_crt} adăugată cu succes!")
    
    def sterge_cheltuiala(self):
        """Șterge cheltuiala selectată"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Atenție", "Te rog selectează o cheltuială din listă!")
            return
        
        # Confirmă ștergerea
        if not messagebox.askyesno("Confirmare", "Ești sigur că vrei să ștergi cheltuiala selectată?"):
            return
        
        # Obține indexul
        item = selected[0]
        values = self.tree.item(item, 'values')
        nr_crt = int(values[0])
        
        # Șterge din listă
        self.cheltuieli.pop(nr_crt - 1)
        
        # Re-numerotează cheltuielile
        for i, chelt in enumerate(self.cheltuieli, 1):
            chelt['nr_crt_chelt'] = i
        
        # Reîncarcă Treeview
        self.tree.delete(*self.tree.get_children())
        for chelt in self.cheltuieli:
            self.tree.insert('', tk.END, values=(
                chelt['nr_crt_chelt'],
                chelt['nr_document'],
                chelt['data_doc'],
                chelt['descriere_chelt'][:30] + '...' if len(chelt['descriere_chelt']) > 30 else chelt['descriere_chelt'],
                f"{chelt['suma_cheltuiala']:.2f}",
                chelt['metoda_plata']
            ))
        
        # Actualizare total și număr curent
        self.actualizeaza_total()
        self.nr_crt_label.config(text=str(len(self.cheltuieli) + 1))
        
        messagebox.showinfo("Succes", "Cheltuială ștearsă cu succes!")
    
    def reseteaza_formular(self):
        """Resetează câmpurile formularului"""
        self.nr_document_entry.delete(0, tk.END)
        self.data_doc_entry.delete(0, tk.END)
        self.data_doc_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
        self.descriere_text.delete("1.0", tk.END)
        self.suma_entry.delete(0, tk.END)
        self.metoda_combo.set('Cash')
        
        # Focus pe primul câmp
        self.nr_document_entry.focus()
    
    def actualizeaza_total(self):
        """Actualizează totalul cheltuielilor"""
        total = sum(chelt['suma_cheltuiala'] for chelt in self.cheltuieli)
        self.total_label.config(text=f"Total: {total:.2f} RON")
    
    def finalizeaza(self):
        """Finalizează și returnează cheltuielile"""
        if not self.cheltuieli:
            messagebox.showwarning("Atenție", "Te rog adaugă cel puțin o cheltuială!")
            return
        
        # Calculare total
        total = sum(chelt['suma_cheltuiala'] for chelt in self.cheltuieli)
        
        self.rezultat = {
            'cheltuieli': self.cheltuieli,
            'SUMA_TOTALA_CIFRE': str(total)
        }
        
        self.dialog.destroy()
    
    def anuleaza(self):
        """Anulează dialog-ul"""
        if self.cheltuieli:
            if not messagebox.askyesno("Confirmare", 
                                      "Ai cheltuieli neconfirmate. Ești sigur că vrei să anulezi?"):
                return
        
        self.rezultat = None
        self.dialog.destroy()
    
    def wait_for_result(self):
        """Așteaptă ca dialog-ul să fie închis și returnează rezultatul"""
        self.dialog.wait_window()
        return self.rezultat
