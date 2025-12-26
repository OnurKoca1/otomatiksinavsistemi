"""
Dışa Aktarma Modülü
PDF: Türkçe karakter desteği ile liste formatı
Excel: Takvim görünümü (saat x tarih matrisi)
"""
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from datetime import datetime
from collections import defaultdict
import os
import platform

def _register_turkish_font():
    """Türkçe karakter desteği için sistem fontunu kaydet (Arial veya Helvetica)"""
    font_name = 'Helvetica'  # Varsayılan
    font_paths = []
    
    if platform.system() == 'Windows':
        # Windows'ta Arial font yolları
        font_paths = [
            r'C:\Windows\Fonts\arial.ttf',
            r'C:\Windows\Fonts\ARIAL.TTF',
        ]
    elif platform.system() == 'Linux':
        # Linux'ta DejaVu Sans
        font_paths = [
            '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
            '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf',
        ]
    elif platform.system() == 'Darwin':  # macOS
        font_paths = [
            '/Library/Fonts/Arial.ttf',
            '/System/Library/Fonts/Supplemental/Arial.ttf',
        ]
    
    # Font dosyasını bul ve yükle
    for font_path in font_paths:
        if os.path.exists(font_path):
            try:
                pdfmetrics.registerFont(TTFont('Arial', font_path))
                return 'Arial'
            except Exception:
                continue
    
    return font_name  # Font bulunamazsa Helvetica kullan

def export_to_pdf(exams):
    """Sınav programını PDF olarak dışa aktar"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    story = []
    
    # Türkçe font kaydet
    font_name = _register_turkish_font()
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#1a237e'),
        spaceAfter=30,
        alignment=1,  # Center
        fontName=font_name
    )
    
    # Başlık
    title = Paragraph("Sınav Programı", title_style)
    story.append(title)
    story.append(Spacer(1, 0.2*inch))
    
    # Tarih bilgisi
    date_style = ParagraphStyle(
        'DateStyle',
        parent=styles['Normal'],
        fontSize=10,
        alignment=1,
        fontName=font_name
    )
    date_text = Paragraph(f"Oluşturulma Tarihi: {datetime.now().strftime('%d.%m.%Y %H:%M')}", date_style)
    story.append(date_text)
    story.append(Spacer(1, 0.3*inch))
    
    # Tablo verileri - Paragraph kullanarak Türkçe karakter desteği
    header_style = ParagraphStyle('Header', fontSize=10, fontName=font_name, textColor=colors.white)
    cell_style = ParagraphStyle('Cell', fontSize=9, fontName=font_name)
    
    header_data = [
        Paragraph('Tarih', header_style),
        Paragraph('Saat', header_style),
        Paragraph('Ders Kodu', header_style),
        Paragraph('Ders Adı', header_style),
        Paragraph('Derslik', header_style),
        Paragraph('Süre', header_style)
    ]
    data = [header_data]
    
    for exam in exams:
        course = exam.course
        classroom = exam.classroom
        duration = (datetime.combine(datetime.today(), exam.end_time) - 
                   datetime.combine(datetime.today(), exam.exam_time)).total_seconds() / 60
        
        course_name = course.name[:30] + '...' if len(course.name) > 30 else course.name
        
        data.append([
            Paragraph(exam.exam_date.strftime('%d.%m.%Y'), cell_style),
            Paragraph(exam.exam_time.strftime('%H:%M'), cell_style),
            Paragraph(course.code, cell_style),
            Paragraph(course_name, cell_style),
            Paragraph(classroom.name, cell_style),
            Paragraph(f"{int(duration)} dk", cell_style)
        ])
    
    # Tablo oluştur
    table = Table(data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a237e')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('TOPPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 1), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
    ]))
    
    story.append(table)
    
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()

def export_to_excel(exams):
    """Sınav programını Excel olarak takvim görünümünde dışa aktar"""
    wb = Workbook()
    ws = wb.active
    ws.title = "Sınav Programı"
    
    if not exams:
        # Boş durumda basit bir mesaj ekle
        ws['A1'] = "Sınav bulunamadı"
        buffer = BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        return buffer.getvalue()
    
    # Tarihleri topla ve sırala
    dates = sorted(set(exam.exam_date for exam in exams))
    
    # Sınavları saat ve tarihe göre grupla
    calendar_data = defaultdict(lambda: defaultdict(list))
    for exam in exams:
        hour = exam.exam_time.hour
        date = exam.exam_date
        calendar_data[hour][date].append(exam)
    
    # Başlık satırı oluştur
    header_row = ['Saat']
    day_names = {
        'Monday': 'Pzt', 'Tuesday': 'Sal', 'Wednesday': 'Çar',
        'Thursday': 'Per', 'Friday': 'Cum', 'Saturday': 'Cmt', 'Sunday': 'Paz'
    }
    
    for date in dates:
        day_name = day_names.get(date.strftime('%A'), '')
        header_row.append(f"{date.strftime('%d.%m')}\n{day_name}")
    
    ws.append(header_row)
    
    # Başlık stilini ayarla
    header_fill = PatternFill(start_color="1a237e", end_color="1a237e", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=10)
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        cell.border = border
    
    # Saat sütununu genişlet
    ws.column_dimensions['A'].width = 10
    
    # Her saat için satır oluştur (8:00 - 17:00)
    for hour in range(8, 18):
        row = [f"{hour:02d}:00"]
        max_exams_in_row = 0
        
        for date in dates:
            exams_at_slot = calendar_data[hour].get(date, [])
            
            if exams_at_slot:
                # Birden fazla sınav varsa birleştir
                exam_texts = []
                for idx, exam in enumerate(exams_at_slot, 1):
                    course = exam.course
                    # Her sınav için kompakt format
                    if len(exams_at_slot) > 1:
                        # Birden fazla sınav varsa numara ve ayırıcı ekle
                        exam_text = f"● {course.code}\n{course.name[:22]}{'...' if len(course.name) > 22 else ''}\n{exam.classroom.name} | {exam.exam_time.strftime('%H:%M')}-{exam.end_time.strftime('%H:%M')}"
                    else:
                        # Tek sınav varsa numara yok
                        exam_text = f"{course.code}\n{course.name[:24]}{'...' if len(course.name) > 24 else ''}\n{exam.classroom.name}\n{exam.exam_time.strftime('%H:%M')}-{exam.end_time.strftime('%H:%M')}"
                    exam_texts.append(exam_text)
                
                # Sınavlar arasında belirgin ayırıcı
                if len(exams_at_slot) > 1:
                    separator = "\n" + "─" * 20 + "\n"
                    cell_value = separator.join(exam_texts)
                else:
                    cell_value = exam_texts[0]
                
                max_exams_in_row = max(max_exams_in_row, len(exams_at_slot))
            else:
                cell_value = ""
            
            row.append(cell_value)
        
        ws.append(row)
        
        # Satır yüksekliğini dinamik ayarla (sınav sayısına göre)
        if max_exams_in_row > 0:
            base_height = 50
            additional_height = max_exams_in_row * 50
            ws.row_dimensions[ws.max_row].height = base_height + additional_height
        else:
            ws.row_dimensions[ws.max_row].height = 30
    
    # Tarih sütunlarının genişliğini ayarla
    for col_idx in range(2, len(dates) + 2):
        col_letter = get_column_letter(col_idx)
        ws.column_dimensions[col_letter].width = 20
    
    # Hücre stillerini ayarla
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        for cell in row:
            cell.alignment = Alignment(horizontal='center', vertical='top', wrap_text=True)
            cell.border = border
            
            # Saat sütunu için özel stil
            if cell.column == 1:
                cell.fill = PatternFill(start_color="f8f9fa", end_color="f8f9fa", fill_type="solid")
                cell.font = Font(bold=True, size=10)
            # Sınav içeren hücreler için renk
            elif cell.value and cell.column > 1:
                cell.fill = PatternFill(start_color="e3f2fd", end_color="e3f2fd", fill_type="solid")
                # Birden fazla sınav varsa font biraz daha küçük
                exam_count = cell.value.count("●") if "●" in str(cell.value) else (1 if cell.value else 0)
                if exam_count > 1:
                    cell.font = Font(size=8)
                else:
                    cell.font = Font(size=9)
    
    # Dosyayı buffer'a yaz
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()





