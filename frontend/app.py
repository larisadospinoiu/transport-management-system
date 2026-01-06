import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import os
import sys
from adauga_masina_dialog import AdaugaMasinaDialog
from adauga_sofer_dialog import AdaugaSoferDialog
from dialog_detalii_ruta import DialogDetaliiRutaWindow
from adauga_date_dialog import AdaugaDateDialog
from date_de_completat_dialog import DateDeCompletatDialog

# Adaugă path-ul către backend pentru a importa serviciul
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))
from document_service import salveaza_foaie_parcurs

# Cale către directorul bazelor de date
DB_DIR = os.path.join('..', 'baza de date')
FIRME_DB_PATH = os.path.join(DB_DIR, 'firme.db')

class ManagementTransportApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Management Transport")
        self.root.geometry("900x600")
        
        # Variabile
        self.firma_selectata = None
        self.masina_selectata = None
        self.sofer_selectat = None
        self.firme_data = []
        self.masini_ids = []
        self.soferi_ids = []
        
        # Creare interfață
        self.create_widgets()
        
        # Încărcare date inițiale
        self.refresh_firme()
    
    def create_widgets(self):
        # === FRAME PRINCIPAL ===
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # === HEADER ===
        header_label = ttk.Label(main_frame, text="🚚 Management Transport", 
                                 font=('Arial', 20, 'bold'))
        header_label.grid(row=0, column=0, columnspan=2, pady=10)
        
        # === FRAME STÂNGA - MENIU ===
        left_frame = ttk.LabelFrame(main_frame, text="Meniu Principal", padding="10")
        left_frame.grid(row=1, column=0, sticky=(tk.N, tk.W, tk.E), padx=(0, 10))
        
        # Secțiune Firmă
        ttk.Label(left_frame, text="🏢 Firma:", font=('Arial', 11, 'bold')).grid(row=0, column=0, pady=5, sticky=tk.W)
        
        # Dropdown pentru firmă
        self.firma_var = tk.StringVar()
        self.firma_combo = ttk.Combobox(left_frame, textvariable=self.firma_var, 
                                        state='readonly', width=30)
        self.firma_combo.grid(row=1, column=0, pady=5)
        self.firma_combo.bind('<<ComboboxSelected>>', self.on_firma_selected)
        
        # Butoane firmă
        btn_adauga_firma = ttk.Button(left_frame, text="➕ Adaugă firmă nouă", 
                                       command=self.show_adauga_firma)
        btn_adauga_firma.grid(row=2, column=0, pady=5, sticky=(tk.W, tk.E))
        
        ttk.Separator(left_frame, orient='horizontal').grid(row=3, column=0, pady=10, sticky=(tk.W, tk.E))
        
        # === FRAME DREAPTA - CONȚINUT ===
        self.right_frame = ttk.LabelFrame(main_frame, text="Informații", padding="10")
        self.right_frame.grid(row=1, column=1, sticky=(tk.N, tk.S, tk.W, tk.E))
        
        # Text de bun venit
        self.info_text = tk.Text(self.right_frame, wrap=tk.WORD, height=20, width=50)
        self.info_text.grid(row=0, column=0, sticky=(tk.N, tk.S, tk.W, tk.E))
        self.info_text.insert('1.0', "👆 Selectează sau adaugă o firmă pentru a continua")
        self.info_text.config(state='disabled')
        
        # Configurare grid weights
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)
        self.right_frame.columnconfigure(0, weight=1)
        self.right_frame.rowconfigure(0, weight=1)
    
    def refresh_firme(self):
        """Reîmprospătează lista de firme"""
        firme = get_firme()
        
        if not firme:
            self.firma_combo['values'] = ['Nu există firme înregistrate']
            self.firma_combo.current(0)
            self.firma_combo.config(state='disabled')
        else:
            firma_list = [f"{f['DENUMIRE_SOCIETATE']} (C.F. {f['C_F_SOCIETATE']})" for f in firme]
            self.firma_combo['values'] = firma_list
            self.firma_combo.config(state='readonly')
            self.firme_data = firme
    
    def refresh_masini(self):
        """Încarcă lista de mașini pentru firma selectată"""
        self.masina_combo['values'] = []
        self.masina_selectata = None
        
        if not self.firma_selectata:
            return
        
        try:
            conn = get_firma_connection(self.firma_selectata['id_firma'])
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id_masina, model, numar_inmatriculare
                FROM MASINI
                ORDER BY model
            """)
            masini = cursor.fetchall()
            conn.close()
            
            if masini:
                valori = [f"{m[1]} - {m[2]}" for m in masini]
                self.masina_combo['values'] = valori
                self.masini_ids = [m[0] for m in masini]
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la încărcarea mașinilor: {e}")
    
    def on_masina_selected(self, event):
        """Handler pentru selectarea unei mașini"""
        if self.masina_combo.current() >= 0:
            self.masina_selectata = self.masini_ids[self.masina_combo.current()]
            self.show_masina_info()
    
    def show_masina_info(self):
        """Afișează informații despre mașina selectată"""
        if not self.masina_selectata:
            return
        
        try:
            conn = get_firma_connection(self.firma_selectata['id_firma'])
            cursor = conn.cursor()
            cursor.execute("""
                SELECT model, numar_inmatriculare, tip_combustibil, 
                       RCA, CASCO, ITP
                FROM MASINI WHERE id_masina = ?
            """, (self.masina_selectata,))
            masina = cursor.fetchone()
            conn.close()
            
            if masina:
                info = f"""═══════════════════════════
🚗 MAȘINĂ SELECTATĂ
═══════════════════════════

Model: {masina[0]}
Nr. Înmatriculare: {masina[1]}
Combustibil: {masina[2]}

RCA valabil până: {masina[3]}
CASCO valabil până: {masina[4]}
ITP valabil până: {masina[5]}
"""
                self.info_text.insert(tk.END, info)
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la afișarea informațiilor: {e}")
    
    def adauga_masina_dialog(self):
        """Deschide dialog pentru adăugarea unei mașini noi"""
        if not self.firma_selectata:
            messagebox.showwarning("Atenție", "Selectează mai întâi o firmă!")
            return
        
        dialog = AdaugaMasinaDialog(self.root, self.firma_selectata['id_firma'])
        self.root.wait_window(dialog.dialog)
        if dialog.result:
            self.refresh_masini()
    
    def refresh_soferi(self):
        """Încarcă lista de șoferi pentru firma selectată"""
        self.sofer_combo['values'] = []
        self.sofer_selectat = None
        
        if not self.firma_selectata:
            return
        
        try:
            conn = get_firma_connection(self.firma_selectata['id_firma'])
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id_sofer, nume_prenume, functie
                FROM SOFERI
                ORDER BY nume_prenume
            """)
            soferi = cursor.fetchall()
            conn.close()
            
            if soferi:
                valori = [f"{s[1]} - {s[2]}" for s in soferi]
                self.sofer_combo['values'] = valori
                self.soferi_ids = [s[0] for s in soferi]
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la încărcarea șoferilor: {e}")
    
    def on_sofer_selected(self, event):
        """Handler pentru selectarea unui șofer"""
        if self.sofer_combo.current() >= 0:
            self.sofer_selectat = self.soferi_ids[self.sofer_combo.current()]
            self.show_sofer_info()
    
    def show_sofer_info(self):
        """Afișează informații despre șoferul selectat"""
        if not self.sofer_selectat:
            return
        
        try:
            conn = get_firma_connection(self.firma_selectata['id_firma'])
            cursor = conn.cursor()
            cursor.execute("""
                SELECT nume_prenume, functie
                FROM SOFERI WHERE id_sofer = ?
            """, (self.sofer_selectat,))
            sofer = cursor.fetchone()
            conn.close()
            
            if sofer:
                info = f"""═══════════════════════════
👤 ȘOFER SELECTAT
═══════════════════════════

Nume și prenume: {sofer[0]}
Funcție: {sofer[1]}
"""
                self.info_text.insert(tk.END, info)
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la afișarea informațiilor: {e}")
    
    def adauga_sofer_dialog(self):
        """Deschide dialog pentru adăugarea unui șofer nou"""
        if not self.firma_selectata:
            messagebox.showwarning("Atenție", "Selectează mai întâi o firmă!")
            return
        
        dialog = AdaugaSoferDialog(self.root, self.firma_selectata['id_firma'])
        self.root.wait_window(dialog.dialog)
        if dialog.result:
            self.refresh_soferi()
    
    def deschide_gestionare_soferi(self):
        """Deschide fereastra de gestionare șoferi"""
        if not self.firma_selectata:
            messagebox.showwarning("Atenție", "Selectează mai întâi o firmă!")
            return
        
        GestionareSoferiWindow(self.root, self.firma_selectata['id_firma'], self.firma_selectata['DENUMIRE_SOCIETATE'])
    
    def on_firma_selected(self, event):
        """Handler pentru selectarea unei firme"""
        if not hasattr(self, 'firme_data'):
            return
        
        selected_index = self.firma_combo.current()
        if selected_index >= 0 and selected_index < len(self.firme_data):
            self.firma_selectata = self.firme_data[selected_index]
            
            # Deschide fereastra de selecție mașină/șofer
            SelectieMasinaAndSoferWindow(self.root, self.firma_selectata)
            
            # Afișează info firma
            self.show_firma_info()
    
    def show_firma_info(self):
        """Afișează informațiile firmei selectate"""
        if not self.firma_selectata:
            return
        
        self.info_text.config(state='normal')
        self.info_text.delete('1.0', tk.END)
        
        firma = self.firma_selectata
        info = f"""✅ Firma selectată: {firma['DENUMIRE_SOCIETATE']}

📋 Detalii societate comercială:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

{firma['DENUMIRE_SOCIETATE']}
C.F. {firma['C_F_SOCIETATE']}
R.C. {firma['R_C_SOCIETATE']}
Capital social {firma['CAPITAL_SOCIETATE']}
{firma['ADRESA_SOCIETATE']}
Tel. {firma['TELEFON_SOCIETATE']}

📁 Baza de date: firma_{firma['id_firma']}.db

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
👆 Selectează o opțiune din meniul lateral pentru a continua
"""
        
        self.info_text.insert('1.0', info)
        
        # Adaugă și informații despre mașină dacă e selectată
        if self.masina_selectata:
            self.show_masina_info()
        
        # Adaugă și informații despre șofer dacă e selectat
        if self.sofer_selectat:
            self.show_sofer_info()
        
        self.info_text.config(state='disabled')
    
    def show_adauga_firma(self):
        """Deschide fereastra pentru adăugare firmă"""
        AdaugaFirmaDialog(self.root, self)
    
    def open_document(self, tip_document):
        """Deschide formularul pentru un tip de document"""
        if not self.firma_selectata:
            messagebox.showwarning("Atenție", "Te rog selectează o firmă mai întâi!")
            return
        
        if tip_document == 'foaie':
            FormularFoaieParcursWindow(self.root, self.firma_selectata)
        else:
            messagebox.showinfo("În dezvoltare", f"Secțiunea pentru {tip_document} va fi implementată în curând!")

class AdaugaFirmaDialog:
    def __init__(self, parent, app):
        self.app = app
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Adaugă societate comercială")
        self.dialog.geometry("600x450")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.create_widgets()
    
    def create_widgets(self):
        # Frame principal
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        ttk.Label(main_frame, text="Date societate", font=('Arial', 12, 'bold')).grid(
            row=0, column=0, columnspan=2, pady=(0, 15))
        
        # Câmpuri
        row = 1
        
        # Denumire
        ttk.Label(main_frame, text="{{DENUMIRE_SOCIETATE}} *:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.denumire_entry = ttk.Entry(main_frame, width=40)
        self.denumire_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5, padx=(5, 0))
        row += 1
        
        # C.F.
        ttk.Label(main_frame, text="C.F. {{C_F_SOCIETATE}} *:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.cf_entry = ttk.Entry(main_frame, width=40)
        self.cf_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5, padx=(5, 0))
        row += 1
        
        # R.C.
        ttk.Label(main_frame, text="R.C. {{R_C_SOCIETATE}}:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.rc_entry = ttk.Entry(main_frame, width=40)
        self.rc_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5, padx=(5, 0))
        row += 1
        
        # Capital
        ttk.Label(main_frame, text="Capital social {{CAPITAL_SOCIETATE}}:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.capital_entry = ttk.Entry(main_frame, width=40)
        self.capital_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5, padx=(5, 0))
        row += 1
        
        # Adresă
        ttk.Label(main_frame, text="{{ADRESA_SOCIETATE}}:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.adresa_text = tk.Text(main_frame, width=40, height=3)
        self.adresa_text.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5, padx=(5, 0))
        row += 1
        
        # Telefon
        ttk.Label(main_frame, text="Tel. {{TELEFON_SOCIETATE}}:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.telefon_entry = ttk.Entry(main_frame, width=40)
        self.telefon_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5, padx=(5, 0))
        row += 1
        
        # Butoane
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=row, column=0, columnspan=2, pady=20)
        
        ttk.Button(btn_frame, text="💾 Salvează societatea", command=self.save_firma).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="❌ Anulează", command=self.dialog.destroy).pack(side=tk.LEFT, padx=5)
        
        # Grid configuration
        main_frame.columnconfigure(1, weight=1)
    
    def save_firma(self):
        """Salvează firma nouă"""
        denumire = self.denumire_entry.get().strip()
        cf = self.cf_entry.get().strip()
        rc = self.rc_entry.get().strip()
        capital = self.capital_entry.get().strip()
        adresa = self.adresa_text.get('1.0', tk.END).strip()
        telefon = self.telefon_entry.get().strip()
        
        if not denumire or not cf:
            messagebox.showerror("Eroare", "Denumirea societății și codul fiscal sunt obligatorii!")
            return
        
        try:
            id_firma = adauga_firma(denumire, cf, rc, capital, adresa, telefon)
            messagebox.showinfo("Succes", 
                f"✅ Societatea '{denumire}' a fost adăugată cu succes!\n"
                f"📁 Baza de date creată: firma_{id_firma}.db")
            self.app.refresh_firme()
            self.dialog.destroy()
        except Exception as e:
            messagebox.showerror("Eroare", f"A apărut o eroare: {str(e)}")

class GestionareMasiniWindow:
    """Fereastră pentru gestionarea mașinilor"""
    def __init__(self, parent, id_firma, denumire_firma):
        self.id_firma = id_firma
        self.denumire_firma = denumire_firma
        
        self.window = tk.Toplevel(parent)
        self.window.title(f"Gestionare Mașini - {denumire_firma}")
        self.window.transient(parent)
        
        # Frame principal
        main_frame = ttk.Frame(self.window, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Titlu
        ttk.Label(main_frame, text=f"🚗 Mașini - {denumire_firma}", 
                  font=('Arial', 12, 'bold')).grid(row=0, column=0, columnspan=2, pady=(0, 2))
        
        # Frame pentru butoane
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=1, column=0, columnspan=2, pady=(0, 10), sticky=(tk.W, tk.E))
        
        ttk.Button(btn_frame, text="➕ Adaugă mașină nouă", 
                   command=self.adauga_masina).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🔄 Reîmprospătează", 
                   command=self.refresh_lista).pack(side=tk.LEFT, padx=5)
        
        # Treeview pentru lista mașinilor
        columns = ('id', 'model', 'nr_inmatriculare', 'combustibil', 'rca', 'casco', 'itp')
        self.tree = ttk.Treeview(main_frame, columns=columns, show='headings', height=12)
        
        self.tree.heading('id', text='ID')
        self.tree.heading('model', text='Model')
        self.tree.heading('nr_inmatriculare', text='Nr. Înmatriculare')
        self.tree.heading('combustibil', text='Combustibil')
        self.tree.heading('rca', text='RCA')
        self.tree.heading('casco', text='CASCO')
        self.tree.heading('itp', text='ITP')
        
        self.tree.column('id', width=40)
        self.tree.column('model', width=150)
        self.tree.column('nr_inmatriculare', width=120)
        self.tree.column('combustibil', width=80)
        self.tree.column('rca', width=80)
        self.tree.column('casco', width=80)
        self.tree.column('itp', width=80)
        
        self.tree.grid(row=2, column=0, columnspan=2, sticky=(tk.N, tk.S, tk.W, tk.E))
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar.grid(row=2, column=2, sticky=(tk.N, tk.S))
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Butoane acțiuni
        action_frame = ttk.Frame(main_frame)
        action_frame.grid(row=3, column=0, columnspan=2, pady=(10, 0))
        
        ttk.Button(action_frame, text="✏️ Editează mașina selectată", 
                   command=self.editeaza_masina).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="🗑️ Șterge mașina selectată", 
                   command=self.sterge_masina).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="❌ Închide", 
                   command=self.window.destroy).pack(side=tk.LEFT, padx=5)
        
        # Configurare grid
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
        self.window.columnconfigure(0, weight=1)
        self.window.rowconfigure(0, weight=1)
        
        # Încarcă lista inițială
        self.refresh_lista()
        
        # Auto-dimensionare după încărcarea datelor
        self.window.update_idletasks()
        width = self.tree.winfo_reqwidth() + 100
        height = self.tree.winfo_reqheight() + 200
        self.window.geometry(f"{min(width, 700)}x{min(height, 500)}")
    
    def refresh_lista(self):
        """Reîmprospătează lista de mașini"""
        # Șterge toate înregistrările existente
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        try:
            conn = get_firma_connection(self.id_firma)
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id_masina, model, numar_inmatriculare, tip_combustibil, 
                       RCA, CASCO, ITP
                FROM MASINI
                ORDER BY model
            """)
            masini = cursor.fetchall()
            conn.close()
            
            for masina in masini:
                self.tree.insert('', tk.END, values=(
                    masina[0], masina[1], masina[2], masina[3], 
                    masina[4] or '', masina[5] or '', masina[6] or ''
                ))
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la încărcarea mașinilor: {e}")
    
    def adauga_masina(self):
        """Deschide dialog pentru adăugarea unei mașini noi"""
        dialog = AdaugaMasinaDialog(self.window, self.id_firma)
        self.window.wait_window(dialog.dialog)
        if dialog.result:
            self.refresh_lista()
    
    def editeaza_masina(self):
        """Editează mașina selectată"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Atenție", "Te rog selectează o mașină!")
            return
        
        item = self.tree.item(selected[0])
        masina_data = {
            'id_masina': item['values'][0],
            'model': item['values'][1],
            'nr_inmatriculare': item['values'][2],
            'combustibil': item['values'][3],
            'rca': item['values'][4],
            'casco': item['values'][5],
            'itp': item['values'][6]
        }
        
        dialog = AdaugaMasinaDialog(self.window, self.id_firma, masina_data)
        self.window.wait_window(dialog.dialog)
        if dialog.result:
            self.refresh_lista()
    
    def sterge_masina(self):
        """Șterge mașina selectată"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Atenție", "Te rog selectează o mașină!")
            return
        
        item = self.tree.item(selected[0])
        id_masina = item['values'][0]
        model = item['values'][1]
        nr_inmatriculare = item['values'][2]
        
        confirmare = messagebox.askyesno("Confirmare", 
                                         f"Ești sigur că vrei să ștergi mașina '{model} - {nr_inmatriculare}'?")
        if confirmare:
            try:
                conn = get_firma_connection(self.id_firma)
                cursor = conn.cursor()
                cursor.execute("DELETE FROM MASINI WHERE id_masina = ?", (id_masina,))
                conn.commit()
                conn.close()
                
                messagebox.showinfo("Succes", f"Mașina '{model} - {nr_inmatriculare}' a fost ștearsă!")
                self.refresh_lista()
            except Exception as e:
                messagebox.showerror("Eroare", f"Eroare la ștergerea mașinii: {e}")


class GestionareSoferiWindow:
    """Fereastră pentru gestionarea șoferilor"""
    def __init__(self, parent, id_firma, denumire_firma):
        self.id_firma = id_firma
        self.denumire_firma = denumire_firma
        
        self.window = tk.Toplevel(parent)
        self.window.title(f"Gestionare Șoferi - {denumire_firma}")
        self.window.geometry("800x500")
        self.window.transient(parent)
        
        # Frame principal
        main_frame = ttk.Frame(self.window, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Titlu
        ttk.Label(main_frame, text=f"👥 Șoferi - {denumire_firma}", 
                  font=('Arial', 14, 'bold')).grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Frame pentru butoane
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=1, column=0, columnspan=2, pady=(0, 10), sticky=(tk.W, tk.E))
        
        ttk.Button(btn_frame, text="➕ Adaugă șofer nou", 
                   command=self.adauga_sofer).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🔄 Reîmprospătează", 
                   command=self.refresh_lista).pack(side=tk.LEFT, padx=5)
        
        # Treeview pentru lista șoferilor
        columns = ('id', 'nume_prenume', 'functie')
        self.tree = ttk.Treeview(main_frame, columns=columns, show='headings', height=15)
        
        self.tree.heading('id', text='ID')
        self.tree.heading('nume_prenume', text='Nume și Prenume')
        self.tree.heading('functie', text='Funcție')
        
        self.tree.column('id', width=50)
        self.tree.column('nume_prenume', width=300)
        self.tree.column('functie', width=200)
        
        self.tree.grid(row=2, column=0, columnspan=2, sticky=(tk.N, tk.S, tk.W, tk.E))
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar.grid(row=2, column=2, sticky=(tk.N, tk.S))
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Butoane acțiuni
        action_frame = ttk.Frame(main_frame)
        action_frame.grid(row=3, column=0, columnspan=2, pady=(10, 0))
        
        ttk.Button(action_frame, text="✏️ Editează șoferul selectat", 
                   command=self.editeaza_sofer).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="🗑️ Șterge șoferul selectat", 
                   command=self.sterge_sofer).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="❌ Închide", 
                   command=self.window.destroy).pack(side=tk.LEFT, padx=5)
        
        # Configurare grid
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
        self.window.columnconfigure(0, weight=1)
        self.window.rowconfigure(0, weight=1)
        
        # Încarcă lista inițială
        self.refresh_lista()
    
    def refresh_lista(self):
        """Reîmprospătează lista de șoferi"""
        # Șterge toate înregistrările existente
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        try:
            conn = get_firma_connection(self.id_firma)
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id_sofer, nume_prenume, functie
                FROM SOFERI
                ORDER BY nume_prenume
            """)
            soferi = cursor.fetchall()
            conn.close()
            
            for sofer in soferi:
                self.tree.insert('', tk.END, values=(sofer[0], sofer[1], sofer[2]))
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la încărcarea șoferilor: {e}")
    
    def adauga_sofer(self):
        """Deschide dialog pentru adăugarea unui șofer nou"""
        dialog = AdaugaSoferDialog(self.window, self.id_firma)
        self.window.wait_window(dialog.dialog)
        if dialog.result:
            self.refresh_lista()
    
    def editeaza_sofer(self):
        """Editează șoferul selectat"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Atenție", "Te rog selectează un șofer!")
            return
        
        item = self.tree.item(selected[0])
        sofer_data = {
            'id_sofer': item['values'][0],
            'nume_prenume': item['values'][1],
            'functie': item['values'][2]
        }
        
        dialog = AdaugaSoferDialog(self.window, self.id_firma, sofer_data)
        self.window.wait_window(dialog.dialog)
        if dialog.result:
            self.refresh_lista()
    
    def sterge_sofer(self):
        """Șterge șoferul selectat"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Atenție", "Te rog selectează un șofer!")
            return
        
        item = self.tree.item(selected[0])
        id_sofer = item['values'][0]
        nume_prenume = item['values'][1]
        
        confirmare = messagebox.askyesno("Confirmare", 
                                         f"Ești sigur că vrei să ștergi șoferul '{nume_prenume}'?")
        if confirmare:
            try:
                conn = get_firma_connection(self.id_firma)
                cursor = conn.cursor()
                cursor.execute("DELETE FROM SOFERI WHERE id_sofer = ?", (id_sofer,))
                conn.commit()
                conn.close()
                
                messagebox.showinfo("Succes", f"Șoferul '{nume_prenume}' a fost șters!")
                self.refresh_lista()
            except Exception as e:
                messagebox.showerror("Eroare", f"Eroare la ștergerea șoferului: {e}")

class SelectieMasinaAndSoferWindow:
    """Fereastră pentru selectarea mașinii și șoferului"""
    def __init__(self, parent, firma):
        self.firma = firma
        self.id_firma = firma['id_firma']
        self.masina_selectata = None
        self.sofer_selectat = None
        self.sofer2_selectat = None
        self.sofer3_selectat = None
        self.masini_ids = []
        self.soferi_ids = []
        self.date_completate = None  # Datele din formular
        
        self.window = tk.Toplevel(parent)
        self.window.title(f"Selectare Mașină și Șofer - {firma['DENUMIRE_SOCIETATE']}")
        # Fără geometry hardcodat - va fi setat automat după creare
        self.window.transient(parent)
        
        # Frame principal
        main_frame = ttk.Frame(self.window, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Titlu
        ttk.Label(main_frame, text=f"🚗 Selectare Mașină și Șofer", 
                  font=('Arial', 14, 'bold')).grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Firmă selectată
        ttk.Label(main_frame, text=f"Firmă: {firma['DENUMIRE_SOCIETATE']}", 
                  font=('Arial', 10)).grid(row=1, column=0, columnspan=2, pady=(0, 10))
        
        # === SECȚIUNE MAȘINĂ ===
        ttk.Label(main_frame, text="🚗 Mașină:", font=('Arial', 11, 'bold')).grid(row=2, column=0, sticky=tk.W, pady=2)
        
        self.masina_var = tk.StringVar()
        self.masina_combo = ttk.Combobox(main_frame, textvariable=self.masina_var, 
                                         state='readonly', width=40)
        self.masina_combo.grid(row=3, column=0, pady=2, sticky=(tk.W, tk.E))
        self.masina_combo.bind('<<ComboboxSelected>>', self.on_masina_selected)
        
        btn_frame_masina = ttk.Frame(main_frame)
        btn_frame_masina.grid(row=4, column=0, pady=2, sticky=(tk.W, tk.E))
        
        ttk.Button(btn_frame_masina, text="➕ Adaugă mașină", 
                   command=self.adauga_masina).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame_masina, text="👥 Gestionează mașini", 
                   command=self.gestionare_masini).pack(side=tk.LEFT, padx=5)
        
        ttk.Separator(main_frame, orient='horizontal').grid(row=5, column=0, pady=10, sticky=(tk.W, tk.E))
        
        # === SECȚIUNE ȘOFERI (1-3) ===
        ttk.Label(main_frame, text="👤 Șoferi:", font=('Arial', 11, 'bold')).grid(row=6, column=0, sticky=tk.W, pady=5)
        
        # Șofer 1 (obligatoriu)
        ttk.Label(main_frame, text="Șofer 1 (principal):*", font=('Arial', 9)).grid(row=7, column=0, sticky=tk.W, pady=2, padx=(10, 0))
        self.sofer_var = tk.StringVar()
        self.sofer_combo = ttk.Combobox(main_frame, textvariable=self.sofer_var, 
                                        state='readonly', width=40)
        self.sofer_combo.grid(row=8, column=0, pady=2, sticky=(tk.W, tk.E))
        self.sofer_combo.bind('<<ComboboxSelected>>', self.on_sofer_selected)
        
        # Șofer 2 (opțional)
        ttk.Label(main_frame, text="Șofer 2 (opțional):", font=('Arial', 9)).grid(row=9, column=0, sticky=tk.W, pady=2, padx=(10, 0))
        self.sofer2_var = tk.StringVar()
        self.sofer2_combo = ttk.Combobox(main_frame, textvariable=self.sofer2_var, 
                                         state='readonly', width=40)
        self.sofer2_combo.grid(row=10, column=0, pady=2, sticky=(tk.W, tk.E))
        self.sofer2_combo.bind('<<ComboboxSelected>>', self.on_sofer2_selected)
        
        # Șofer 3 (opțional)
        ttk.Label(main_frame, text="Șofer 3 (opțional):", font=('Arial', 9)).grid(row=11, column=0, sticky=tk.W, pady=2, padx=(10, 0))
        self.sofer3_var = tk.StringVar()
        self.sofer3_combo = ttk.Combobox(main_frame, textvariable=self.sofer3_var, 
                                         state='readonly', width=40)
        self.sofer3_combo.grid(row=12, column=0, pady=2, sticky=(tk.W, tk.E))
        self.sofer3_combo.bind('<<ComboboxSelected>>', self.on_sofer3_selected)
        
        btn_frame_sofer = ttk.Frame(main_frame)
        btn_frame_sofer.grid(row=13, column=0, pady=5, sticky=(tk.W, tk.E))
        
        ttk.Button(btn_frame_sofer, text="➕ Adaugă șofer", 
                   command=self.adauga_sofer).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame_sofer, text="👥 Gestionează șoferi", 
                   command=self.gestionare_soferi).pack(side=tk.LEFT, padx=5)
        
        ttk.Separator(main_frame, orient='horizontal').grid(row=14, column=0, pady=15, sticky=(tk.W, tk.E))
        
        # Buton pentru completare date
        ttk.Button(main_frame, text="📝 Completează date document", 
                   command=self.deschide_formular_date).grid(row=15, column=0, pady=5, sticky=(tk.W, tk.E))
        
        ttk.Separator(main_frame, orient='horizontal').grid(row=16, column=0, pady=15, sticky=(tk.W, tk.E))
                
        # === SECȚIUNE DOCUMENTE ===
        ttk.Label(main_frame, text="📋 Documente:", font=('Arial', 11, 'bold')).grid(row=17, column=0, sticky=tk.W, pady=5)
        
        doc_frame = ttk.Frame(main_frame)
        doc_frame.grid(row=18, column=0, pady=5, sticky=(tk.W, tk.E))
        
        ttk.Button(doc_frame, text="� Foaie de parcurs", 
                   command=lambda: self.open_document('foaie')).pack(side=tk.LEFT, padx=5)
        ttk.Button(doc_frame, text="📄 Ordin de deplasare", 
                   command=lambda: self.open_document('ordin')).pack(side=tk.LEFT, padx=5)
        ttk.Button(doc_frame, text="💰 Decont cheltuieli", 
                   command=lambda: self.open_document('decont')).pack(side=tk.LEFT, padx=5)
        ttk.Button(doc_frame, text="💳 Dispoziție plată", 
                   command=lambda: self.open_document('dispozitie')).pack(side=tk.LEFT, padx=5)
        
        ttk.Separator(main_frame, orient='horizontal').grid(row=19, column=0, pady=15, sticky=(tk.W, tk.E))

        # === INFORMAȚII ===
        ttk.Label(main_frame, text="ℹ️ Informații:", font=('Arial', 11, 'bold')).grid(row=2, column=1, sticky=tk.W, padx=(20, 0))
        
        self.info_text = tk.Text(main_frame, wrap=tk.WORD, height=20, width=40)
        self.info_text.grid(row=3, column=1, rowspan=10, sticky=(tk.N, tk.S, tk.W, tk.E), padx=(20, 0))
        self.info_text.insert('1.0', "👆 Selectează o mașină și un șofer pentru a continua")
        self.info_text.config(state='disabled')
        
        # === BUTOANE ACȚIUNI ===
        action_frame = ttk.Frame(main_frame)
        action_frame.grid(row=20, column=0, columnspan=2, pady=(20, 0))
        
        ttk.Button(action_frame, text="❌ Închide", 
                   command=self.window.destroy, width=15).pack(side=tk.LEFT, padx=5)
        
        # Configurare grid
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(3, weight=1)
        self.window.columnconfigure(0, weight=1)
        self.window.rowconfigure(0, weight=1)
        
        # Încarcă datele
        self.refresh_masini()
        self.refresh_soferi()
        
        # Auto-fit fereastra după creare
        self.window.update_idletasks()
        # Setează dimensiune minimă și optimă
        min_width = 1000
        min_height = 750
        self.window.minsize(min_width, min_height)
        # Centrează fereastra pe ecran
        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()
        x = (screen_width - min_width) // 2
        y = (screen_height - min_height) // 2
        self.window.geometry(f"{min_width}x{min_height}+{x}+{y}")
    
    def refresh_masini(self):
        """Încarcă lista de mașini"""
        self.masina_combo['values'] = []
        self.masina_selectata = None
        
        try:
            conn = get_firma_connection(self.id_firma)
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id_masina, model, numar_inmatriculare
                FROM MASINI
                ORDER BY model
            """)
            masini = cursor.fetchall()
            conn.close()
            
            if masini:
                valori = [f"{m[1]} - {m[2]}" for m in masini]
                self.masina_combo['values'] = valori
                self.masini_ids = [m[0] for m in masini]
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la încărcarea mașinilor: {e}")
    
    def refresh_soferi(self):
        """Încarcă lista de șoferi pentru toate cele 3 combobox-uri"""
        self.sofer_combo['values'] = []
        self.sofer2_combo['values'] = []
        self.sofer3_combo['values'] = []
        self.sofer_selectat = None
        self.sofer2_selectat = None
        self.sofer3_selectat = None
        
        try:
            conn = get_firma_connection(self.id_firma)
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id_sofer, nume_prenume, functie
                FROM SOFERI
                ORDER BY nume_prenume
            """)
            soferi = cursor.fetchall()
            conn.close()
            
            if soferi:
                valori = [f"{s[1]} - {s[2]}" for s in soferi]
                self.sofer_combo['values'] = valori
                self.sofer2_combo['values'] = [''] + valori  # Adaugă opțiune goală pentru șofer 2
                self.sofer3_combo['values'] = [''] + valori  # Adaugă opțiune goală pentru șofer 3
                self.soferi_ids = [s[0] for s in soferi]
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la încărcarea șoferilor: {e}")
    
    def on_masina_selected(self, event):
        """Handler pentru selectarea unei mașini"""
        if self.masina_combo.current() >= 0:
            self.masina_selectata = self.masini_ids[self.masina_combo.current()]
            self.afiseaza_info()
    
    def on_sofer_selected(self, event):
        """Handler pentru selectarea șoferului principal"""
        if self.sofer_combo.current() >= 0:
            self.sofer_selectat = self.soferi_ids[self.sofer_combo.current()]
            self.afiseaza_info()
    
    def on_sofer2_selected(self, event):
        """Handler pentru selectarea șoferului 2"""
        idx = self.sofer2_combo.current()
        if idx > 0:  # Index 0 este opțiunea goală
            self.sofer2_selectat = self.soferi_ids[idx - 1]
        else:
            self.sofer2_selectat = None
        self.afiseaza_info()
    
    def on_sofer3_selected(self, event):
        """Handler pentru selectarea șoferului 3"""
        idx = self.sofer3_combo.current()
        if idx > 0:  # Index 0 este opțiunea goală
            self.sofer3_selectat = self.soferi_ids[idx - 1]
        else:
            self.sofer3_selectat = None
        self.afiseaza_info()
    
    def afiseaza_info(self):
        """Afișează informații despre selecțiile curente"""
        self.info_text.config(state='normal')
        self.info_text.delete('1.0', tk.END)
        
        info = f"""✅ SELECȚII CURENTE
═══════════════════════════

"""
        
        # Mașină
        if self.masina_selectata:
            try:
                conn = get_firma_connection(self.id_firma)
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT model, numar_inmatriculare, tip_combustibil
                    FROM MASINI WHERE id_masina = ?
                """, (self.masina_selectata,))
                masina = cursor.fetchone()
                
                if masina:
                    info += f"""🚗 MAȘINĂ:
Model: {masina[0]}
Nr. Înmatriculare: {masina[1]}
Combustibil: {masina[2]}

"""
            except Exception as e:
                pass
        else:
            info += "🚗 Mașină: Nu este selectată\n\n"
        
        # Șoferi
        conn = get_firma_connection(self.id_firma)
        cursor = conn.cursor()
        
        # Șofer 1 (principal)
        if self.sofer_selectat:
            try:
                cursor.execute("""
                    SELECT nume_prenume, functie
                    FROM SOFERI WHERE id_sofer = ?
                """, (self.sofer_selectat,))
                sofer = cursor.fetchone()
                
                if sofer:
                    info += f"""👤 ȘOFER 1 (Principal):
Nume: {sofer[0]}
Funcție: {sofer[1]}

"""
            except Exception as e:
                pass
        else:
            info += "👤 Șofer 1: Nu este selectat\n\n"
        
        # Șofer 2 (opțional)
        if self.sofer2_selectat:
            try:
                cursor.execute("""
                    SELECT nume_prenume, functie
                    FROM SOFERI WHERE id_sofer = ?
                """, (self.sofer2_selectat,))
                sofer2 = cursor.fetchone()
                
                if sofer2:
                    info += f"""👤 ȘOFER 2:
Nume: {sofer2[0]}
Funcție: {sofer2[1]}

"""
            except Exception as e:
                pass
        
        # Șofer 3 (opțional)
        if self.sofer3_selectat:
            try:
                cursor.execute("""
                    SELECT nume_prenume, functie
                    FROM SOFERI WHERE id_sofer = ?
                """, (self.sofer3_selectat,))
                sofer3 = cursor.fetchone()
                
                if sofer3:
                    info += f"""👤 ȘOFER 3:
Nume: {sofer3[0]}
Funcție: {sofer3[1]}

"""
            except Exception as e:
                pass
        
        conn.close()
        
        if self.masina_selectata and self.sofer_selectat:
            info += "\n💡 Apasă pe 'Completează date document'\npentru a deschide formularul!"
        
        self.info_text.insert('1.0', info)
        self.info_text.config(state='disabled')
    
    def deschide_formular_date(self):
        """Deschide dialogul pentru completarea datelor"""
        if not self.masina_selectata or not self.sofer_selectat:
            messagebox.showwarning("Atenție", "Selectează mai întâi o mașină și un șofer!")
            return
        
        dialog = DateDeCompletatDialog(self.window, self.firma)
        self.window.wait_window(dialog.dialog)
        
        if dialog.rezultat:
            self.date_completate = dialog.rezultat
            messagebox.showinfo("Succes", "Datele au fost completate!\nAcum poți genera documentele.")

    
    def adauga_masina(self):
        """Adaugă o mașină nouă"""
        dialog = AdaugaMasinaDialog(self.window, self.id_firma)
        self.window.wait_window(dialog.dialog)
        if dialog.result:
            self.refresh_masini()
    
    def adauga_sofer(self):
        """Adaugă un șofer nou"""
        dialog = AdaugaSoferDialog(self.window, self.id_firma)
        self.window.wait_window(dialog.dialog)
        if dialog.result:
            self.refresh_soferi()
    
    def gestionare_masini(self):
        """Deschide fereastra de gestionare mașini"""
        GestionareMasiniWindow(self.window, self.id_firma, self.firma['DENUMIRE_SOCIETATE'])
    
    def gestionare_soferi(self):
        """Deschide fereastra de gestionare șoferi"""
        GestionareSoferiWindow(self.window, self.id_firma, self.firma['DENUMIRE_SOCIETATE'])
    
    def open_document(self, tip_document):
        """Generează documentul cu datele din formular"""
        # Validare: verifică dacă sunt selectate firma, mașină și șofer
        if not self.masina_selectata or not self.sofer_selectat:
            messagebox.showwarning("Atenție", "Te rog selectează mai întâi o mașină și un șofer!")
            return
        
        # Verifică dacă au fost completate datele
        if not self.date_completate:
            messagebox.showwarning("Atenție", "Te rog completează mai întâi datele documentului!\nApasă pe butonul 'Completează date document'.")
            return
        
        # Mapare tip document
        tip_mapping = {
            'foaie': 'foaie_parcurs',
            'ordin': 'ordin',
            'decont': 'decont',
            'dispozitie': 'dispozitie'
        }
        
        tip_doc = tip_mapping.get(tip_document)
        if not tip_doc:
            messagebox.showinfo("În dezvoltare", f"Secțiunea pentru {tip_document} va fi implementată în curând!")
            return
        
        # Obține numele șoferului și mașinii din ID
        try:
            conn = get_firma_connection(self.id_firma)
            cursor = conn.cursor()
            
            # Șoferul principal (obligatoriu)
            cursor.execute("SELECT nume_prenume, functie FROM SOFERI WHERE id_sofer=?", (self.sofer_selectat,))
            sofer_row = cursor.fetchone()
            
            # Șofer 2 (opțional)
            nume_sofer2 = ""
            if self.sofer2_selectat:
                cursor.execute("SELECT nume_prenume FROM SOFERI WHERE id_sofer=?", (self.sofer2_selectat,))
                sofer2_row = cursor.fetchone()
                if sofer2_row:
                    nume_sofer2 = sofer2_row[0]
            
            # Șofer 3 (opțional)
            nume_sofer3 = ""
            if self.sofer3_selectat:
                cursor.execute("SELECT nume_prenume FROM SOFERI WHERE id_sofer=?", (self.sofer3_selectat,))
                sofer3_row = cursor.fetchone()
                if sofer3_row:
                    nume_sofer3 = sofer3_row[0]
            
            cursor.execute("SELECT numar_inmatriculare FROM MASINI WHERE id_masina=?", (self.masina_selectata,))
            masina_row = cursor.fetchone()
            conn.close()
            
            if not sofer_row or not masina_row:
                messagebox.showerror("Eroare", "Nu s-au putut încărca datele șoferului sau mașinii!")
                return
            
            nume_sofer = sofer_row[0]
            functie_sofer = sofer_row[1] if len(sofer_row) > 1 else 'Șofer'
            numar_inmatriculare = masina_row[0]
            
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la încărcarea datelor: {str(e)}")
            return
        
        # Generează documentul cu datele completate
        self.genereaza_document(tip_doc, self.date_completate, nume_sofer, functie_sofer, numar_inmatriculare, nume_sofer2, nume_sofer3)
    
    def genereaza_document(self, tip_document, date_suplimentare, nume_sofer, functie_sofer, numar_inmatriculare, nume_sofer2="", nume_sofer3=""):
        """Generează documentul cu datele colectate"""
        try:
            # Construiește JSON-ul complet
            data_json = {
                'id_firma': self.id_firma,
                'nume_firma': self.firma['DENUMIRE_SOCIETATE'],
                'DENUMIRE_SOCIETATE': self.firma['DENUMIRE_SOCIETATE'],
                'C_F_SOCIETATE': self.firma['C_F_SOCIETATE'],
                'R_C_SOCIETATE': self.firma.get('R_C_SOCIETATE', ''),
                'CAPITAL_SOCIETATE': self.firma.get('CAPITAL_SOCIETATE', ''),
                'ADRESA_SOCIETATE': self.firma.get('ADRESA_SOCIETATE', ''),
                'TELEFON_SOCIETATE': self.firma.get('TELEFON_SOCIETATE', ''),
                'nume_prenume': nume_sofer,
                'nume_prenume_s2': nume_sofer2,
                'nume_prenume_s3': nume_sofer3,
                'functie': functie_sofer,
                'numar_inmatriculare': numar_inmatriculare,
            }
            
            # Adaugă datele suplimentare
            data_json.update(date_suplimentare)
            
            # Apelează serviciul backend corespunzător
            if tip_document == 'foaie_parcurs':
                from document_service import salveaza_foaie_parcurs
                rezultat = salveaza_foaie_parcurs(data_json)
            elif tip_document == 'ordin':
                from document_service import salveaza_ordin_deplasare
                
                # Generează un ordin pentru fiecare șofer
                documente_generate = []
                
                # Ordin pentru șoferul principal
                rezultat = salveaza_ordin_deplasare(data_json)
                if rezultat['success']:
                    documente_generate.append(f"Șofer 1 ({nume_sofer}): {rezultat['document_path']}")
                
                # Ordin pentru șoferul 2 (dacă există)
                if nume_sofer2:
                    data_json_sofer2 = data_json.copy()
                    data_json_sofer2['nume_prenume'] = nume_sofer2
                    rezultat2 = salveaza_ordin_deplasare(data_json_sofer2)
                    if rezultat2['success']:
                        documente_generate.append(f"Șofer 2 ({nume_sofer2}): {rezultat2['document_path']}")
                
                # Ordin pentru șoferul 3 (dacă există)
                if nume_sofer3:
                    data_json_sofer3 = data_json.copy()
                    data_json_sofer3['nume_prenume'] = nume_sofer3
                    rezultat3 = salveaza_ordin_deplasare(data_json_sofer3)
                    if rezultat3['success']:
                        documente_generate.append(f"Șofer 3 ({nume_sofer3}): {rezultat3['document_path']}")
                
                # Afișează toate documentele generate
                if documente_generate:
                    mesaj = f"{len(documente_generate)} ordine de deplasare generate:\n\n" + "\n\n".join(documente_generate)
                    messagebox.showinfo("Succes", mesaj)
                    return
                
            elif tip_document == 'decont':
                from adauga_cheltuieli_dialog import AdaugaCheltuieliDialog
                
                # Deschide dialog-ul pentru adăugare cheltuieli
                cheltuieli_dialog = AdaugaCheltuieliDialog(self.window)
                rezultat_cheltuieli = cheltuieli_dialog.wait_for_result()
                
                # Verifică dacă utilizatorul a anulat
                if rezultat_cheltuieli is None:
                    return
                
                # Adaugă cheltuielile în data_json
                data_json.update(rezultat_cheltuieli)
                
                # Debug: verifică ce se trimite
                print(f"\n=== DEBUG: Date trimise către salveaza_decont_cheltuieli ===")
                print(f"Număr cheltuieli: {len(data_json.get('cheltuieli', []))}")
                if data_json.get('cheltuieli'):
                    print(f"Prima cheltuială: {data_json['cheltuieli'][0]}")
                print(f"SUMA_TOTALA_CIFRE: {data_json.get('SUMA_TOTALA_CIFRE')}")
                
                # Generează decontul
                from document_service import salveaza_decont_cheltuieli
                rezultat = salveaza_decont_cheltuieli(data_json)
            elif tip_document == 'dispozitie':
                from document_service import salveaza_dispozitie_plata
                rezultat = salveaza_dispozitie_plata(data_json)
            else:
                messagebox.showerror("Eroare", f"Tip document necunoscut: {tip_document}")
                return
            
            # Afișează rezultatul
            if rezultat['success']:
                messagebox.showinfo(
                    "Succes",
                    f"{rezultat['message']}\n\nDocument salvat la:\n{rezultat['document_path']}"
                )
            else:
                messagebox.showerror("Eroare", rezultat['message'])
                
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la generarea documentului: {str(e)}")


class FormularFoaieParcursWindow:
    """Fereastră pentru completarea foii de parcurs"""
    def __init__(self, parent, firma, masina_selectata=None, sofer_selectat=None, 
                 sofer2_prefill=None, sofer3_prefill=None, 
                 data_emitere=None, data_sosire=None):
        self.firma = firma
        self.id_firma = firma['id_firma']
        self.masina_selectata = masina_selectata
        self.sofer_selectat = sofer_selectat
        self.sofer2_prefill = sofer2_prefill
        self.sofer3_prefill = sofer3_prefill
        self.data_emitere = data_emitere
        self.data_sosire = data_sosire
        
        self.window = tk.Toplevel(parent)
        self.window.title(f"Foaie de Parcurs - {firma['DENUMIRE_SOCIETATE']}")
        self.window.geometry("900x700")
        self.window.transient(parent)
        
        # Frame principal cu scroll
        main_frame = ttk.Frame(self.window, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Titlu
        ttk.Label(main_frame, text="📝 Formular Foaie de Parcurs", 
                  font=('Arial', 14, 'bold')).grid(row=0, column=0, columnspan=4, pady=(0, 20))
        
        row = 1
        
        # Șofer principal
        ttk.Label(main_frame, text="👤 Șofer (nume_prenume):*").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.sofer1_combo = ttk.Combobox(main_frame, width=30, state='readonly')
        self.sofer1_combo.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5, padx=(0, 10))
        
        # Șofer secundar
        ttk.Label(main_frame, text="👤 Șofer 2 (nume_prenume_s2):*").grid(row=row, column=2, sticky=tk.W, pady=5)
        self.sofer2_combo = ttk.Combobox(main_frame, width=30, state='readonly')
        self.sofer2_combo.grid(row=row, column=3, sticky=(tk.W, tk.E), pady=5)
        row += 1
        
        # Șofer terțiar
        ttk.Label(main_frame, text="👤 Șofer 3 (nume_prenume_s3):*").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.sofer3_combo = ttk.Combobox(main_frame, width=30, state='readonly')
        self.sofer3_combo.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5, padx=(0, 10))
        
        # Mașină
        ttk.Label(main_frame, text="🚗 Mașină (numar_inmatriculare):*").grid(row=row, column=2, sticky=tk.W, pady=5)
        self.masina_combo = ttk.Combobox(main_frame, width=30, state='readonly')
        self.masina_combo.grid(row=row, column=3, sticky=(tk.W, tk.E), pady=5)
        row += 1
        
        ttk.Separator(main_frame, orient='horizontal').grid(row=row, column=0, columnspan=4, pady=15, sticky=(tk.W, tk.E))
        row += 1
        
        # Data și ora plecare
        ttk.Label(main_frame, text="📅 Data plecare (data_plecare):*").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.data_plecare_entry = ttk.Entry(main_frame, width=32)
        self.data_plecare_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5, padx=(0, 10))
        self.data_plecare_entry.insert(0, self.data_emitere if self.data_emitere else "2026-01-05")
        
        ttk.Label(main_frame, text="🕐 Ora plecare (ora_plecare):").grid(row=row, column=2, sticky=tk.W, pady=5)
        self.ora_plecare_entry = ttk.Entry(main_frame, width=32)
        self.ora_plecare_entry.grid(row=row, column=3, sticky=(tk.W, tk.E), pady=5)
        self.ora_plecare_entry.insert(0, "08:00")
        row += 1
        
        # Data și ora sosire
        ttk.Label(main_frame, text="📅 Data sosire (data_sosire):").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.data_sosire_entry = ttk.Entry(main_frame, width=32)
        self.data_sosire_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5, padx=(0, 10))
        self.data_sosire_entry.insert(0, self.data_sosire if self.data_sosire else "2026-01-05")
        
        ttk.Label(main_frame, text="🕐 Ora sosire (ora_sosire):").grid(row=row, column=2, sticky=tk.W, pady=5)
        self.ora_sosire_entry = ttk.Entry(main_frame, width=32)
        self.ora_sosire_entry.grid(row=row, column=3, sticky=(tk.W, tk.E), pady=5)
        self.ora_sosire_entry.insert(0, "18:00")
        row += 1
        
        ttk.Separator(main_frame, orient='horizontal').grid(row=row, column=0, columnspan=4, pady=15, sticky=(tk.W, tk.E))
        row += 1
        
        # Ruta
        ttk.Label(main_frame, text="🗺️ Ruta (ruta):").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.ruta_entry = ttk.Entry(main_frame, width=90)
        self.ruta_entry.grid(row=row, column=1, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        self.ruta_entry.insert(0, "București - Constanța - București")
        row += 1
        
        # Scop deplasare
        ttk.Label(main_frame, text="📋 Scop deplasare (scop_deplasare):").grid(row=row, column=0, sticky=tk.NW, pady=5)
        self.scop_text = tk.Text(main_frame, wrap=tk.WORD, height=3, width=68)
        self.scop_text.grid(row=row, column=1, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        self.scop_text.insert('1.0', "Transport marfă")
        row += 1
        
        # Observații
        ttk.Label(main_frame, text="📝 Observații (observatii):").grid(row=row, column=0, sticky=tk.NW, pady=5)
        self.observatii_text = tk.Text(main_frame, wrap=tk.WORD, height=3, width=68)
        self.observatii_text.grid(row=row, column=1, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        row += 1
        
        ttk.Separator(main_frame, orient='horizontal').grid(row=row, column=0, columnspan=4, pady=15, sticky=(tk.W, tk.E))
        row += 1
        
        # Info
        ttk.Label(main_frame, text="* Câmpuri obligatorii", 
                  font=('Arial', 8, 'italic'), foreground='gray').grid(row=row, column=0, columnspan=4, pady=(0, 10))
        row += 1
        
        # Butoane
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=row, column=0, columnspan=4, pady=(10, 0))
        
        ttk.Button(btn_frame, text="💾 Salvează", 
                   command=self.salveaza, width=20).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📄 Salvează și Generează Document", 
                   command=self.salveaza_si_genereaza, width=30).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="❌ Închide", 
                   command=self.window.destroy, width=15).pack(side=tk.LEFT, padx=5)
        
        # Configurare grid
        main_frame.columnconfigure(1, weight=1)
        main_frame.columnconfigure(3, weight=1)
        self.window.columnconfigure(0, weight=1)
        self.window.rowconfigure(0, weight=1)
        
        # Încarcă date
        self.incarca_soferi()
        self.incarca_masini()
    
    def incarca_soferi(self):
        """Încarcă lista de șoferi"""
        try:
            conn = get_firma_connection(self.id_firma)
            cursor = conn.cursor()
            cursor.execute("SELECT nume_prenume FROM SOFERI ORDER BY nume_prenume")
            soferi = cursor.fetchall()
            conn.close()
            
            soferi_list = [s[0] for s in soferi]
            self.sofer1_combo['values'] = soferi_list
            self.sofer2_combo['values'] = soferi_list
            self.sofer3_combo['values'] = soferi_list
            
            # Pre-populare șoferi dacă au fost pasați
            if self.sofer_selectat and soferi_list:
                # Găsește numele șoferului selectat
                cursor = get_firma_connection(self.id_firma).cursor()
                cursor.execute("SELECT nume_prenume FROM SOFERI WHERE id_sofer=?", (self.sofer_selectat,))
                result = cursor.fetchone()
                if result and result[0] in soferi_list:
                    self.sofer1_combo.set(result[0])
                else:
                    self.sofer1_combo.current(0)
            elif soferi_list:
                self.sofer1_combo.current(0)
            
            # Pre-populare sofer2 și sofer3
            if self.sofer2_prefill and self.sofer2_prefill in soferi_list:
                self.sofer2_combo.set(self.sofer2_prefill)
            elif soferi_list:
                self.sofer2_combo.current(0)
                
            if self.sofer3_prefill and self.sofer3_prefill in soferi_list:
                self.sofer3_combo.set(self.sofer3_prefill)
            elif soferi_list:
                self.sofer3_combo.current(0)
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la încărcarea șoferilor: {e}")
    
    def incarca_masini(self):
        """Încarcă lista de mașini"""
        try:
            conn = get_firma_connection(self.id_firma)
            cursor = conn.cursor()
            cursor.execute("SELECT numar_inmatriculare FROM MASINI ORDER BY numar_inmatriculare")
            masini = cursor.fetchall()
            conn.close()
            
            masini_list = [m[0] for m in masini]
            self.masina_combo['values'] = masini_list
            
            # Pre-populare mașină dacă a fost pasată
            if self.masina_selectata and masini_list:
                # Găsește numărul de înmatriculare al mașinii selectate
                cursor = get_firma_connection(self.id_firma).cursor()
                cursor.execute("SELECT numar_inmatriculare FROM MASINI WHERE id_masina=?", (self.masina_selectata,))
                result = cursor.fetchone()
                if result and result[0] in masini_list:
                    self.masina_combo.set(result[0])
                else:
                    self.masina_combo.current(0)
            elif masini_list:
                self.masina_combo.current(0)
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la încărcarea mașinilor: {e}")
    
    def salveaza(self):
        """Salvează foaia de parcurs în baza de date"""
        # Validare
        sofer1 = self.sofer1_combo.get()
        sofer2 = self.sofer2_combo.get()
        sofer3 = self.sofer3_combo.get()
        masina = self.masina_combo.get()
        data_plecare = self.data_plecare_entry.get().strip()
        
        if not all([sofer1, sofer2, sofer3, masina, data_plecare]):
            messagebox.showwarning("Atenție", "Te rog completează toate câmpurile obligatorii!")
            return
        
        try:
            conn = get_firma_connection(self.id_firma)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO FOIAE_PARCURS (
                    nume_prenume, nume_prenume_s2, nume_prenume_s3,
                    numar_inmatriculare, data_plecare, ora_plecare,
                    data_sosire, ora_sosire, ruta, scop_deplasare, observatii
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                sofer1, sofer2, sofer3, masina,
                data_plecare, self.ora_plecare_entry.get().strip(),
                self.data_sosire_entry.get().strip(), self.ora_sosire_entry.get().strip(),
                self.ruta_entry.get().strip(),
                self.scop_text.get('1.0', tk.END).strip(),
                self.observatii_text.get('1.0', tk.END).strip()
            ))
            
            id_foaie = cursor.lastrowid
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Succes", f"Foaia de parcurs #{id_foaie} a fost salvată cu succes!")
            return id_foaie
            
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la salvarea foii de parcurs: {e}")
            return None
    
    def salveaza_si_genereaza(self):
        """Salvează și generează documentul Word folosind backend service"""
        # Validare
        sofer1 = self.sofer1_combo.get()
        sofer2 = self.sofer2_combo.get()
        sofer3 = self.sofer3_combo.get()
        masina = self.masina_combo.get()
        data_plecare = self.data_plecare_entry.get().strip()
        
        if not all([sofer1, sofer2, sofer3, masina, data_plecare]):
            messagebox.showwarning("Atenție", "Te rog completează toate câmpurile obligatorii!")
            return
        
        # Creează obiectul JSON cu toate datele
        data_json = {
            'id_firma': self.id_firma,
            'nume_firma': self.firma['DENUMIRE_SOCIETATE'],
            'nume_prenume': sofer1,
            'nume_prenume_s2': sofer2,
            'nume_prenume_s3': sofer3,
            'numar_inmatriculare': masina,
            'data_plecare': data_plecare,
            'ora_plecare': self.ora_plecare_entry.get().strip(),
            'data_sosire': self.data_sosire_entry.get().strip(),
            'ora_sosire': self.ora_sosire_entry.get().strip(),
            'ruta': self.ruta_entry.get().strip(),
            'scop_deplasare': self.scop_text.get('1.0', tk.END).strip(),
            'observatii': self.observatii_text.get('1.0', tk.END).strip()
        }
        
        try:
            # Apelează serviciul backend pentru salvare și generare
            rezultat = salveaza_foaie_parcurs(data_json)
            
            if rezultat['success']:
                messagebox.showinfo(
                    "Succes", 
                    f"{rezultat['message']}\n\n"
                    f"ID Foaie Parcurs: {rezultat['id_foaie_parcurs']}\n"
                    f"Document salvat la:\n{rezultat['document_path']}"
                )
                self.window.destroy()
            else:
                messagebox.showerror("Eroare", rezultat['message'])
                
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la generarea documentului: {str(e)}")

# === FUNCȚII BAZĂ DE DATE ===

def get_firme_connection():
    """Conectare la baza de date cu firme"""
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(FIRME_DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def get_firma_db_path(id_firma):
    """Generează calea către baza de date specifică unei firme"""
    return os.path.join(DB_DIR, f'firma_{id_firma}.db')

def creeaza_baza_date_firma(id_firma):
    """Creează baza de date pentru o firmă nouă cu structura completă"""
    db_path = get_firma_db_path(id_firma)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Tabel MASINI
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS MASINI (
        id_masina INTEGER PRIMARY KEY AUTOINCREMENT,
        model TEXT NOT NULL,
        numar_inmatriculare TEXT UNIQUE NOT NULL,
        tip_combustibil TEXT,
        RCA TEXT,
        CASCO TEXT,
        ITP TEXT
    )
    ''')
    
    # Tabel SOFERI
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS SOFERI (
        id_sofer INTEGER PRIMARY KEY AUTOINCREMENT,
        nume_prenume TEXT NOT NULL,
        functie TEXT
    )
    ''')
    
    # Tabel FOIAE_PARCURS
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS FOIAE_PARCURS (
        id_foaie_parcurs INTEGER PRIMARY KEY AUTOINCREMENT,    
        nume_prenume TEXT NOT NULL,
        nume_prenume_s2 TEXT NOT NULL,
        nume_prenume_s3 TEXT NOT NULL,
        numar_inmatriculare TEXT NOT NULL,
        data_plecare DATE NOT NULL,
        ora_plecare TIME,
        data_sosire DATE,
        ora_sosire TIME,
        ruta TEXT,
        scop_deplasare TEXT,
        observatii TEXT,
        FOREIGN KEY (numar_inmatriculare) REFERENCES MASINI(numar_inmatriculare),
        FOREIGN KEY (nume_prenume) REFERENCES SOFERI(nume_prenume),
        FOREIGN KEY (nume_prenume_s2) REFERENCES SOFERI(nume_prenume),
        FOREIGN KEY (nume_prenume_s3) REFERENCES SOFERI(nume_prenume)
    )
    ''')
    
    # Tabel DECONT_CHELTUIELI
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS DECONT_CHELTUIELI (
        id_decont INTEGER PRIMARY KEY AUTOINCREMENT,
        nume_prenume TEXT NOT NULL,
        functia TEXT,
        id_foaie INTEGER NOT NULL,
        data_decont DATE NOT NULL,
        data_plecare DATE NOT NULL,
        data_sosire DATE NOT NULL,
        suma REAL NOT NULL,
        metoda_plata TEXT NOT NULL,
        id_cheltuiala INTEGER,
        felul_actului_emitent TEXT,
        nr_data_act TEXT,
        suma_cheltuiala REAL,
        moneda TEXT DEFAULT 'RON',
        FOREIGN KEY (id_foaie) REFERENCES FOIAE_PARCURS(id_foaie_parcurs),
        FOREIGN KEY (nume_prenume) REFERENCES SOFERI(nume_prenume),
        FOREIGN KEY (functia) REFERENCES SOFERI(functia)
    )
    ''')
    
    # Tabel DISPOZITIE_PLATA
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS DISPOZITIE_PLATA (
        id_dispozitie INTEGER PRIMARY KEY AUTOINCREMENT,
        id_decont INTEGER NOT NULL,
        data_emitere DATE NOT NULL,
        nume_prenume TEXT NOT NULL,
        functia TEXT NOT NULL,
        suma_totala REAL NOT NULL,
        moneda TEXT DEFAULT 'RON',
        scopul_i_p TEXT NOT NULL,
        FOREIGN KEY (id_decont) REFERENCES DECONT_CHELTUIELI(id_decont),
        FOREIGN KEY (nume_prenume) REFERENCES SOFERI(nume_prenume),
        FOREIGN KEY (functia) REFERENCES SOFERI(functia)
    )
    ''')
    
    conn.commit()
    conn.close()
    return db_path

def get_firma_connection(id_firma):
    """Conectare la baza de date specifică unei firme"""
    db_path = get_firma_db_path(id_firma)
    if not os.path.exists(db_path):
        creeaza_baza_date_firma(id_firma)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def get_firme():
    """Obține lista firmelor din baza de date"""
    conn = get_firme_connection()
    cursor = conn.cursor()
    
    # Tabel FIRME în baza de date separată
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS FIRME (
            id_firma INTEGER PRIMARY KEY AUTOINCREMENT,
            DENUMIRE_SOCIETATE TEXT NOT NULL,
            C_F_SOCIETATE TEXT NOT NULL,
            R_C_SOCIETATE TEXT,
            CAPITAL_SOCIETATE TEXT,
            ADRESA_SOCIETATE TEXT,
            TELEFON_SOCIETATE TEXT
        )
    ''')
    conn.commit()
    
    cursor.execute("SELECT * FROM FIRME")
    firme_rows = cursor.fetchall()
    conn.close()
    
    # Convertește Row objects în dicționare pentru a suporta metoda .get()
    firme = [dict(row) for row in firme_rows]
    return firme

def adauga_firma(denumire_societate, c_f_societate, r_c_societate, capital_societate, adresa_societate, telefon_societate):
    """Adaugă o firmă nouă în baza de date și creează baza de date specifică firmei"""
    conn = get_firme_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO FIRME (DENUMIRE_SOCIETATE, C_F_SOCIETATE, R_C_SOCIETATE, CAPITAL_SOCIETATE, ADRESA_SOCIETATE, TELEFON_SOCIETATE)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (denumire_societate, c_f_societate, r_c_societate, capital_societate, adresa_societate, telefon_societate))
    
    id_firma = cursor.lastrowid
    conn.commit()
    conn.close()
    
    # Creează baza de date specifică firmei
    creeaza_baza_date_firma(id_firma)
    
    return id_firma

if __name__ == "__main__":
    root = tk.Tk()
    app = ManagementTransportApp(root)
    root.mainloop()