import streamlit as st
import numpy as np
from datetime import datetime
from utils.preprocessing import preprocess_xray
from utils.inference import load_model
from utils.gemini import configure_gemini, doctor_explanation
from utils.report import generate_pdf

# ---------- CONFIG ----------
st.set_page_config(
    page_title="MediScan AI | Advanced X-Ray Diagnostics",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- CUSTOM CSS ----------
st.markdown("""
<style>
    /* Main container styling */
    .main {
        background: linear-gradient(135deg, #0a1628 0%, #1a2940 100%);
        color: #ffffff;
    }
    
    /* Header styling */
    .header-container {
        background: rgba(255, 255, 255, 0.03);
        backdrop-filter: blur(10px);
        border-radius: 16px;
        padding: 1rem;
        margin-bottom: 2rem;
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    .main-title {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    
    .subtitle {
        color: #94a3b8;
        font-size: 1.1rem;
    }
    
    
    
    /* Diagnosis card */
    .diagnosis-card {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
        border: 2px solid rgba(102, 126, 234, 0.3);
        border-radius: 16px;
        padding: 2rem;
        margin: 1.5rem 0;
    }
    
    .diagnosis-label {
        font-size: 1.8rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
    }
    
    
    /* Alert styling */
    .alert {
        background: rgba(245, 158, 11, 0.1);
        border-left: 4px solid #f59e0b;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    
    .alert-critical {
        background: rgba(239, 68, 68, 0.1);
        border-left: 4px solid #ef4444;
    }
    
    .alert-success {
        background: rgba(34, 197, 94, 0.1);
        border-left: 4px solid #22c55e;
    }
    
    /* Progress bar */
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.75rem 2rem;
        border-radius: 12px;
        font-weight: 600;
        transition: all 0.3s ease;
        width: 100%;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(102, 126, 234, 0.4);
    }
    
    /* File uploader */
    .uploadedFile {
        background: rgba(255, 255, 255, 0.05);
        border: 2px dashed rgba(102, 126, 234, 0.5);
        border-radius: 12px;
    }
            
    .section-header_consult {
        font-size: 1.5rem;
        font-weight: 600;
        margin: 1.5rem 0 1rem 0;
        color: #6f8fb9;
    }
    
    /* Section headers */
    .section-header {
        font-size: 1.5rem;
        font-weight: 600;
        margin: 1.5rem 0 1rem 0;
        color: #6f8fb9;
    }
    
    /* Image container */
    .image-container {
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
</style>
""", unsafe_allow_html=True)

# ---------- LOAD MODEL ----------
@st.cache_resource
def get_model():
    return load_model("model/chest_xray_pneumonia_model.h5")

model = get_model()

# ---------- CONFIGURE GEMINI ----------
try:
    configure_gemini()
    gemini_available = True
except ValueError:
    gemini_available = False

# ---------- SIDEBAR ----------
with st.sidebar:
    st.markdown("### 🩺 MediScan AI")
    st.markdown("#### About")
    st.info("AI-powered chest X-ray analysis with instant diagnostic support and professional reporting.")
    st.markdown("---")

    st.markdown("#### Patient Information")
    patient_name = st.text_input("Patient Name")
    patient_id = st.text_input("Patient ID", "MB-2026-0117")
    st.markdown("---")

    st.markdown('<h2 class="main-title">❓ Help & Contact</h2>', unsafe_allow_html=True)
    st.info("For technical support, please contact: support@mediscan.ai")
    

# ---------- MAIN CONTENT ----------
with st.container():
    # Header
    st.markdown("""
    <div class="header-container">
        <h1 class="main-title">🩺 X-Ray Diagnostic Analysis</h1>
        <p class="subtitle">Advanced AI-powered medical imaging analysis with real-time results</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Create two columns for layout
    col1, col2 = st.columns([1.2, 1], gap="large")
    
    with col1:
        st.markdown('<p class="section-header">📤 Upload X-Ray Image</p>', unsafe_allow_html=True)
        
        uploaded_file = st.file_uploader(
            "Drag and drop your chest X-ray image here",
            type=["jpg", "jpeg", "png"],
            help="Accepted formats: JPG, JPEG, PNG"
        )
        
        if uploaded_file is not None:
            st.markdown('<div class="image-container">', unsafe_allow_html=True)
            st.image(uploaded_file)
            st.markdown('</div>', unsafe_allow_html=True)
            
    
    with col2:
        if uploaded_file is not None:
            st.markdown('<p class="section-header">🔬 Analysis Results</p>', unsafe_allow_html=True)
            
            # Processing
            with st.spinner("Analyzing X-ray image..."):
                processed = preprocess_xray(uploaded_file)
                prediction = model.predict(processed)[0][0]
                label = "PNEUMONIA" if prediction > 0.5 else "NORMAL"
                confidence = prediction * 100 if label == "PNEUMONIA" else (1 - prediction) * 100
            
            # Diagnosis Card
            st.markdown(f"""
            <div class="diagnosis-card">
                <div class="diagnosis-label">{'⚠️ ' if label == 'PNEUMONIA' else '✓ '}{label}</div>
            </div>
            """, unsafe_allow_html=True)
            
            # Confidence bar
            st.progress(float(confidence / 100))
            
            # Alert based on result
            if label == "PNEUMONIA":
                st.markdown("""
                <div class="alert alert-critical">
                    <strong>⚠️ Immediate Action Required</strong><br>
                    Signs of pneumonia detected. Recommend immediate consultation with a cardiologist.
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown("""
                <div class="alert alert-success">
                    <strong>✓ Normal Findings</strong><br>
                    No immediate abnormalities detected in the lung fields.
                </div>
                """, unsafe_allow_html=True)
            
    
    # Full width section for AI consultation
    if uploaded_file is not None:
        st.markdown('<p class="section-header_consult">🤖 AI Medical Consultation</p>', unsafe_allow_html=True)
        
        if gemini_available:
            with st.spinner("Generating detailed medical explanation..."):
                explanation = doctor_explanation(label, confidence)
            
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown(explanation)
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.warning("⚠️ AI consultation unavailable. Please configure GEMINI_API_KEY.")
            explanation = "AI consultation service is currently unavailable."
        
        # Action Buttons
        st.markdown('<p class="section-header">📄 Generate Report</p>', unsafe_allow_html=True)
        
        col_btn1, col_btn2, col_btn3 = st.columns(3)
        
        with col_btn1:
            if st.button("📥 Generate PDF Report"):
                with st.spinner("Generating professional report..."):
                    pdf_path = generate_pdf(
                        label, 
                        confidence, 
                        explanation,
                        patient_name,
                        patient_id
                    )
                    with open(pdf_path, "rb") as f:
                        st.download_button(
                            "⬇️ Download Report",
                            f,
                            file_name=f"XRay_Report_{patient_id}_{datetime.now().strftime('%Y%m%d')}.pdf",
                            mime="application/pdf"
                        )
        
        
