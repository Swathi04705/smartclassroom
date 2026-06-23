import os
import pandas as pd
import matplotlib
# Set non-interactive backend to prevent Streamlit crashes
matplotlib.use('Agg') 
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import io
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet

def generate_pdf(session_id, df, saved_faces):
    pdf_path = f"emotion_analytics_{session_id}.pdf"
    doc = SimpleDocTemplate(pdf_path, pagesize=letter)
    elements = []
    styles = getSampleStyleSheet()

    if df.empty:
        elements.append(Paragraph("No emotion data recorded for this session.", styles['Normal']))
        doc.build(elements)
        return pdf_path

    students = df['id'].unique()

    for student_id in students:
        student_df = df[df['id'] == student_id].copy()

        # Separator
        elements.append(Spacer(1, 10))
        bg_table = Table([['']], colWidths=[450], rowHeights=20)
        bg_table.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), colors.lightgrey)]))
        elements.append(bg_table)

        # Header
        header = Paragraph(f"<b>Student ID: {student_id}</b>", styles['Heading2'])
        elements.append(header)
        elements.append(Spacer(1, 10))

        # --- ROBUST IMAGE LOOKUP ---
        # Try finding the ID as the original type, then as a string, then as an int
        face_path = saved_faces.get(student_id)
        if not face_path:
            face_path = saved_faces.get(str(student_id))
        if not face_path:
            try:
                face_path = saved_faces.get(int(student_id))
            except:
                pass

        # Draw Image
        if face_path and os.path.exists(face_path):
            try:
                # Keep aspect ratio roughly square
                face_img = Image(face_path, width=120, height=120)
                elements.append(face_img)
            except Exception as e:
                print(f"Image error: {e}")
                elements.append(Paragraph("(Image file corrupted)", styles['Normal']))
        else:
            elements.append(Paragraph("(No face image captured)", styles['Normal']))
        
        elements.append(Spacer(1, 10))
        # ---------------------------

        # Charts Logic
        emotion_counts = student_df['emotion'].value_counts()
        total = emotion_counts.sum()

        # 1. Pie Chart
        pie_buf = io.BytesIO()
        fig1, ax1 = plt.subplots(figsize=(4, 3))
        ax1.pie(emotion_counts, labels=emotion_counts.index, autopct='%1.1f%%', startangle=90)
        ax1.set_title("Time Spent in Each Emotion")
        plt.tight_layout()
        plt.savefig(pie_buf, format='png')
        plt.close(fig1)
        pie_buf.seek(0)

        # 2. Bar Chart
        bar_buf = io.BytesIO()
        fig2, ax2 = plt.subplots(figsize=(4, 3))
        emotion_counts.plot(kind='bar', ax=ax2, color='lightcoral')
        ax2.set_xlabel("Emotion")
        ax2.set_ylabel("Frames")
        plt.tight_layout()
        plt.savefig(bar_buf, format='png')
        plt.close(fig2)
        bar_buf.seek(0)

        # Add Charts side-by-side
        chart_table = Table([[Image(pie_buf, width=200, height=150), Image(bar_buf, width=200, height=150)]])
        elements.append(chart_table)
        elements.append(Spacer(1, 10))

        # Insights
        bored_time = emotion_counts.get('bored', 0)
        if bored_time / total > 0.25:
            elements.append(Paragraph("📌 <b>Insight:</b> High boredom detected.", styles['Normal']))
        else:
            elements.append(Paragraph("✅ <b>Insight:</b> Student appears engaged.", styles['Normal']))

    try:
        doc.build(elements)
        return pdf_path
    except Exception as e:
        print(f"PDF Generation Error: {e}")
        return None

def generate_bored_students_pdf(session_id, bored_ids, saved_faces):
    # Reuse similar logic if needed, or keep your existing function
    return None