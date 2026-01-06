"""
Script de test pentru document_service.py
Testează salvarea foii de parcurs și generarea documentului
"""
import sys
import os

# Adaugă path-ul către backend
sys.path.append(os.path.dirname(__file__))

from document_service import salveaza_foaie_parcurs
import json

# Date de test
test_data = {
    'id_firma': 1,
    'nume_firma': 'SC TEST TRANSPORT SRL',
    'nume_prenume': 'Ion Popescu',
    'nume_prenume_s2': 'Maria Ionescu',
    'nume_prenume_s3': 'Gheorghe Vasilescu',
    'numar_inmatriculare': 'B-123-ABC',
    'data_plecare': '2026-01-05',
    'ora_plecare': '08:00',
    'data_sosire': '2026-01-05',
    'ora_sosire': '18:00',
    'ruta': 'București - Constanța - București',
    'scop_deplasare': 'Transport marfă către client',
    'observatii': 'Fără observații speciale'
}

print("=" * 60)
print("TEST: Salvare Foaie Parcurs și Generare Document")
print("=" * 60)
print("\nDate de intrare (JSON):")
print(json.dumps(test_data, indent=2, ensure_ascii=False))

print("\n" + "=" * 60)
print("Executare serviciu...")
print("=" * 60)

try:
    rezultat = salveaza_foaie_parcurs(test_data)
    
    print("\nRezultat:")
    print(json.dumps(rezultat, indent=2, ensure_ascii=False))
    
    if rezultat['success']:
        print("\n✅ TEST REUȘIT!")
        print(f"Document generat: {rezultat['document_path']}")
    else:
        print("\n❌ TEST EȘUAT!")
        print(f"Eroare: {rezultat['message']}")
        
except Exception as e:
    print(f"\n❌ EROARE LA EXECUȚIE:")
    print(f"   {str(e)}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
