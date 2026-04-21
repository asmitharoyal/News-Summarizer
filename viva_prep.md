# Viva Preparation Notes: Selective News Summarizer

## 1. Core Concepts
* **What is this project?** A web application that allows users to upload PDF documents, isolate a specific range of pages, and use Advanced AI (LLMs) to summarize the content or answer specific questions about it.
* **Why is it useful?** AI models get confused or hit "token limits" when fed massive 100-page documents. By letting the user select exact pages, the AI gets highly relevant text and gives much faster, more accurate answers.

## 2. Technologies Used
* **Streamlit:** Used for the Frontend/UI. It turns Python scripts into interactive web apps instantly.
* **PyMuPDF (`fitz`):** Used to extract text from the PDF. It is extremely fast, counts pages, and strips raw text from specific coordinates.
* **Groq API:** The cloud AI provider that runs Llama 3 models at incredibly high speeds using LPU hardware.
* **Ollama (Optional):** A tool to run AI models entirely offline/locally for strict privacy.

## 3. Project Structure
* `app.py`: The Main UI. Contains the Streamlit layout, logins, buttons, and session state.
* `news_summarizer/llm_client.py`: The AI Brain. Talks to Groq and Ollama. It builds the dynamic "Prompts" (asking it to act like an Editor or Assistant).
* `news_summarizer/pdf_utils.py`: The PDF Reader. Uses PyMuPDF to extract text from specific page numbers.
* `news_summarizer/storage.py`: The File Manager. Saves and deletes PDF files from the `uploads/` folder.
* `uploads/`: The folder where PDFs uploaded by the Admin are saved.
* `.env`: Stores secret API keys and passwords safely so they aren't hardcoded in the script.

---

## 🎙️ Likely Viva Questions & Answers

**Q1: What problem does your application solve?**
**Answer:** "When users try to feed massive PDFs into AI models, they run into token limits processing time delays, and 'hallucinations' where the AI gets confused by too much context. My app solves this by allowing the user to isolate specific pages of a document using a slider. The AI only reads what matters, making it faster, cheaper, and highly accurate."

**Q2: Which technology stack did you use and why?**
**Answer:** "I used Python for the backend. **Streamlit** was used for the frontend because it allows rapid deployment of data science web apps. For PDF processing, I used **PyMuPDF** because it is extremely fast and accurate at text extraction. For the AI, I implemented **Groq's API** which runs Llama 3.3 models at high speeds."

**Q3: How exactly does the AI 'read' the PDF?**
**Answer:** "The AI does *not* actually 'see' the PDF file. Instead, my Python code uses PyMuPDF to extract the raw text strings from the user-selected pages. I then clean that text, append it to a structured 'system prompt', and send that massive block of text to the AI model via a JSON API request (`llm_client.py`)."

**Q4: Why did you build support for both Local (Ollama) and Cloud (Groq) AI?**
**Answer:** "Flexibility and Privacy. Groq is cloud-based and provides incredibly fast processing, which is great for user experience. However, if a user uploads a highly sensitive document (like medical records, sending it to the cloud is a security risk. Having an Ollama fallback allows the app to run open-source models completely offline."

**Q5: How are you managing user states and chat memory?**
**Answer:** "I am utilizing Streamlit's `st.session_state`. Since Streamlit re-runs the entire script from top to bottom every time a user clicks a button, I store the login state, the currently selected PDF, and the chat history dictionary inside `st.session_state`. This allows the variables to survive the automatic page reloads."

**Q6: What happens if the PDF is just a scanned image without readable text?**
**Answer:** "Currently, my system relies on direct text extraction. If a scanned image without OCR (Optical Character Recognition) is uploaded, the text extraction returns empty. The app catches this, bypasses the AI completely to save API compute, and alerts the user: 'No text found in the selected page range'."

**Q7: How did you implement security / authentication?**
**Answer:** "For this prototype, it uses a dummy authentication system matching hardcoded credentials managed through environment variables (`.env`). If I were to scale this to production, I would replace this logic with an encrypted database and standard OAuth or JWT tokens."

**Q8: Why do you have a `.env` file? Why not just put the API key directly in `app.py`?**
**Answer:** "It is a massive security risk to hardcode API keys directly into source code files. If I pushed this code to GitHub, anyone could steal my API key. The `.env` file keeps secrets entirely on my local machine, and I use the `python-dotenv` and `os.getenv()` functions to safely load them into memory when the app runs."