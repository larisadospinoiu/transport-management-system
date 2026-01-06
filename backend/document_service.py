"""
Serviciu pentru generarea documentelor Word și salvarea în baza de date
"""
from docx import Document
from datetime import datetime, timedelta
import os
import sqlite3
import json


def numar_in_cuvinte(numar):
    """
    Convertește un număr în litere în limba română
    Ex: 12.08 -> "DOISPREZECEVIRGULAZEROOPT"
    """
    try:
        # Convertește în float
        numar_float = float(str(numar).replace(',', '.'))
        
        # Separate partea întreagă și zecimale
        parti = str(numar_float).split('.')
        parte_intreaga = int(parti[0])
        parte_zecimala = parti[1] if len(parti) > 1 and parti[1] != '0' else ''
        
        # Dicționare pentru conversie
        unitati = ['', 'UNU', 'DOI', 'TREI', 'PATRU', 'CINCI', 'ȘASE', 'ȘAPTE', 'OPT', 'NOUĂ']
        zeci = ['', 'ZECE', 'DOUĂZECI', 'TREIZECI', 'PATRUZECI', 'CINCIZECI', 'ȘAIZECI', 'ȘAPTEZECI', 'OPTZECI', 'NOUĂZECI']
        speciale = ['ZECE', 'UNSPREZECE', 'DOISPREZECE', 'TREISPREZECE', 'PAISPREZECE', 'CINCISPREZECE', 
                   'ȘAISPREZECE', 'ȘAPTESPREZECE', 'OPTSPREZECE', 'NOUĂSPREZECE']
        
        # Convertește partea întreagă
        if parte_intreaga == 0:
            text_intreg = 'ZERO'
        elif parte_intreaga < 10:
            text_intreg = unitati[parte_intreaga]
        elif parte_intreaga < 20:
            text_intreg = speciale[parte_intreaga - 10]
        elif parte_intreaga < 100:
            zeci_val = parte_intreaga // 10
            unitati_val = parte_intreaga % 10
            if unitati_val == 0:
                text_intreg = zeci[zeci_val]
            else:
                text_intreg = zeci[zeci_val] + 'ȘI' + unitati[unitati_val]
        elif parte_intreaga < 1000:
            sute = parte_intreaga // 100
            rest = parte_intreaga % 100
            if sute == 1:
                text_intreg = 'OSUTĂ'
            else:
                text_intreg = unitati[sute] + 'SUTE'
            if rest > 0:
                if rest < 10:
                    text_intreg += 'ȘI' + unitati[rest]
                elif rest < 20:
                    text_intreg += 'ȘI' + speciale[rest - 10]
                else:
                    zeci_val = rest // 10
                    unitati_val = rest % 10
                    if unitati_val == 0:
                        text_intreg += 'ȘI' + zeci[zeci_val]
                    else:
                        text_intreg += 'ȘI' + zeci[zeci_val] + 'ȘI' + unitati[unitati_val]
        else:
            # Pentru numere mai mari, returnează reprezentare simplificată
            text_intreg = str(parte_intreaga)
        
        # Convertește partea zecimală
        if parte_zecimala:
            text_zecimal = 'VIRGULA'
            for cifra in parte_zecimala:
                text_zecimal += unitati[int(cifra)] if int(cifra) > 0 else 'ZERO'
            return text_intreg + text_zecimal
        else:
            return text_intreg
            
    except Exception as e:
        print(f"  EROARE conversie număr în cuvinte: {e}")
        return str(numar)


def get_firma_connection(id_firma):
    """Conectare la baza de date a firmei specifice"""
    db_path = os.path.join(os.path.dirname(__file__), '..', 'baza de date', f'firma_{id_firma}.db')
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def inlocuieste_placeholder_in_paragraf(paragraph, placeholders):
    """Înlocuiește placeholdere în paragraf păstrând formatarea"""
    # Concatenează tot textul din toate runs
    full_text = paragraph.text
    original_text = full_text
    
    # Verifică dacă există vreun placeholder în text
    modified = False
    for key, value in placeholders.items():
        if key in full_text:
            # Înlocuiește TOATE aparițiile placeholder-ului
            full_text = full_text.replace(key, str(value) if value else '')
            modified = True
    
    # Dacă s-a modificat ceva, actualizează paragraful
    if modified:
        # Păstrează formatarea primului run
        first_run_font = None
        if paragraph.runs:
            first_run_font = paragraph.runs[0].font
        
        # Șterge tot conținutul runs-urilor
        for run in paragraph.runs:
            run.text = ''
        
        # Adaugă textul modificat
        if paragraph.runs:
            # Folosește primul run existent
            paragraph.runs[0].text = full_text
        else:
            # Creează un run nou dacă nu există
            new_run = paragraph.add_run(full_text)
            if first_run_font:
                new_run.font = first_run_font


def inlocuieste_placeholder_in_tabel(table, placeholders):
    """Înlocuiește placeholdere în toate celulele tabelului"""
    for row in table.rows:
        for cell in row.cells:
            for paragraph in cell.paragraphs:
                inlocuieste_placeholder_in_paragraf(paragraph, placeholders)


def genereaza_document_word(template_path, output_path, placeholders_dict, cheltuieli_list=None):
    """
    Generează document Word din template cu placeholdere
    
    Args:
        template_path: Calea către template-ul .docx
        output_path: Calea unde se salvează documentul generat
        placeholders_dict: Dictionary cu placeholdere (fără {{ }})
        cheltuieli_list: Lista de cheltuieli pentru deconturi (opțional)
    
    Returns:
        output_path: Calea către documentul generat
    """
    if not os.path.exists(template_path):
        raise FileNotFoundError(f"Template-ul '{template_path}' nu a fost găsit!")
    
    # Deschide document
    doc = Document(template_path)
    
    # Procesare cheltuieli dacă există
    if cheltuieli_list:
        print(f"\n=== DEBUG: Populare tabel cu {len(cheltuieli_list)} cheltuieli ===")
        populeaza_tabel_cheltuieli(doc, cheltuieli_list)
    
    # Creează dicționar placeholdere cu {{ }}
    placeholders = {}
    for key, value in placeholders_dict.items():
        placeholder_key = '{{' + key + '}}'
        placeholders[placeholder_key] = value if value else ''
    
    # Înlocuire placeholdere în paragrafe
    for paragraph in doc.paragraphs:
        inlocuieste_placeholder_in_paragraf(paragraph, placeholders)
    
    # Înlocuire placeholdere în tabele
    for table in doc.tables:
        inlocuieste_placeholder_in_tabel(table, placeholders)
    
    # Salvare document
    doc.save(output_path)
    return output_path


def populeaza_tabel_cheltuieli(doc, cheltuieli_list):
    """
    Populează tabelul cheltuielilor cu date din listă
    
    Args:
        doc: Documentul Word
        cheltuieli_list: Lista cu dicționare de cheltuieli
    """
    print(f"\n=== DEBUG populeaza_tabel_cheltuieli ===")
    print(f"Număr tabele în document: {len(doc.tables)}")
    
    # Caută tabelul care conține placeholder-ele pentru cheltuieli
    for table_idx, table in enumerate(doc.tables):
        # Verifică dacă tabelul conține placeholder-e de cheltuieli
        table_text = '\n'.join([cell.text for row in table.rows for cell in row.cells])
        
        print(f"\nTabel {table_idx}: {len(table.rows)} rânduri")
        if '{{nr_crt_chelt}}' in table_text:
            print(f"  -> Găsit placeholder {{{{nr_crt_chelt}}}}")
        if '{{descriere_chelt}}' in table_text:
            print(f"  -> Găsit placeholder {{{{descriere_chelt}}}}")
        
        if '{{nr_crt_chelt}}' in table_text or '{{descriere_chelt}}' in table_text:
            print(f"  PROCESARE TABEL CHELTUIELI")
            
            # Găsește rândul template (cel cu placeholder-e)
            template_row_idx = None
            for idx, row in enumerate(table.rows):
                row_text = ' '.join([cell.text for cell in row.cells])
                print(f"    Rând {idx}: {row_text[:100]}")
                if '{{nr_crt_chelt}}' in row_text:
                    template_row_idx = idx
                    print(f"    -> Rând template găsit la index {idx}")
                    break
            
            if template_row_idx is None:
                print(f"  EROARE: Nu s-a găsit rândul template")
                continue
            
            # Salvează structura rândului template
            template_row = table.rows[template_row_idx]
            print(f"    Număr celule în rând: {len(template_row.cells)}")
            
            # Adaugă rânduri pentru fiecare cheltuială în ordine
            for i, cheltuiala in enumerate(cheltuieli_list):
                print(f"    Adăugare cheltuială {i+1}: {cheltuiala}")
                # Inserează un rând nou DUPĂ template
                new_row = table.add_row()
                
                # Copiază valorile în celule (structura: nr_crt, document(nr+data), descriere, suma, metoda)
                num_cells = len(new_row.cells)
                print(f"      Număr celule disponibile: {num_cells}")
                
                if num_cells >= 5:
                    # Structura cu 5 coloane: nr_crt | descriere | document (nr+data) | sumă | metodă
                    new_row.cells[0].text = str(cheltuiala.get('nr_crt_chelt', ''))
                    new_row.cells[1].text = str(cheltuiala.get('descriere_chelt', ''))
                    # Combină nr_document și data_doc într-o singură celulă
                    document_info = f"{cheltuiala.get('nr_document', '')} / {cheltuiala.get('data_doc', '')}"
                    new_row.cells[2].text = document_info
                    new_row.cells[3].text = f"{cheltuiala.get('suma_cheltuiala', 0):.2f}"
                    new_row.cells[4].text = str(cheltuiala.get('metoda_plata', ''))
                    print(f"      -> Rând adăugat (5 coloane)")
                elif num_cells >= 6:
                    # Structura cu 6 coloane separate
                    new_row.cells[0].text = str(cheltuiala.get('nr_crt_chelt', ''))
                    new_row.cells[1].text = str(cheltuiala.get('data_doc', ''))
                    new_row.cells[2].text = str(cheltuiala.get('nr_document', ''))
                    new_row.cells[3].text = str(cheltuiala.get('descriere_chelt', ''))
                    new_row.cells[4].text = f"{cheltuiala.get('suma_cheltuiala', 0):.2f}"
                    new_row.cells[5].text = str(cheltuiala.get('metoda_plata', ''))
                    print(f"      -> Rând adăugat (6 coloane)")
                else:
                    print(f"      -> EROARE: Rândul are doar {num_cells} celule")
            
            # Șterge rândul template
            table._element.remove(template_row._element)
            print(f"  Finalizat: {len(cheltuieli_list)} rânduri adăugate, template șters")
            break


def creeaza_folder_firma(nume_firma, nume_sofer=None):
    """
    Creează folder pentru documente firmă și opțional subfolder pentru șofer
    
    Args:
        nume_firma: Numele firmei
        nume_sofer: Numele șoferului (opțional)
    
    Returns:
        Path complet către folder (firmă sau firmă/șofer)
    """
    # Înlocuiește caractere invalide din numele firmei
    nume_sigur = "".join(c for c in nume_firma if c.isalnum() or c in (' ', '-', '_')).strip()
    
    # Creează path către folder documente
    documente_path = os.path.join(os.path.dirname(__file__), '..', 'documente')
    firma_path = os.path.join(documente_path, nume_sigur)
    
    # Dacă este specificat un șofer, creează subfolder
    if nume_sofer:
        nume_sofer_sigur = "".join(c for c in nume_sofer if c.isalnum() or c in (' ', '-', '_')).strip()
        folder_final = os.path.join(firma_path, nume_sofer_sigur)
    else:
        folder_final = firma_path
    
    # Creează foldere dacă nu există
    os.makedirs(folder_final, exist_ok=True)
    
    return folder_final


def salveaza_foaie_parcurs(data_json):
    """
    Salvează foaia de parcurs în baza de date și generează document Word
    
    Args:
        data_json: Dictionary/JSON cu următoarele câmpuri:
            - id_firma: ID-ul firmei
            - nume_firma: Numele firmei (pentru folder)
            - nume_prenume: Șofer principal
            - nume_prenume_s2: Șofer 2
            - nume_prenume_s3: Șofer 3
            - numar_inmatriculare: Număr înmatriculare mașină
            - data_plecare: Data plecare
            - ora_plecare: Ora plecare
            - data_sosire: Data sosire
            - ora_sosire: Ora sosire
            - ruta: Ruta
            - scop_deplasare: Scopul deplasării
            - observatii: Observații
    
    Returns:
        dict: {
            'success': True/False,
            'message': Mesaj de succes/eroare,
            'id_foaie_parcurs': ID-ul înregistrării,
            'document_path': Calea către documentul generat
        }
    """
    try:
        id_firma = data_json['id_firma']
        
        # Salvare în baza de date
        conn = get_firma_connection(id_firma)
        cursor = conn.cursor()
        
        # Calculează ID_FOAIE: ultimul id + 1 sau 1 dacă nu există înregistrări
        cursor.execute("SELECT MAX(id_foaie_parcurs) FROM FOIAE_PARCURS")
        max_id = cursor.fetchone()[0]
        id_foaie = (max_id + 1) if max_id else 1
        
        cursor.execute("""
            INSERT INTO FOIAE_PARCURS (
                nume_prenume, nume_prenume_s2, nume_prenume_s3,
                numar_inmatriculare, data_plecare, ora_plecare,
                data_sosire, ora_sosire, ruta, scop_deplasare, observatii
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data_json.get('nume_prenume', ''),
            data_json.get('nume_prenume_s2', ''),
            data_json.get('nume_prenume_s3', ''),
            data_json.get('numar_inmatriculare', ''),
            data_json.get('DATA_START') or data_json.get('data_plecare', ''),  # Folosește DATA_START sau data_plecare
            data_json.get('ORA_PL') or data_json.get('ora_plecare', ''),
            data_json.get('DATA_STOP') or data_json.get('data_sosire', ''),
            data_json.get('ORA_SOS') or data_json.get('ora_sosire', ''),
            data_json.get('TRASEU') or data_json.get('ruta', ''),
            data_json.get('SCOP') or data_json.get('scop_deplasare', ''),
            data_json.get('observatii', '')
        ))
        
        id_foaie_parcurs = cursor.lastrowid
        conn.commit()
        conn.close()
        
        # Generare document Word
        template_path = os.path.join(os.path.dirname(__file__), 'Foaie_Parcurs_MATCA.docx')
        
        # Creează folder pentru firmă și șofer
        firma_sofer_folder = creeaza_folder_firma(
            data_json.get('nume_firma', f'Firma_{id_firma}'),
            data_json.get('nume_prenume')  # Șofer principal
        )
        
        # Generează nume fișier
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_filename = f'Foaie_Parcurs_{id_foaie_parcurs}_{timestamp}.docx'
        output_path = os.path.join(firma_sofer_folder, output_filename)
        
        # Pregătește placeholdere pentru document
        # Procesare număr înmatriculare (ex: B-123-ABC)
        nr_inmatriculare = data_json.get('numar_inmatriculare', '')
        parts = nr_inmatriculare.split('-')
        jud_car = parts[0] if len(parts) > 0 else ''
        nr_car = parts[1] if len(parts) > 1 else ''
        letters_car = parts[2] if len(parts) > 2 else ''
        
        # Procesare date din DATA_START și DATA_STOP (ex: 2026-01-05)
        data_start = data_json.get('DATA_START') or data_json.get('data_plecare', '')
        data_stop = data_json.get('DATA_STOP') or data_json.get('data_sosire', '')
        
        # Extrage ziua și luna din DATA_START pentru ZIUA_EMI și LUNA_EI
        ziua_emi = data_start.split('-')[2] if '-' in data_start and len(data_start.split('-')) >= 3 else ''
        luna_ei = data_start.split('-')[1] if '-' in data_start and len(data_start.split('-')) >= 2 else ''
        
        # Extrage ziua și luna din DATA_STOP pentru ZIUA_SOS și LUNA_SOS
        ziua_sos = data_stop.split('-')[2] if '-' in data_stop and len(data_stop.split('-')) >= 3 else ''
        luna_sos = data_stop.split('-')[1] if '-' in data_stop and len(data_stop.split('-')) >= 2 else ''
        
        placeholders = {
            # Date firmă
            'DENUMIRE_SOCIETATE': data_json.get('DENUMIRE_SOCIETATE', ''),
            'C_F_SOCIETATE': data_json.get('C_F_SOCIETATE', ''),
            'R_C_SOCIETATE': data_json.get('R_C_SOCIETATE', ''),
            'CAPITAL_SOCIETATE': data_json.get('CAPITAL_SOCIETATE', ''),
            'ADRESA_SOCIETATE': data_json.get('ADRESA_SOCIETATE', ''),
            'TELEFON_SOCIETATE': data_json.get('TELEFON_SOCIETATE', ''),
            
            # Date vehicul
            'JUD_CAR': jud_car,
            'NR_CAR': nr_car,
            'LETTERS_CAR': letters_car,
            'NR_INMATRICULARE': data_json.get('numar_inmatriculare', ''),
            'NR_IMNAT_CAR': data_json.get('numar_inmatriculare', ''),
            
            # Date șoferi
            'NUME_SOFER1': data_json.get('nume_prenume', ''),
            'NUME_SOFER2': data_json.get('nume_prenume_s2', ''),
            'NUME_SOFER3': data_json.get('nume_prenume_s3', ''),
            'FUNCTIA': data_json.get('functie', ''),
            
            # Date și ore
            'ZIUA_EMI': ziua_emi,
            'LUNA_EI': luna_ei,
            'ZIUA_SOS': ziua_sos,
            'LUNA_SOS': luna_sos,
            'ORA_EMI': data_json.get('ORA_PL') or data_json.get('ora_plecare', ''),
            'ORA_SOS': data_json.get('ORA_SOS') or data_json.get('ora_sosire', ''),
            'DATA_START': data_json.get('DATA_START', ''),
            'DATA_STOP': data_json.get('DATA_STOP', ''),
            'ORA_PL': data_json.get('ORA_PL', ''),
            
            # Rută și detalii
            'TRASEU': data_json.get('TRASEU') or data_json.get('ruta', ''),
            'SCOP': data_json.get('SCOP') or data_json.get('scop_deplasare', ''),
            'km_parcursi': data_json.get('KM_PARCURSI') or data_json.get('km_parcursi', '0'),
            'KM_PARCURSI': data_json.get('KM_PARCURSI') or data_json.get('km_parcursi', '0'),
            'ID_FOAIE': str(id_foaie),  # ID-ul calculat automat
        }
        
        # Adaugă toate celelalte date din data_json pentru a acoperi toate placeholderele posibile
        for key, value in data_json.items():
            if key not in placeholders:
                placeholders[key] = value
        
        # Generează document
        genereaza_document_word(template_path, output_path, placeholders)
        
        return {
            'success': True,
            'message': 'Foaia de parcurs a fost salvată și documentul a fost generat cu succes!',
            'id_foaie_parcurs': id_foaie_parcurs,
            'document_path': output_path
        }
        
    except Exception as e:
        return {
            'success': False,
            'message': f'Eroare la salvarea foii de parcurs: {str(e)}',
            'id_foaie_parcurs': None,
            'document_path': None
        }


def salveaza_ordin_deplasare(data_json):
    """
    Salvează ordinul de deplasare în baza de date și generează document
    
    Args:
        data_json: Dictionary cu câmpuri:
            - id_firma, nume_firma
            - DENUMIRE_SOCIETATE, C_F_SOCIETATE, R_C_SOCIETATE
            - CAPITAL_SOCIETATE, ADRESA_SOCIETATE, TELEFON_SOCIETATE
            - nume_prenume (NUME_SOFER1), functie (FUNCTIA)
            - DATA_START, DATA_STOP
            - TRASEU, SCOP
            - SUMA_TOTALA_CIFRE
    
    Returns:
        dict cu success, message, id, document_path
    """
    try:
        id_firma = data_json['id_firma']
        
        # Conectare la baza de date
        conn = get_firma_connection(id_firma)
        cursor = conn.cursor()
        
        # Creează tabelul ORDINE_DEPLASARE dacă nu există
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ORDINE_DEPLASARE (
                id_ordin INTEGER PRIMARY KEY AUTOINCREMENT,
                nr_ordin INTEGER NOT NULL,
                nume_prenume TEXT,
                data_start TEXT,
                data_stop TEXT,
                traseu TEXT,
                scop TEXT,
                suma_totala_cifre TEXT,
                data_creare TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Calculare NR_ORDIN automat: MAX(nr_ordin) + 1 sau 1 dacă nu există
        cursor.execute("SELECT MAX(nr_ordin) FROM ORDINE_DEPLASARE")
        max_nr = cursor.fetchone()[0]
        nr_ordin = (max_nr + 1) if max_nr is not None else 1
        
        # Salvare în baza de date
        cursor.execute("""
            INSERT INTO ORDINE_DEPLASARE (
                nr_ordin, nume_prenume, data_start, data_stop, traseu, scop, suma_totala_cifre
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            nr_ordin,
            data_json.get('nume_prenume', ''),
            data_json.get('DATA_START') or data_json.get('data_plecare', ''),
            data_json.get('DATA_STOP') or data_json.get('data_sosire', ''),
            data_json.get('TRASEU') or data_json.get('ruta', ''),
            data_json.get('SCOP') or data_json.get('scop_deplasare', ''),
            data_json.get('SUMA_TOTALA_CIFRE', '0')
        ))
        id_ordin = cursor.lastrowid
        
        conn.commit()
        conn.close()
        
        # Generare document
        template_path = os.path.join(os.path.dirname(__file__), 'ordin_de_deplasare_delegatie.docx')
        firma_sofer_folder = creeaza_folder_firma(
            data_json.get('nume_firma', f'Firma_{id_firma}'),
            data_json.get('nume_prenume')
        )
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_filename = f'Ordin_Deplasare_{nr_ordin}_{timestamp}.docx'
        output_path = os.path.join(firma_sofer_folder, output_filename)
        
        placeholders = {
            # Date firmă
            'DENUMIRE_SOCIETATE': data_json.get('DENUMIRE_SOCIETATE', ''),
            'C_F_SOCIETATE': data_json.get('C_F_SOCIETATE', ''),
            'R_C_SOCIETATE': data_json.get('R_C_SOCIETATE', ''),
            'CAPITAL_SOCIETATE': data_json.get('CAPITAL_SOCIETATE', ''),
            'ADRESA_SOCIETATE': data_json.get('ADRESA_SOCIETATE', ''),
            'TELEFON_SOCIETATE': data_json.get('TELEFON_SOCIETATE', ''),
            
            # Date angajat
            'NUME_SOFER1': data_json.get('nume_prenume', ''),
            'FUNCTIA': data_json.get('functie', ''),
            
            # Date ordin
            'NR_ORDIN': str(nr_ordin),
            'DATA_START': data_json.get('DATA_START') or data_json.get('data_plecare', ''),
            'DATA_STOP': data_json.get('DATA_STOP') or data_json.get('data_sosire', ''),
            'TRASEU': data_json.get('TRASEU') or data_json.get('ruta', ''),
            'SCOP': data_json.get('SCOP') or data_json.get('scop_deplasare', ''),
            'SUMA_TOTALA_CIFRE': data_json.get('SUMA_TOTALA_CIFRE', '0'),
            'suma_totala_litere': numar_in_cuvinte(data_json.get('SUMA_TOTALA_CIFRE', '0')),
        }
        
        # Calculare DATA_ORDIN = DATA_START - 1 zi
        data_start_str = data_json.get('DATA_START') or data_json.get('data_plecare', '')
        if data_start_str:
            try:
                data_start = datetime.strptime(data_start_str, '%Y-%m-%d')
                data_ordin = data_start - timedelta(days=1)
                placeholders['DATA_ORDIN'] = data_ordin.strftime('%Y-%m-%d')
            except ValueError:
                placeholders['DATA_ORDIN'] = ''
        else:
            placeholders['DATA_ORDIN'] = ''
        
        # Adaugă toate celelalte date din data_json
        for key, value in data_json.items():
            if key not in placeholders:
                placeholders[key] = value
        
        genereaza_document_word(template_path, output_path, placeholders)
        
        return {
            'success': True,
            'message': 'Ordinul de deplasare a fost generat cu succes!',
            'id_ordin': id_ordin,
            'document_path': output_path
        }
        
    except Exception as e:
        return {
            'success': False,
            'message': f'Eroare la generarea ordinului de deplasare: {str(e)}',
            'id_ordin': None,
            'document_path': None
        }


def salveaza_decont_cheltuieli(data_json):
    """
    Salvează decontul de cheltuieli în baza de date și generează document
    
    Args:
        data_json: Dictionary cu câmpuri pentru decont + cheltuieli (listă)
    
    Returns:
        dict cu success, message, id, document_path
    """
    try:
        id_firma = data_json['id_firma']
        
        # Conectare la baza de date
        conn = get_firma_connection(id_firma)
        cursor = conn.cursor()
        
        # Creează tabelul DECONT_CHELTUIELI dacă nu există
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS DECONT_CHELTUIELI (
                id_decont INTEGER PRIMARY KEY AUTOINCREMENT,
                nr_decont INTEGER NOT NULL,
                nume_prenume TEXT,
                data_start TEXT,
                data_stop TEXT,
                traseu TEXT,
                scop TEXT,
                suma_totala_cifre TEXT,
                data_creare TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Verifică dacă coloana nr_decont există, dacă nu, recrează tabelul
        cursor.execute("PRAGMA table_info(DECONT_CHELTUIELI)")
        columns = [row[1] for row in cursor.fetchall()]
        
        if 'nr_decont' not in columns:
            # Tabelul există dar nu are structura corectă, recrează-l
            cursor.execute("DROP TABLE IF EXISTS DECONT_CHELTUIELI")
            cursor.execute("""
                CREATE TABLE DECONT_CHELTUIELI (
                    id_decont INTEGER PRIMARY KEY AUTOINCREMENT,
                    nr_decont INTEGER NOT NULL,
                    nume_prenume TEXT,
                    data_start TEXT,
                    data_stop TEXT,
                    traseu TEXT,
                    scop TEXT,
                    suma_totala_cifre TEXT,
                    data_creare TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
        
        # Calculare NR_DECONT automat: MAX(nr_decont) + 1 sau 1 dacă nu există
        cursor.execute("SELECT MAX(nr_decont) FROM DECONT_CHELTUIELI")
        max_nr = cursor.fetchone()[0]
        nr_decont = (max_nr + 1) if max_nr is not None else 1
        
        # Salvare în baza de date
        cursor.execute("""
            INSERT INTO DECONT_CHELTUIELI (
                nr_decont, nume_prenume, data_start, data_stop, traseu, scop, suma_totala_cifre
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            nr_decont,
            data_json.get('nume_prenume', ''),
            data_json.get('DATA_START') or data_json.get('data_plecare', ''),
            data_json.get('DATA_STOP') or data_json.get('data_sosire', ''),
            data_json.get('TRASEU') or data_json.get('ruta', ''),
            data_json.get('SCOP') or data_json.get('scop_deplasare', ''),
            data_json.get('SUMA_TOTALA_CIFRE', '0')
        ))
        id_decont = cursor.lastrowid
        
        # Găsește nr_ordin al ultimului ordin de deplasare pentru acest șofer
        cursor.execute("""
            SELECT nr_ordin FROM ORDINE_DEPLASARE 
            WHERE nume_prenume = ? 
            ORDER BY id_ordin DESC 
            LIMIT 1
        """, (data_json.get('nume_prenume', ''),))
        ordin_row = cursor.fetchone()
        nr_ordin_sofer = str(ordin_row[0]) if ordin_row else ''
        
        conn.commit()
        conn.close()
        
        # Generare document
        template_path = os.path.join(os.path.dirname(__file__), 'DECONT_DE_CHELTUIELI.docx')
        firma_sofer_folder = creeaza_folder_firma(
            data_json.get('nume_firma', f'Firma_{id_firma}'),
            data_json.get('nume_prenume')
        )
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_filename = f'Decont_Cheltuieli_{nr_decont}_{timestamp}.docx'
        output_path = os.path.join(firma_sofer_folder, output_filename)
        
        placeholders = {
            # Date firmă
            'DENUMIRE_SOCIETATE': data_json.get('DENUMIRE_SOCIETATE', ''),
            'C_F_SOCIETATE': data_json.get('C_F_SOCIETATE', ''),
            'R_C_SOCIETATE': data_json.get('R_C_SOCIETATE', ''),
            'CAPITAL_SOCIETATE': data_json.get('CAPITAL_SOCIETATE', ''),
            'ADRESA_SOCIETATE': data_json.get('ADRESA_SOCIETATE', ''),
            'TELEFON_SOCIETATE': data_json.get('TELEFON_SOCIETATE', ''),
            
            # Date angajat
            'NUME_SOFER1': data_json.get('nume_prenume', ''),
            'FUNCTIA': data_json.get('functie', ''),
            
            # Date decont
            'NR_DECONT': str(nr_decont),
            'NR_ORDIN': nr_ordin_sofer,
            'DATA_START': data_json.get('DATA_START') or data_json.get('data_plecare', ''),
            'DATA_STOP': data_json.get('DATA_STOP') or data_json.get('data_sosire', ''),
            'ORA_PL': data_json.get('ORA_PL', ''),
            'ORA_SOS': data_json.get('ORA_SOS', ''),
            
            # Cheltuieli (pentru template cu rânduri multiple)
            'nr_crt_chelt': data_json.get('nr_crt_chelt', '1'),
            'data_doc': data_json.get('data_doc', ''),
            'nr_document': data_json.get('nr_document', ''),
            'descriere_chelt': data_json.get('descriere_chelt', ''),
            'suma_cheltuiala': data_json.get('suma_cheltuiala', '0'),
            'metoda_plata': data_json.get('metoda_plata', ''),
            'moneda': data_json.get('moneda', 'RON'),
            
            # Total
            'SUMA_TOTALA_CIFRE': data_json.get('SUMA_TOTALA_CIFRE', '0'),
            'suma_totala_litere': numar_in_cuvinte(data_json.get('SUMA_TOTALA_CIFRE', '0')),
        }
        
        # Adaugă toate celelalte date din data_json (exclude cheltuieli pentru că se procesează separat)
        for key, value in data_json.items():
            if key not in placeholders and key != 'cheltuieli':
                placeholders[key] = value
        
        # Extrage lista de cheltuieli
        cheltuieli_list = data_json.get('cheltuieli', [])
        
        print(f"\n=== DEBUG: Procesare cheltuieli în backend ===")
        print(f"Număr cheltuieli primite: {len(cheltuieli_list)}")
        if cheltuieli_list:
            print(f"Prima cheltuială: {cheltuieli_list[0]}")
        
        genereaza_document_word(template_path, output_path, placeholders, cheltuieli_list)
        
        return {
            'success': True,
            'message': 'Decontul de cheltuieli a fost generat cu succes!',
            'id_decont': id_decont,
            'document_path': output_path
        }
        
    except Exception as e:
        return {
            'success': False,
            'message': f'Eroare la generarea decontului: {str(e)}',
            'id_decont': None,
            'document_path': None
        }


def salveaza_dispozitie_plata(data_json):
    """
    Salvează dispoziția de plată în baza de date și generează document
    
    Args:
        data_json: Dictionary cu câmpuri pentru dispoziție de plată
    
    Returns:
        dict cu success, message, id, document_path
    """
    try:
        id_firma = data_json['id_firma']
        
        # Salvare în baza de date
        conn = get_firma_connection(id_firma)
        cursor = conn.cursor()
        
        # cursor.execute("INSERT INTO DISPOZITIE_PLATA (...) VALUES (...)")
        # id_dispozitie = cursor.lastrowid
        id_dispozitie = 1  # Temporary
        
        conn.commit()
        conn.close()
        
        # Generare document
        template_path = os.path.join(os.path.dirname(__file__), 'dispozitie_plata.docx')
        firma_sofer_folder = creeaza_folder_firma(
            data_json.get('nume_firma', f'Firma_{id_firma}'),
            data_json.get('nume_prenume')
        )
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_filename = f'Dispozitie_Plata_{id_dispozitie}_{timestamp}.docx'
        output_path = os.path.join(firma_sofer_folder, output_filename)
        
        placeholders = {
            # Date firmă
            'DENUMIRE_SOCIETATE': data_json.get('DENUMIRE_SOCIETATE', ''),
            'C_F_SOCIETATE': data_json.get('C_F_SOCIETATE', ''),
            'R_C_SOCIETATE': data_json.get('R_C_SOCIETATE', ''),
            'CAPITAL_SOCIETATE': data_json.get('CAPITAL_SOCIETATE', ''),
            'ADRESA_SOCIETATE': data_json.get('ADRESA_SOCIETATE', ''),
            'TELEFON_SOCIETATE': data_json.get('TELEFON_SOCIETATE', ''),
            
            # Date beneficiar
            'NUME_SOFER1': data_json.get('nume_prenume', ''),
            'FUNCTIA': data_json.get('functie', ''),
            
            # Date dispoziție
            'nr_disp': f'{id_dispozitie}/{datetime.now().year}',
            'data_disp': data_json.get('data_disp', ''),
            'scop_incasare': data_json.get('scop_incasare', ''),
            
            # Sumă
            'SUMA_TOTALA_CIFRE': data_json.get('SUMA_TOTALA_CIFRE', '0'),
            'suma_totala_litere': numar_in_cuvinte(data_json.get('SUMA_TOTALA_CIFRE', '0')),
        }
        
        # Adaugă toate celelalte date din data_json
        for key, value in data_json.items():
            if key not in placeholders:
                placeholders[key] = value
        
        genereaza_document_word(template_path, output_path, placeholders)
        
        return {
            'success': True,
            'message': 'Dispoziția de plată a fost generată cu succes!',
            'id_dispozitie': id_dispozitie,
            'document_path': output_path
        }
        
    except Exception as e:
        return {
            'success': False,
            'message': f'Eroare la generarea dispoziției de plată: {str(e)}',
            'id_dispozitie': None,
            'document_path': None
        }


# Exemplu de utilizare
if __name__ == '__main__':
    # Test cu date de exemplu
    test_data = {
        'id_firma': 1,
        'nume_firma': 'SC TEST SRL',
        'nume_prenume': 'Ion Popescu',
        'nume_prenume_s2': 'Maria Ionescu',
        'nume_prenume_s3': 'Gheorghe Vasilescu',
        'numar_inmatriculare': 'B-123-ABC',
        'data_plecare': '2026-01-05',
        'ora_plecare': '08:00',
        'data_sosire': '2026-01-05',
        'ora_sosire': '18:00',
        'ruta': 'București - Constanța - București',
        'scop_deplasare': 'Transport marfă',
        'observatii': 'Fără observații'
    }
    
    rezultat = salveaza_foaie_parcurs(test_data)
    print(json.dumps(rezultat, indent=2, ensure_ascii=False))
