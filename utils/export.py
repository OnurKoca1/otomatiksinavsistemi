from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from datetime import datetime

def export_to_pdf(exams):
    """Sınav programını PDF olarak dışa aktar"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    story = []
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#1a237e'),
        spaceAfter=30,
        alignment=1  # Center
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
        alignment=1
    )
    date_text = Paragraph(f"Oluşturulma Tarihi: {datetime.now().strftime('%d.%m.%Y %H:%M')}", date_style)
    story.append(date_text)
    story.append(Spacer(1, 0.3*inch))
    
    # Tablo verileri
    data = [['Tarih', 'Saat', 'Ders Kodu', 'Ders Adı', 'Derslik', 'Süre']]
    
    for exam in exams:
        course = exam.course
        classroom = exam.classroom
        duration = (datetime.combine(datetime.today(), exam.end_time) - 
                   datetime.combine(datetime.today(), exam.exam_time)).total_seconds() / 60
        
        data.append([
            exam.exam_date.strftime('%d.%m.%Y'),
            exam.exam_time.strftime('%H:%M'),
            course.code,
            course.name[:30] + '...' if len(course.name) > 30 else course.name,
            classroom.name,
            f"{int(duration)} dk"
        ])
    
    # Tablo oluştur
    table = Table(data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a237e')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
    ]))
    
    story.append(table)
    
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()

def export_to_excel(exams):
    """Sınav programını Excel olarak dışa aktar"""
    wb = Workbook()
    ws = wb.active
    ws.title = "Sınav Programı"
    
    # Başlık satırı
    headers = ['Tarih', 'Saat', 'Bitiş Saati', 'Ders Kodu', 'Ders Adı', 'Bölüm', 'Öğretim Üyesi', 'Derslik', 'Kapasite', 'Öğrenci Sayısı', 'Süre (dk)']
    ws.append(headers)
    
    # Başlık stilini ayarla
    header_fill = PatternFill(start_color="1a237e", end_color="1a237e", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=11)
    
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center')
    
    # Veri satırları
    for exam in exams:
        course = exam.course
        classroom = exam.classroom
        duration = (datetime.combine(datetime.today(), exam.end_time) - 
                   datetime.combine(datetime.today(), exam.exam_time)).total_seconds() / 60
        
        instructor_name = course.instructor.user.full_name if course.instructor and course.instructor.user else 'N/A'
        department_name = course.department.name if course.department else 'N/A'
        
        ws.append([
            exam.exam_date.strftime('%d.%m.%Y'),
            exam.exam_time.strftime('%H:%M'),
            exam.end_time.strftime('%H:%M'),
            course.code,
            course.name,
            department_name,
            instructor_name,
            classroom.name,
            classroom.capacity,
            course.student_count,
            int(duration)
        ])
    
    # Sütun genişliklerini ayarla
    column_widths = [12, 8, 8, 12, 30, 20, 25, 12, 10, 12, 10]
    for i, width in enumerate(column_widths, 1):
        ws.column_dimensions[chr(64 + i)].width = width
    
    # Hücre hizalaması
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(horizontal='center', vertical='center')
    
    # Dosyayı buffer'a yaz
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()





