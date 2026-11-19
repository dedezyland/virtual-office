import os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

def generate_ebook():
    pdf_path = "D:/virtual-office/ebook_ai_properti.pdf"
    doc = SimpleDocTemplate(pdf_path, pagesize=A4, rightMargin=54, leftMargin=54, topMargin=54, bottomMargin=54)
    
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'CoverTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=26,
        leading=32,
        textColor=colors.HexColor("#1A365D"),
        alignment=1,
        spaceAfter=20
    )
    
    subtitle_style = ParagraphStyle(
        'CoverSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=14,
        leading=18,
        textColor=colors.HexColor("#4A5568"),
        alignment=1,
        spaceAfter=40
    )
    
    h1_style = ParagraphStyle(
        'H1',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=20,
        textColor=colors.HexColor("#2B6CB0"),
        spaceBefore=15,
        spaceAfter=8
    )
    
    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=11,
        leading=16,
        textColor=colors.HexColor("#2D3748"),
        spaceAfter=8
    )

    story = []

    # --- COVER PAGE ---
    story.append(Spacer(1, 80))
    story.append(Paragraph("THE AI REAL ESTATE EDGE", title_style))
    story.append(Paragraph("Transformasi Agen Tradisional Menjadi Mesin Closing Modern di Era Artificial Intelligence", subtitle_style))
    story.append(Spacer(1, 100))
    
    # --- CHAPTER: THE NEW REALITY ---
    story.append(Paragraph("MENGAPA AGEN PROPERTI BIASA AKAN SEGERA HILANG", h1_style))
    story.append(Paragraph("Dunia properti sedang mengalami pergeseran tektonik. Klien Anda tidak lagi mencari agen yang hanya 'menemani'. Mereka mencari agen yang mampu memberikan analisis presisi, respons instan, dan solusi cerdas dalam hitungan detik. Jika Anda masih membuang 5 jam sehari untuk hal administratif, Anda bukan sedang bekerja—Anda sedang tertinggal.", body_style))
    
    # --- CHAPTER: THE AI ADVANTAGE ---
    story.append(Paragraph("SENJATA RAHASIA AGEN MODERN", h1_style))
    story.append(Paragraph("Ebook ini bukan tentang teknologi yang rumit. Ini tentang bagaimana Anda bisa menguasai 'AI Edge' untuk:", body_style))
    story.append(Paragraph("• <b>Magnet Prospek 24/7:</b> Biarkan asisten AI Anda melayani pertanyaan klien saat Anda tidur.", body_style))
    story.append(Paragraph("• <b>Konten yang Menghipnotis:</b> Ubah daftar properti biasa menjadi deskripsi yang membuat klien langsung ingin survei.", body_style))
    story.append(Paragraph("• <b>Dominasi Data:</b> Prediksi tren pasar sebelum kompetitor Anda menyadarinya.", body_style))
    
    story.append(Spacer(1, 20))
    story.append(Paragraph("Jadilah agen yang tidak hanya bertahan, tapi menguasai pasar.", h1_style))
    story.append(Paragraph("Sudah saatnya Anda berhenti bekerja lebih keras, dan mulai bekerja lebih cerdas.", body_style))


    doc.build(story)
    print("PDF successfully generated.")

if __name__ == '__main__':
    generate_ebook()