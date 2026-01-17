from fpdf import FPDF
from datetime import datetime

class MedicalReport(FPDF):
    def header(self):
        # Logo/Header area with gradient effect simulation
        self.set_fill_color(26, 41, 64)  # Dark blue background
        self.rect(0, 0, 210, 40, 'F')
        
        # Title
        self.set_text_color(255, 255, 255)
        self.set_font('Arial', 'B', 24)
        self.set_y(12)
        self.cell(0, 10, 'MediScan AI', ln=True, align='L')
        
        self.set_font('Arial', '', 10)
        self.set_text_color(148, 163, 184)
        self.cell(0, 5, 'Advanced Medical Imaging Diagnostics', ln=True, align='L')
        
        # Reset text color for body
        self.set_text_color(0, 0, 0)
        self.ln(15)
    
    def footer(self):
        self.set_y(-20)
        self.set_font('Arial', 'I', 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 5, f'Page {self.page_no()}', align='C', ln=True)
        self.cell(0, 5, f'Generated on {datetime.now().strftime("%Y-%m-%d at %H:%M:%S")}', align='C')
        self.set_text_color(0, 0, 0)
    
    def section_title(self, title, icon=''):
        self.set_fill_color(102, 126, 234)  # Purple accent
        self.set_text_color(255, 255, 255)
        self.set_font('Arial', 'B', 14)
        self.cell(0, 10, f'{icon} {title}', ln=True, fill=True)
        self.set_text_color(0, 0, 0)
        self.ln(3)
    
    def info_box(self, label, value, color_r=240, color_g=240, color_b=240):
        self.set_fill_color(color_r, color_g, color_b)
        self.set_font('Arial', 'B', 10)
        self.cell(50, 8, label + ':', fill=True)
        self.set_font('Arial', '', 10)
        self.cell(0, 8, str(value), ln=True, fill=True)
    
    def diagnosis_box(self, result, confidence):
        # Determine color based on result
        if result == "PNEUMONIA":
            bg_color = (254, 226, 226)  # Light red
            border_color = (239, 68, 68)  # Red
            icon = '!'
        else:
            bg_color = (220, 252, 231)  # Light green
            border_color = (34, 197, 94)  # Green
            icon = 'OK'
        
        # Draw colored box
        self.set_fill_color(*bg_color)
        self.set_draw_color(*border_color)
        self.set_margins(15, 10, 15)
        self.set_line_width(1)
        self.rect(self.get_x(), self.get_y(), 190, 25, 'DF')
        
        # Add content
        self.set_font('Arial', 'B', 16)
        self.set_text_color(*border_color)
        current_y = self.get_y()
        self.set_y(current_y + 5)
        self.cell(0, 8, f'[{icon}] DIAGNOSIS: {result}', ln=True, align='C')
        
        
        # Reset colors
        self.set_text_color(0, 0, 0)
        self.set_draw_color(0, 0, 0)
        self.ln(5)


def generate_pdf(result, confidence, explanation, patient_name="N/A", patient_id="N/A"):
    """
    Generate a professional medical diagnostic report
    """
    pdf = MedicalReport()
    pdf.add_page()
    
    # Report Information Header
    pdf.section_title('DIAGNOSTIC REPORT', icon='[+]')
    
    # Patient Information
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 8, 'Patient Information', ln=True)
    pdf.set_font('Arial', '', 10)
    
    pdf.info_box('Patient Name', patient_name, 245, 245, 255)
    pdf.info_box('Patient ID', patient_id, 245, 245, 255)
    pdf.info_box('Examination Date', datetime.now().strftime('%B %d, %Y'), 245, 245, 255)
    pdf.info_box('Examination Type', 'Chest X-Ray Analysis', 245, 245, 255)
    pdf.info_box('Reporting Physician', 'AI Diagnostic System v2.1', 245, 245, 255)
    
    pdf.ln(8)
    
    # Diagnosis Result
    pdf.section_title('DIAGNOSTIC FINDINGS', icon='[*]')
    pdf.diagnosis_box(result, confidence)
    
    # Clinical Interpretation
    pdf.section_title('CLINICAL INTERPRETATION', icon='[ANALYSIS]')
    
    # Handle Unicode and format explanation
    clean_explanation = explanation.encode('latin-1', 'replace').decode('latin-1')
    
    pdf.set_font('Arial', '', 10)
    pdf.multi_cell(0, 6, clean_explanation)
    pdf.ln(5)
    
    # Recommendations
    pdf.section_title('RECOMMENDATIONS', icon='[>]')
    
    pdf.set_font('Arial', '', 10)
    if result == "PNEUMONIA":
        recommendations = [
            "1. Immediate consultation with a pulmonologist or cardiologist recommended",
            "2. Follow-up chest X-ray in 2-4 weeks to monitor progression",
            "3. Complete blood count (CBC) and inflammatory markers advised",
            "4. Monitor vital signs including oxygen saturation",
            "5. Consider antibiotic therapy based on clinical presentation"
        ]
    else:
        recommendations = [
            "1. No immediate intervention required based on imaging findings",
            "2. Routine follow-up as per standard care protocol",
            "3. Maintain healthy lifestyle and respiratory hygiene",
            "4. Report any new or worsening symptoms promptly",
            "5. Annual chest X-ray screening if indicated by risk factors"
        ]
    
    for rec in recommendations:
        pdf.multi_cell(0, 6, rec)
    
    pdf.ln(8)
    
    # Important Notes
    pdf.set_fill_color(255, 243, 205)  # Light yellow
    pdf.set_font('Arial', 'B', 10)
    pdf.multi_cell(0, 6, 
        'IMPORTANT DISCLAIMER:\n' +
        'This report is generated by an AI diagnostic system and should be used as a ' +
        'supplementary tool only. All findings must be reviewed and confirmed by a qualified ' +
        'medical professional. This report does not constitute a final medical diagnosis and ' +
        'should not replace clinical judgment.',
        fill=True)
    
    pdf.ln(8)
    
    
    # Digital Signature Area
    pdf.ln(15)
    pdf.set_font('Arial', 'I', 9)
    pdf.set_text_color(128, 128, 128)
    pdf.cell(0, 5, '___________________________________', ln=True)
    pdf.cell(0, 5, 'Digital Report - No physical signature required', ln=True)
    pdf.cell(0, 5, f'Report ID: RPT-{datetime.now().strftime("%Y%m%d%H%M%S")}', ln=True)
    
    # Save PDF
    file_path = "xray_report.pdf"
    pdf.output(file_path)
    return file_path


