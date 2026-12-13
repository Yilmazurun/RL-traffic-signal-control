"""final_rapor.docx: Word ile icindekiler/listeler/alanlari gunceller, kaydeder ve PDF uretir.

Microsoft Word ve pywin32 gerekir.
  python rapor_kaynaklari/final_rapor_pdf.py
"""
from pathlib import Path

import win32com.client

BURASI = Path(__file__).resolve().parent
DOCX = BURASI / "final_rapor.docx"
PDF = BURASI / "final_rapor.pdf"

word = win32com.client.DispatchEx("Word.Application")
word.Visible = False
word.DisplayAlerts = 0
try:
    d = word.Documents.Open(str(DOCX))
    for _ in range(2):  # sayfa numaralari icindekiler eklenince kayar; iki tur
        d.Fields.Update()
        for i in range(1, d.TablesOfContents.Count + 1):
            d.TablesOfContents(i).Update()
    d.Save()
    d.ExportAsFixedFormat(str(PDF), 17)  # wdExportFormatPDF
    print("sayfa:", d.ComputeStatistics(2))
    d.Close(False)
finally:
    word.Quit()
print("yazildi:", PDF)
