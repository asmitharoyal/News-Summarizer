# Selective News Summarizer

This project is a powerful web application that allows users to upload newspaper PDFs, select specific page ranges, and chat with an AI model to extract summaries and interact with the content. It's built with Streamlit and supports both Local Open Source models (via Ollama) and Cloud models (via Groq).

## Features

- **Admin/User Roles**: Admins can upload PDFs; users can select, preview, and chat with the uploaded PDFs.
- **Multiple AI Providers**: Swap between local LLMs (Ollama) and high-speed API LLMs (Groq). 
- **PDF Extraction**: Intelligently extracts text and allows interaction using PyMuPDF.

## Prerequisites

- **Python 3.10+**
- **Ollama** (if you want to run models locally)

## Setup Instructions

1. **Clone the repository and enter the directory.**

2. **Create and activate a virtual environment (Windows)**:
```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

3. **Install dependencies**:
```powershell
pip install -r requirements.txt
```

4. **Set up Environment Variables (.env)**:
Create a `.env` file in the root directory. You can configure your Groq API key and customize authentication credentials here. 
An example `.env` file:
```env
GROQ_API_KEY=your_groq_api_key_here
DUMMY_ADMIN_USER=admin
DUMMY_ADMIN_PIN=admin123
DUMMY_USER_USER=user
DUMMY_USER_PIN=user123
```
*(Note: If you are cloning a fresh repository, remember the `.env` file is excluded from git to protect secrets!)*

5. **Start Ollama (Optional)**:
If you are planning to use local models, start Ollama and pull your desired model:
```bash
ollama pull llama3.1:latest
```

6. **Run the Application**:
Ensure your virtual environment is activated and start Streamlit:
```powershell
streamlit run app.py
```
*Note for Windows users:* If `streamlit` is not recognized, you can run: `.\.venv\Scripts\python.exe -m streamlit run app.py`

## Authentication Credentials

By default or when configured using the `.env` template above, you can use the following accounts to access the application:

- **Admin**:
  - Username: `admin`
  - PIN: `admin123`

- **User**:
  - Username: `user`
  - PIN: `user123`

## Usage Flow

1. **Log in** with the Admin credentials.
2. **Upload** a PDF document from the Admin Dashboard.
3. **Log out** and log back in as a User.
4. **Choose a Document** from the dropdown menu, select the required page numbers for processing, and ask the chatbot any questions regarding the content!

## System Limitations
- Scanned (image-only) PDFs without OCR text will result in empty context for the AI.
- Dummy authentication is currently hardcoded for prototype simplicity and is not intended for production usage.
