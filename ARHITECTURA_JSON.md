# Sistem Management Transport - Arhitectură JSON

## 📋 Prezentare Generală

Sistemul folosește o arhitectură bazată pe JSON pentru comunicarea între frontend (Tkinter) și backend (procesare documente + bază de date).

## 🏗️ Structura Proiectului

```
workspace/
├── frontend/
│   ├── app.py                      # Aplicație principală Tkinter
│   ├── dialog_detalii_ruta.py     # Dialog pentru detalii rută
│   ├── adauga_masina_dialog.py    # Dialog adăugare mașină
│   └── adauga_sofer_dialog.py     # Dialog adăugare șofer
│
├── backend/
│   ├── document_service.py         # 🔥 Serviciu principal pentru documente
│   ├── test_document_service.py    # Script de testare
│   ├── Foaie_Parcurs_MATCA.docx   # Template Word
│   ├── ordin_de_deplasare_delegatie.docx
│   ├── DECONT_DE_CHELTUIELI.docx
│   └── dispozitie_plata.docx
│
├── documente/                       # 📁 Documente generate (per firmă)
│   ├── SC FIRMA 1 SRL/
│   │   ├── Foaie_Parcurs_1_20260105_143022.docx
│   │   └── Foaie_Parcurs_2_20260105_150132.docx
│   └── SC FIRMA 2 SRL/
│       └── Foaie_Parcurs_1_20260105_161045.docx
│
├── firma_1.db                       # Baza de date firmă 1
├── firma_2.db                       # Baza de date firmă 2
└── firme.db                         # Baza de date centrală cu toate firmele
```

## 🔄 Fluxul de Date (JSON)

### 1. **Frontend → Backend** (Salvare Foaie Parcurs)

Frontend-ul creează un obiect JSON cu toate datele:

```json
{
  "id_firma": 1,
  "nume_firma": "SC TEST TRANSPORT SRL",
  "nume_prenume": "Ion Popescu",
  "nume_prenume_s2": "Maria Ionescu",
  "nume_prenume_s3": "Gheorghe Vasilescu",
  "numar_inmatriculare": "B-123-ABC",
  "data_plecare": "2026-01-05",
  "ora_plecare": "08:00",
  "data_sosire": "2026-01-05",
  "ora_sosire": "18:00",
  "ruta": "București - Constanța - București",
  "scop_deplasare": "Transport marfă către client",
  "observatii": "Fără observații speciale"
}
```

### 2. **Backend → Procesare**

Backend-ul (`document_service.py`) primește JSON-ul și:

1. **Salvează în baza de date** (`firma_X.db` → tabel `FOIAE_PARCURS`)
2. **Creează folder pentru firmă** (`documente/SC FIRMA SRL/`)
3. **Generează document Word** din template cu placeholdere `{{placeholder}}`
4. **Returnează rezultat**

### 3. **Backend → Frontend** (Răspuns)

```json
{
  "success": true,
  "message": "Foaia de parcurs a fost salvată și documentul a fost generat cu succes!",
  "id_foaie_parcurs": 123,
  "document_path": "C:\\workspace\\documente\\SC TEST TRANSPORT SRL\\Foaie_Parcurs_123_20260105_143022.docx"
}
```

## 📝 Template-uri Word - Placeholdere

Template-urile Word folosesc sintaxa `{{placeholder}}` care este înlocuită automat cu valorile din JSON.

### Foaie de Parcurs (`Foaie_Parcurs_MATCA.docx`)

```
{{numar_inmatriculare}}  - Număr înmatriculare vehicul
{{sofer1}}               - Șofer principal
{{sofer2}}               - Șofer secundar
{{sofer3}}               - Șofer terțiar
{{data_plecare}}         - Data plecare
{{ora_plecare}}          - Ora plecare
{{data_sosire}}          - Data sosire
{{ora_sosire}}           - Ora sosire
{{ruta}}                 - Ruta parcursă
{{scop_deplasare}}       - Scopul deplasării
{{observatii}}           - Observații
{{nr_foaie}}             - Număr foaie (generat automat)
{{data_emiterii}}        - Data emiterii (=data_plecare)
```

## 🔧 API Backend - Funcții Principale

### `salveaza_foaie_parcurs(data_json)`

**Parametri:**
- `data_json` (dict): Obiect JSON cu toate câmpurile necesare

**Returnează:**
```python
{
    'success': bool,           # True dacă operația a reușit
    'message': str,            # Mesaj de succes/eroare
    'id_foaie_parcurs': int,   # ID-ul înregistrării în BD
    'document_path': str       # Calea completă către document
}
```

### `salveaza_ordin_deplasare(data_json)` 
*TODO: Similar cu foaia de parcurs*

### `salveaza_decont_cheltuieli(data_json)`
*TODO: Similar cu foaia de parcurs*

### `salveaza_dispozitie_plata(data_json)`
*TODO: Similar cu foaia de parcurs*

## 🗄️ Schema Baze de Date

### `firma_X.db` → Tabel `FOIAE_PARCURS`

```sql
CREATE TABLE FOIAE_PARCURS (
    id_foaie_parcurs INTEGER PRIMARY KEY AUTOINCREMENT,
    nume_prenume TEXT NOT NULL,
    nume_prenume_s2 TEXT,
    nume_prenume_s3 TEXT,
    numar_inmatriculare TEXT NOT NULL,
    data_plecare DATE NOT NULL,
    ora_plecare TEXT,
    data_sosire DATE,
    ora_sosire TEXT,
    ruta TEXT,
    scop_deplasare TEXT,
    observatii TEXT,
    FOREIGN KEY (nume_prenume) REFERENCES SOFERI(nume_prenume),
    FOREIGN KEY (numar_inmatriculare) REFERENCES MASINI(numar_inmatriculare)
);
```

## 🧪 Testare

### Test Backend (fără GUI)

```powershell
cd C:\workspace\backend
..\.venv\Scripts\python.exe test_document_service.py
```

### Test Frontend (cu GUI complet)

```powershell
cd C:\workspace\frontend
..\.venv\Scripts\python.exe app.py
```

## 📂 Organizare Documente Generate

Documentele sunt organizate automat în foldere cu numele firmei și șoferului:

```
documente/
├── SC TRANSPORT ABC SRL/
│   ├── Ion Popescu/
│   │   ├── Foaie_Parcurs_1_20260105_143022.docx
│   │   └── Foaie_Parcurs_2_20260105_150132.docx
│   └── Maria Ionescu/
│       └── Ordin_Deplasare_1_20260105_161045.docx
│
└── SC LOGISTICA XYZ SRL/
    ├── Gheorghe Vasilescu/
    │   └── Foaie_Parcurs_1_20260106_091520.docx
    └── Elena Popa/
        └── Decont_Cheltuieli_1_20260106_102315.docx
```

**Structura:** `documente/{Nume Firmă}/{Nume Șofer}/Foaie_Parcurs_X_timestamp.docx`

## 🚀 Workflow Complet

1. **Selectare Firmă** → `ManagementTransportApp`
2. **Selectare Mașină/Șofer** → `SelectieMasinaAndSoferWindow`
3. **Click "Foaie de Parcurs"** → `DialogDetaliiRutaWindow`
4. **Selectare 2 șoferi + date** → Click "Continuă"
5. **Completare formular complet** → `FormularFoaieParcursWindow`
6. **Click "Salvează și Generează"** → 
   - Creează JSON
   - Apelează `salveaza_foaie_parcurs(data_json)`
   - Salvează în BD
   - Generează document Word
   - Afișează rezultat

## 💡 Avantaje Arhitectură JSON

✅ **Separare responsabilități** - Frontend (UI) ↔ Backend (logică/documente)  
✅ **Scalabilitate** - Ușor de extins cu noi tipuri de documente  
✅ **Testabilitate** - Backend poate fi testat independent  
✅ **Flexibilitate** - JSON poate fi salvat, logat, trimis în rețea  
✅ **Organizare** - Documente separate per firmă  
✅ **Audit trail** - Toate datele în JSON pot fi loggate  

## 🔜 Next Steps

- [ ] Implementare `salveaza_ordin_deplasare()`
- [ ] Implementare `salveaza_decont_cheltuieli()`
- [ ] Implementare `salveaza_dispozitie_plata()`
- [ ] Adăugare logging pentru audit trail
- [ ] Compilare .exe cu PyInstaller
