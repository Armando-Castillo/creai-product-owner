"""
AI Receipt Scanner - WhatsApp-Style Chatbot
Extracts structured data from receipts using Google Gemini 2.5 Flash Vision API
"""

import streamlit as st
import json
import io
from typing import Dict, Tuple, Optional
from datetime import datetime
import pandas as pd
from PIL import Image
import google.generativeai as genai
from pypdf import PdfReader
import time

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

st.set_page_config(
    page_title="Receipt Scanner Bot",
    page_icon="🧾",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# ============================================================================
# CUSTOM CSS STYLING (NO GRADIENTS - SOLID FILLS ONLY)
# ============================================================================

def load_custom_css():
    """Inject custom CSS for WhatsApp-style chat interface"""
    st.markdown("""
        <style>
        /* Hide Streamlit branding */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        .stDeployButton {visibility: hidden;}

        /* Reset padding */
        .main .block-container {
            padding-top: 3rem;
            padding-bottom: 10rem;
            max-width: 800px;
        }

        /* Chat Header - Solid Blue */
        .chat-header {
            background: #1062FE;
            color: white;
            padding: 20px;
            border-radius: 0;
            margin: -3rem -1rem 2rem -1rem;
            text-align: center;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }

        .chat-header h1 {
            margin: 0;
            font-size: 24px;
            font-weight: 600;
        }

        .chat-header p {
            margin: 5px 0 0 0;
            font-size: 14px;
            opacity: 0.9;
        }

        /* Chat Messages Container */
        .chat-messages {
            margin-bottom: 2rem;
        }

        /* Message Bubble Base */
        .message {
            margin: 15px 0;
            display: flex;
            flex-direction: column;
        }

        /* Bot Message - Left */
        .message.bot {
            align-items: flex-start;
        }

        /* User Message - Right */
        .message.user {
            align-items: flex-end;
        }

        /* Bot Bubble - Solid Light Blue */
        .bubble.bot {
            background: #D6E4FF;
            color: #333;
            padding: 12px 16px;
            border-radius: 15px 15px 15px 5px;
            max-width: 75%;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
            word-wrap: break-word;
            font-size: 15px;
            line-height: 1.5;
        }

        /* User Bubble - Solid Light Green */
        .bubble.user {
            background: #CFF4A3;
            color: #333;
            padding: 12px 16px;
            border-radius: 15px 15px 5px 15px;
            max-width: 75%;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
            word-wrap: break-word;
            font-size: 15px;
            line-height: 1.5;
        }

        /* Timestamp */
        .timestamp {
            font-size: 11px;
            color: #999;
            margin: 4px 10px 0 10px;
            font-style: italic;
        }

        /* Typing Indicator */
        .typing {
            display: flex;
            gap: 6px;
            padding: 15px 20px;
            align-items: center;
        }

        .typing-text {
            font-size: 14px;
            font-style: italic;
            color: #666;
            margin-right: 5px;
        }

        .dot {
            width: 8px;
            height: 8px;
            background: #1062FE;
            border-radius: 50%;
            animation: bounce 1.4s infinite;
        }

        .dot:nth-child(2) { animation-delay: 0.2s; }
        .dot:nth-child(3) { animation-delay: 0.4s; }

        @keyframes bounce {
            0%, 60%, 100% { transform: translateY(0); opacity: 0.4; }
            30% { transform: translateY(-10px); opacity: 1; }
        }

        /* Receipt Data Styling */
        .receipt-data {
            margin: 10px 0;
        }

        .receipt-field {
            margin: 8px 0;
            line-height: 1.6;
        }

        .receipt-field strong {
            color: #1062FE;
            font-weight: 600;
        }

        /* File Uploader Styling */
        .stFileUploader {
            margin-top: 2rem;
        }

        [data-testid="stFileUploader"] {
            background: white;
            border: 2px dashed #1062FE;
            border-radius: 12px;
            padding: 20px;
        }

        [data-testid="stFileUploader"] label {
            font-size: 16px !important;
            font-weight: 600 !important;
            color: #1062FE !important;
        }

        /* Download Buttons - Solid Green */
        .download-buttons {
            margin-top: 15px;
            display: flex;
            gap: 10px;
        }

        .stDownloadButton > button {
            background: #0CAB67 !important;
            color: white !important;
            border: none !important;
            border-radius: 8px !important;
            padding: 8px 20px !important;
            font-weight: 600 !important;
            font-size: 14px !important;
        }

        .stDownloadButton > button:hover {
            background: #0A8F56 !important;
        }

        /* Welcome Message */
        .welcome {
            text-align: center;
            color: #666;
            font-style: italic;
            padding: 10px;
        }

        /* Success/Error Styles */
        .success-icon {
            color: #0CAB67;
            font-size: 20px;
        }

        .error-icon {
            color: #FF4B4B;
            font-size: 20px;
        }

        /* Scrollbar */
        ::-webkit-scrollbar {
            width: 8px;
        }

        ::-webkit-scrollbar-track {
            background: #f1f1f1;
        }

        ::-webkit-scrollbar-thumb {
            background: #1062FE;
            border-radius: 4px;
        }

        ::-webkit-scrollbar-thumb:hover {
            background: #0D4FCC;
        }

        /* Spacing */
        .spacer {
            height: 20px;
        }
        </style>
    """, unsafe_allow_html=True)

# ============================================================================
# SYSTEM PROMPT FOR GEMINI
# ============================================================================

SYSTEM_PROMPT = """Eres un analista de facturación experto especializado en OCR visual. Extrae del documento adjunto los siguientes campos en formato JSON estricto. Si un campo es ilegible o no existe, usa `null` para ese valor, pero no inventes información.

{
  "fecha_pago": "DD/MM/YYYY",
  "monto_total": número_flotante (solo el número, sin símbolos de moneda),
  "numero_referencia": "string",
  "banco_emisor": "string",
  "status": "Validado por IA" | "error",
  "resumen_corto": "Una frase muy breve describiendo el comprobante (ej: 'Pago de servicios de AWS')"
}

Si el documento es totalmente ilegible o no es un comprobante, devuelve `{"status": "error"}`. No incluyas ningún texto fuera del bloque JSON."""

# ============================================================================
# HELPER FUNCTIONS (GEMINI API)
# ============================================================================

def prepare_image_for_gemini(image_bytes: bytes, mime_type: str) -> Dict:
    """Prepare image data for Gemini API"""
    return {
        "mime_type": mime_type,
        "data": image_bytes
    }


def encode_file_for_gemini(uploaded_file) -> Tuple[Optional[Dict], Optional[str]]:
    """Convert uploaded file for Gemini API"""
    try:
        file_bytes = uploaded_file.read()
        file_type = uploaded_file.name.split('.')[-1].lower()
        mime_type = uploaded_file.type

        if file_type == 'pdf':
            try:
                from pdf2image import convert_from_bytes
                images = convert_from_bytes(file_bytes, first_page=1, last_page=1)
                if images:
                    img_byte_arr = io.BytesIO()
                    images[0].save(img_byte_arr, format='PNG')
                    return prepare_image_for_gemini(img_byte_arr.getvalue(), 'image/png'), None
            except:
                pass
            return prepare_image_for_gemini(file_bytes, 'application/pdf'), None
        else:
            return prepare_image_for_gemini(file_bytes, mime_type), None

    except Exception as e:
        return None, f"Error encoding file: {str(e)}"


def analyze_receipt_with_gemini(image_data: Dict) -> Optional[Dict]:
    """Send receipt image to Gemini API for analysis"""
    try:
        api_key = st.secrets.get("GEMINI_API_KEY") or st.secrets.get("GOOGLE_API_KEY")
        if not api_key:
            return {'status': 'error', 'message': 'API key not found in secrets'}

        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.5-flash')

        image_part = {
            'mime_type': image_data['mime_type'],
            'data': image_data['data']
        }

        response = model.generate_content([image_part, SYSTEM_PROMPT])
        response_text = response.text

        # Parse JSON from response
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0].strip()

        return json.loads(response_text)

    except Exception as e:
        return {'status': 'error', 'message': str(e)}


def create_download_data(data: Dict, file_format: str) -> Tuple[bytes, str, str]:
    """Prepare data for download"""
    if file_format == 'json':
        json_str = json.dumps(data, indent=2, ensure_ascii=False)
        return json_str.encode('utf-8'), 'application/json', 'receipt_data.json'
    elif file_format == 'csv':
        df = pd.DataFrame([data])
        csv_str = df.to_csv(index=False)
        return csv_str.encode('utf-8'), 'text/csv', 'receipt_data.csv'

# ============================================================================
# UI COMPONENTS
# ============================================================================

def render_message(message: Dict, index: int):
    """Render a chat message"""
    role = message['role']
    content = message['content']
    timestamp = message['timestamp'].strftime('%I:%M %p')
    msg_type = message.get('type', 'text')

    if role == 'bot':
        st.markdown(f"""
            <div class="message bot">
                <div class="bubble bot">{content}</div>
                <div class="timestamp">{timestamp}</div>
            </div>
        """, unsafe_allow_html=True)

        # Add download buttons for receipt results
        if msg_type == 'receipt_result' and 'data' in message:
            col1, col2, col3 = st.columns([1, 1, 3])
            with col1:
                json_bytes, json_mime, json_filename = create_download_data(message['data'], 'json')
                st.download_button(
                    label="📥 JSON",
                    data=json_bytes,
                    file_name=json_filename,
                    mime=json_mime,
                    key=f"json_{index}"
                )
            with col2:
                csv_bytes, csv_mime, csv_filename = create_download_data(message['data'], 'csv')
                st.download_button(
                    label="📥 CSV",
                    data=csv_bytes,
                    file_name=csv_filename,
                    mime=csv_mime,
                    key=f"csv_{index}"
                )

    else:  # user
        st.markdown(f"""
            <div class="message user">
                <div class="bubble user">{content}</div>
                <div class="timestamp">{timestamp}</div>
            </div>
        """, unsafe_allow_html=True)


def show_typing_indicator():
    """Show typing animation"""
    st.markdown("""
        <div class="message bot">
            <div class="bubble bot typing">
                <span class="typing-text">Analyzing</span>
                <span class="dot"></span>
                <span class="dot"></span>
                <span class="dot"></span>
            </div>
        </div>
    """, unsafe_allow_html=True)


def format_receipt_response(data: Dict) -> str:
    """Format extracted receipt data as HTML"""
    monto = data.get('monto_total')
    monto_str = f"${monto:,.2f}" if isinstance(monto, (int, float)) else 'N/A'

    return f"""
    <div class="receipt-data">
        <div class="receipt-field"><span class="success-icon">✅</span> <strong>Receipt Analyzed!</strong></div>
        <div class="spacer"></div>
        <div class="receipt-field"><strong>💵 Amount:</strong> {monto_str}</div>
        <div class="receipt-field"><strong>📅 Date:</strong> {data.get('fecha_pago', 'N/A')}</div>
        <div class="receipt-field"><strong>🏦 Bank:</strong> {data.get('banco_emisor', 'N/A')}</div>
        <div class="receipt-field"><strong>🔢 Reference:</strong> {data.get('numero_referencia', 'N/A')}</div>
        <div class="receipt-field"><strong>📝 Summary:</strong> {data.get('resumen_corto', 'N/A')}</div>
    </div>
    """

# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================

def initialize_session_state():
    """Initialize chat session state"""
    if 'messages' not in st.session_state:
        st.session_state.messages = [{
            'role': 'bot',
            'content': '<div class="welcome">Hello! 👋<br>I\'m your receipt scanner assistant.<br>Upload a receipt below to get started.</div>',
            'timestamp': datetime.now(),
            'type': 'text'
        }]

    if 'last_file_name' not in st.session_state:
        st.session_state.last_file_name = None

# ============================================================================
# MAIN APPLICATION
# ============================================================================

def main():
    """Main application logic"""

    # Load CSS
    load_custom_css()

    # Initialize session
    initialize_session_state()

    # Header
    st.markdown("""
        <div class="chat-header">
            <h1>🧾 Receipt Scanner Bot</h1>
            <p>Powered by Google Gemini 2.5 Flash</p>
        </div>
    """, unsafe_allow_html=True)

    # Chat messages
    st.markdown('<div class="chat-messages">', unsafe_allow_html=True)

    for idx, message in enumerate(st.session_state.messages):
        render_message(message, idx)

    st.markdown('</div>', unsafe_allow_html=True)

    # File uploader
    st.markdown("---")
    uploaded_file = st.file_uploader(
        "📎 Click here to upload a receipt (JPG, PNG, or PDF)",
        type=["jpg", "jpeg", "png", "pdf"],
        key="file_uploader"
    )

    # Process file upload
    if uploaded_file is not None:
        # Check if this is a new file
        if st.session_state.last_file_name != uploaded_file.name:
            st.session_state.last_file_name = uploaded_file.name

            # Add user message
            st.session_state.messages.append({
                'role': 'user',
                'content': f'📎 Uploaded: <strong>{uploaded_file.name}</strong>',
                'timestamp': datetime.now(),
                'type': 'file'
            })

            # Show typing indicator
            show_typing_indicator()

            # Process the file
            with st.spinner(""):
                image_data, error = encode_file_for_gemini(uploaded_file)

                if image_data:
                    result = analyze_receipt_with_gemini(image_data)

                    if result and result.get('status') == 'Validado por IA':
                        # Success - format response
                        response_content = format_receipt_response(result)
                        st.session_state.messages.append({
                            'role': 'bot',
                            'content': response_content,
                            'timestamp': datetime.now(),
                            'type': 'receipt_result',
                            'data': result
                        })
                    else:
                        # Error from AI
                        error_msg = result.get('message', 'Could not process receipt') if result else 'Processing failed'
                        st.session_state.messages.append({
                            'role': 'bot',
                            'content': f'<span class="error-icon">❌</span> <strong>Sorry, I couldn\'t read this receipt.</strong><br><br>Error: {error_msg}<br><br>Please try uploading a clearer image.',
                            'timestamp': datetime.now(),
                            'type': 'error'
                        })
                else:
                    # File encoding error
                    st.session_state.messages.append({
                        'role': 'bot',
                        'content': f'<span class="error-icon">❌</span> <strong>File processing error:</strong><br><br>{error}',
                        'timestamp': datetime.now(),
                        'type': 'error'
                    })

                # Rerun to show results
                st.rerun()


# ============================================================================
# APPLICATION ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    main()
