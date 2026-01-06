# Structuri JSON pentru Toate Documentele

## 📄 1. FOAIE DE PARCURS

```json
{
  "id_firma": 1,
  "nume_firma": "SC TRANSPORT SRL",
  "numar_inmatriculare": "B-123-ABC",
  "nume_prenume": "Ion Popescu",
  "nume_prenume_s2": "Maria Ionescu",
  "nume_prenume_s3": "Gheorghe Vasilescu",
  "data_plecare": "2026-01-05",
  "ora_plecare": "08:00",
  "data_sosire": "2026-01-05",
  "ora_sosire": "18:00",
  "ruta": "București - Constanța - București",
  "km_parcursi": "450",
  "scop_deplasare": "Transport marfă",
  "observatii": "Fără observații"
}
```

**Placeholder-e generate automat:**
- `{{ID_FOAIE}}` = ID din baza de date
- `{{JUD_CAR}}`, `{{NR_CAR}}`, `{{LETTERS_CAR}}` = din `numar_inmatriculare`
- `{{ZIUA_EMI}}`, `{{LUNA_EI}}` = din `data_plecare`
- `{{LUNA_SOS}}` = din `data_sosire`

---

## 📄 2. ORDIN DE DEPLASARE

```json
{
  "id_firma": 1,
  "nume_firma": "SC TRANSPORT SRL",
  "DENUMIRE_SOCIETATE": "SC TRANSPORT SRL",
  "C_F_SOCIETATE": "RO12345678",
  "R_C_SOCIETATE": "J40/1234/2020",
  "CAPITAL_SOCIETATE": "10000 RON",
  "ADRESA_SOCIETATE": "Str. Exemplu nr. 1, București",
  "TELEFON_SOCIETATE": "0721234567",
  "nume_prenume": "Ion Popescu",
  "functie": "Șofer",
  "DATA_START": "2026-01-05",
  "DATA_STOP": "2026-01-06",
  "TRASEU": "București - Constanța - București",
  "SCOP": "Transport marfă către client XYZ",
  "SUMA_TOTALA_CIFRE": "500.00"
}
```

**Placeholder-e generate automat:**
- `{{NR_ORDIN}}` = `ID_ORDIN/2026`

---

## 📄 3. DECONT DE CHELTUIELI

```json
{
  "id_firma": 1,
  "nume_firma": "SC TRANSPORT SRL",
  "DENUMIRE_SOCIETATE": "SC TRANSPORT SRL",
  "C_F_SOCIETATE": "RO12345678",
  "R_C_SOCIETATE": "J40/1234/2020",
  "CAPITAL_SOCIETATE": "10000 RON",
  "ADRESA_SOCIETATE": "Str. Exemplu nr. 1, București",
  "TELEFON_SOCIETATE": "0721234567",
  "nume_prenume": "Ion Popescu",
  "functie": "Șofer",
  "NR_ORDIN": "1/2026",
  "DATA_START": "2026-01-05",
  "DATA_STOP": "2026-01-06",
  "ORA_PL": "08:00",
  "ORA_SOS": "18:00",
  "cheltuieli": [
    {
      "nr_crt_chelt": "1",
      "data_doc": "2026-01-05",
      "nr_document": "FAC-001",
      "descriere_chelt": "Combustibil",
      "suma_cheltuiala": "300.00",
      "metoda_plata": "Card",
      "moneda": "RON"
    },
    {
      "nr_crt_chelt": "2",
      "data_doc": "2026-01-05",
      "nr_document": "BON-002",
      "descriere_chelt": "Masă",
      "suma_cheltuiala": "50.00",
      "metoda_plata": "Cash",
      "moneda": "RON"
    }
  ],
  "SUMA_TOTALA_CIFRE": "350.00",
  "suma_totala_litere": "trei sute cincizeci lei"
}
```

**Note:**
- Pentru template cu rânduri multiple, fiecare cheltuială va trebui adăugată manual sau template-ul va avea un singur rând
- `{{NR_DECONT}}` = generat automat

---

## 📄 4. DISPOZIȚIE DE PLATĂ

```json
{
  "id_firma": 1,
  "nume_firma": "SC TRANSPORT SRL",
  "DENUMIRE_SOCIETATE": "SC TRANSPORT SRL",
  "C_F_SOCIETATE": "RO12345678",
  "R_C_SOCIETATE": "J40/1234/2020",
  "CAPITAL_SOCIETATE": "10000 RON",
  "ADRESA_SOCIETATE": "Str. Exemplu nr. 1, București",
  "TELEFON_SOCIETATE": "0721234567",
  "nume_prenume": "Ion Popescu",
  "functie": "Șofer",
  "data_disp": "2026-01-05",
  "scop_incasare": "Avans deplasare București - Constanța",
  "SUMA_TOTALA_CIFRE": "500.00",
  "suma_totala_litere": "cinci sute lei"
}
```

**Placeholder-e generate automat:**
- `{{nr_disp}}` = `ID_DISPOZITIE/2026`

---

## 🔄 Flux Complet - Exemplu Foaie Parcurs

### 1. Frontend colectează date:
```python
data_json = {
    'id_firma': self.id_firma,
    'nume_firma': self.firma['DENUMIRE_SOCIETATE'],
    'nume_prenume': self.sofer1_combo.get(),
    'nume_prenume_s2': self.sofer2_combo.get(),
    'nume_prenume_s3': self.sofer3_combo.get(),
    'numar_inmatriculare': self.masina_combo.get(),
    'data_plecare': self.data_plecare_entry.get(),
    'ora_plecare': self.ora_plecare_entry.get(),
    'data_sosire': self.data_sosire_entry.get(),
    'ora_sosire': self.ora_sosire_entry.get(),
    'ruta': self.ruta_entry.get(),
    'km_parcursi': self.km_entry.get(),
}
```

### 2. Trimite către backend:
```python
from document_service import salveaza_foaie_parcurs
rezultat = salveaza_foaie_parcurs(data_json)
```

### 3. Backend procesează:
- Salvează în `firma_1.db` → tabel `FOIAE_PARCURS`
- Creează folder `documente/SC TRANSPORT SRL/Ion Popescu/`
- Generează `Foaie_Parcurs_1_20260105_143022.docx`

### 4. Returnează:
```json
{
  "success": true,
  "message": "Foaia de parcurs a fost salvată și documentul a fost generat cu succes!",
  "id_foaie_parcurs": 1,
  "document_path": "C:\\workspace\\documente\\SC TRANSPORT SRL\\Ion Popescu\\Foaie_Parcurs_1_20260105_143022.docx"
}
```

---

## 📊 Mapare Completă Placeholder → JSON

### Date Firmă (comune pentru toate)
| Placeholder | Câmp JSON | Sursa |
|------------|-----------|-------|
| `{{DENUMIRE_SOCIETATE}}` | DENUMIRE_SOCIETATE | firma dict |
| `{{C_F_SOCIETATE}}` | C_F_SOCIETATE | firma dict |
| `{{R_C_SOCIETATE}}` | R_C_SOCIETATE | firma dict |
| `{{CAPITAL_SOCIETATE}}` | CAPITAL_SOCIETATE | firma dict |
| `{{ADRESA_SOCIETATE}}` | ADRESA_SOCIETATE | firma dict |
| `{{TELEFON_SOCIETATE}}` | TELEFON_SOCIETATE | firma dict |

### Date Specifice
| Document | Placeholders Unice |
|----------|-------------------|
| Foaie Parcurs | ID_FOAIE, JUD_CAR, LETTERS_CAR, NR_CAR, NUME_SOFER1-3, ZIUA_EMI, LUNA_EI, ORA_EMI, LUNA_SOS, ORA_SOS, TRASEU, km_parcursi |
| Ordin | NR_ORDIN, FUNCTIA, DATA_START, DATA_STOP, SCOP |
| Decont | NR_DECONT, nr_crt_chelt, data_doc, nr_document, descriere_chelt, suma_cheltuiala, metoda_plata, moneda |
| Dispoziție | nr_disp, data_disp, scop_incasare |
