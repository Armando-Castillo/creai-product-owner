# 🤖🧾 AI Receipt Scanner

Intelligent receipt processing powered by Google Gemini 1.5 Pro. Upload receipt images or PDFs to automatically extract payment details with AI.

## ✨ Features

- 📤 **Multi-format Support**: Upload JPG, PNG, JPEG, or PDF receipts
- 🤖 **AI-Powered OCR**: Uses Google Gemini 1.5 Pro's vision capabilities
- 📊 **Clean UI**: Modern, professional interface with organized data display
- 💾 **Export Options**: Download extracted data as JSON or CSV
- 🔍 **Real-time Preview**: See your receipt in the sidebar while analyzing
- ⚡ **Fast Processing**: Optimized performance with intelligent caching

## 🚀 Quick Start (Local)

### Prerequisites
- Python 3.8 or higher
- Google Gemini API key ([Get one here](https://aistudio.google.com/app/apikey))

### Installation

1. **Clone or download this repository**

2. **Create virtual environment** (recommended)
   ```bash
   python -m venv venv
   source venv/bin/activate  # On macOS/Linux
   # OR
   venv\Scripts\activate  # On Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure API key**
   ```bash
   mkdir -p .streamlit
   echo 'GEMINI_API_KEY = "your-api-key-here"' > .streamlit/secrets.toml
   ```

5. **Run the app**
   ```bash
   streamlit run app.py
   ```

6. **Open your browser** at `http://localhost:8501`

## 🔑 Getting Your Gemini API Key

1. Go to [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy your API key
5. Add it to `.streamlit/secrets.toml`

**Note**: Gemini API has a generous free tier perfect for testing!

## 🌐 Deployment

### Option 1: Streamlit Community Cloud (Recommended - FREE)

1. Push code to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io/)
3. Connect your GitHub repository
4. Add your `GEMINI_API_KEY` in the secrets section
5. Deploy!

Your app will be live at: `https://your-app-name.streamlit.app`

**Secrets format for Streamlit Cloud:**
```toml
GEMINI_API_KEY = "your-api-key-here"
```

### Option 2: Docker

```bash
# Build and run
docker-compose up --build

# Or manually
docker build -t ai-receipt-scanner .
docker run -p 8501:8501 -e GEMINI_API_KEY="your-key" ai-receipt-scanner
```

### Option 3: Heroku

```bash
heroku create your-app-name
heroku config:set GEMINI_API_KEY="your-key"
git push heroku main
```

## 📖 How to Use

1. **Upload a receipt** - Click the upload button and select your receipt (image or PDF)
2. **Preview** - See your receipt in the sidebar
3. **Analyze** - Click "Analyze Receipt" button
4. **Review results** - View extracted data in a clean, organized format
5. **Export** - Download as JSON or CSV if needed

## 🔧 Extracted Data Fields

- **Payment Date**: Date of transaction (DD/MM/YYYY)
- **Total Amount**: Payment amount (numeric)
- **Reference Number**: Transaction reference
- **Issuing Bank**: Name of the bank
- **Summary**: Brief description of the transaction
- **Status**: Validation status from AI

## 📁 Project Structure

```
.
├── app.py                 # Main Streamlit application
├── requirements.txt       # Python dependencies
├── Dockerfile            # Docker configuration
├── docker-compose.yml    # Docker Compose setup
├── Procfile             # Heroku deployment
├── setup.sh             # Heroku setup script
└── .streamlit/
    └── secrets.toml     # API key (not in git)
```

## 🛡️ Security

- API keys are stored in `secrets.toml` (gitignored)
- Never commit your API key to version control
- Use environment variables for production deployments

## 🔍 Troubleshooting

**"API Key not found" error:**
- Make sure `.streamlit/secrets.toml` exists
- Verify the key format: `GEMINI_API_KEY = "your-key..."`
- The app also accepts `GOOGLE_API_KEY` as fallback

**PDF not processing:**
- PDFs are automatically converted to images
- If conversion fails, the app will attempt to send the PDF directly
- For best results, use high-quality PDF scans

**Low accuracy:**
- Use high-resolution images (300 DPI recommended)
- Ensure good lighting and clear text
- Avoid blurry or rotated images
- Make sure text is legible and not too small

**Rate limits:**
- Gemini API free tier: 15 requests per minute
- For production, consider upgrading to paid tier

## 💰 API Costs

**Gemini 1.5 Pro Pricing (as of 2024):**
- **Free Tier**: 15 RPM, 1 million tokens/day
- **Paid Tier**: Pay-as-you-go pricing
- Vision input: Charged per image

For most receipt scanning use cases, the free tier is sufficient!

## 🆚 Why Gemini?

- **Free tier**: Generous limits for development and testing
- **Vision capabilities**: Excellent OCR and document understanding
- **Fast**: Quick response times
- **Accurate**: High-quality extraction from receipts
- **Easy to use**: Simple API with Python SDK

## 📝 License

MIT License - Feel free to use this project for personal or commercial purposes.

## 🤝 Contributing

Contributions are welcome! Feel free to open issues or submit pull requests.

## 🙏 Acknowledgments

- Powered by [Google Gemini 1.5 Pro](https://deepmind.google/technologies/gemini/)
- Built with [Streamlit](https://streamlit.io/)

---

**Made with ❤️ for efficient receipt processing**
