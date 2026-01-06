"""
Script pentru extragerea tuturor placeholder-elor din template-urile Word
"""
from docx import Document
import os
import re

def extrage_placeholdere_din_text(text):
    """Extrage toate placeholder-ele din format {{placeholder}}"""
    pattern = r'\{\{([^}]+)\}\}'
    return re.findall(pattern, text)

def extrage_placeholdere_din_document(doc_path):
    """Extrage toate placeholder-ele dintr-un document Word"""
    if not os.path.exists(doc_path):
        return None
    
    doc = Document(doc_path)
    placeholdere = set()
    
    # Caută în paragrafe
    for paragraph in doc.paragraphs:
        placeholdere.update(extrage_placeholdere_din_text(paragraph.text))
    
    # Caută în tabele
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    placeholdere.update(extrage_placeholdere_din_text(paragraph.text))
    
    # Caută în header/footer
    for section in doc.sections:
        # Header
        header = section.header
        for paragraph in header.paragraphs:
            placeholdere.update(extrage_placeholdere_din_text(paragraph.text))
        for table in header.tables:
            for row in table.rows:
                for cell in row.cells:
                    for paragraph in cell.paragraphs:
                        placeholdere.update(extrage_placeholdere_din_text(paragraph.text))
        
        # Footer
        footer = section.footer
        for paragraph in footer.paragraphs:
            placeholdere.update(extrage_placeholdere_din_text(paragraph.text))
        for table in footer.tables:
            for row in table.rows:
                for cell in row.cells:
                    for paragraph in cell.paragraphs:
                        placeholdere.update(extrage_placeholdere_din_text(paragraph.text))
    
    return sorted(list(placeholdere))

# Lista fișierelor template
template_files = [
    'Foaie_Parcurs_MATCA.docx',
    'ordin_de_deplasare_delegatie.docx',
    'DECONT_DE_CHELTUIELI.docx',
    'dispozitie_plata.docx'
]

print("=" * 80)
print("EXTRAGERE PLACEHOLDER-E DIN TEMPLATE-URI WORD")
print("=" * 80)

rezultate = {}

for template_file in template_files:
    template_path = os.path.join(os.path.dirname(__file__), template_file)
    
    print(f"\n📄 {template_file}")
    print("-" * 80)
    
    placeholdere = extrage_placeholdere_din_document(template_path)
    
    if placeholdere is None:
        print("   ❌ Fișierul nu a fost găsit!")
        rezultate[template_file] = None
    elif len(placeholdere) == 0:
        print("   ⚠️  Nu au fost găsite placeholder-e!")
        rezultate[template_file] = []
    else:
        print(f"   ✅ Găsite {len(placeholdere)} placeholder-e:")
        for placeholder in placeholdere:
            print(f"      • {{{{{placeholder}}}}}")
        rezultate[template_file] = placeholdere

# Rezumat
print("\n" + "=" * 80)
print("REZUMAT")
print("=" * 80)

for template_file, placeholdere in rezultate.items():
    if placeholdere is None:
        status = "❌ Fișier lipsă"
    elif len(placeholdere) == 0:
        status = "⚠️  Fără placeholder-e"
    else:
        status = f"✅ {len(placeholdere)} placeholder-e"
    
    print(f"{template_file:50} {status}")

# LISTĂ PLACEHOLDER-E UNICE
print("\n" + "=" * 80)
print("PLACEHOLDER-E UNICE (TOATE TEMPLATE-URILE)")
print("=" * 80)

toate_placeholdere = set()
for placeholdere in rezultate.values():
    if placeholdere:
        toate_placeholdere.update(placeholdere)

placeholdere_unice = sorted(list(toate_placeholdere))
print(f"\n📊 Total: {len(placeholdere_unice)} placeholder-e unice\n")

for idx, placeholder in enumerate(placeholdere_unice, 1):
    print(f"{idx:3}. {{{{{placeholder}}}}}")

# Generare JSON pentru documentație
print("\n" + "=" * 80)
print("EXPORT JSON")
print("=" * 80)

import json
rezultate_valide = {k: v for k, v in rezultate.items() if v is not None}
print(json.dumps(rezultate_valide, indent=2, ensure_ascii=False))
