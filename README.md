# Transport Document Management System

Sistem de management al documentelor de transport pentru companii de transport rutier în România.

## Funcționalități

- **Gestiunea firmelor**: Adăugare, editare, ștergere informații despre companii
- **Gestiunea mașinilor**: Management parc auto (model, număr înmatriculare, RCA, CASCO, ITP)
- **Gestiunea șoferilor**: Evidență șoferi cu funcție și date personale
- **Generare documente**:
  - Foaie de parcurs (cu suport pentru 1-3 șoferi)
  - Ordin de deplasare (câte unul pentru fiecare șofer)
  - Decont cheltuieli (cu adăugare dinamică cheltuieli)
  - Dispoziție de plată

## Tehnologii

- **Python 3.11.9**
- **Tkinter** - interfață grafică
- **SQLite3** - bază de date
- **python-docx** - generare documente Word

## Structură

```
workspace/
├── backend/
│   ├── document_service.py          # Servicii generare documente
│   ├── *.docx                        # Template-uri Word
├── frontend/
│   ├── app.py                        # Aplicația principală
│   ├── date_de_completat_dialog.py  # Dialog completare date
│   └── adauga_cheltuieli_dialog.py  # Dialog adăugare cheltuieli
├── baza de date/
│   ├── firme.db                      # Bază de date principală
│   └── firma_*.db                    # Baze de date per firmă
└── documente/                        # Documente generate (ignorat de git)
```

## Instalare

1. Instalează Python 3.11.9
2. Creează virtual environment:
```bash
python -m venv .venv
.venv\Scripts\activate
```

3. Instalează dependențele:
```bash
pip install python-docx
```

## Utilizare

```bash
cd workspace
python frontend/app.py
```

## Caracteristici tehnice

- Auto-generare ID-uri pentru documente (ID_FOAIE, NR_ORDIN, NR_DECONT)
- Conversie automată numere în cuvinte (română)
- Suport multi-șofer pentru ordine de deplasare
- Calcul automat date derivate (DATA_ORDIN = DATA_START - 1 zi)
- Înlocuire inteligentă placeholder-e în Word (evită probleme cu run splitting)
- Management dinamic cheltuieli cu vizualizare în timp real

## Autor

Creat cu GitHub Copilot
