
# Python AI Tutor Chatbot

A command-line AI tutor built with Python and Google's Gemini API. It helps users learn Python, Machine Learning, and AI Engineering while maintaining conversation history and persistent user memories using SQLite.

## Features

- AI-powered conversations using Google's Gemini API.
- Personalised Python and AI Engineering tutoring.
- Persistent conversation history using SQLite.
- Automatic extraction and storage of user memories.
- Ability to view, update, and delete saved memories.
- Modular project structure.
- Error handling for API and application errors.

## Technologies Used

- Python
- Google Gemini API
- Google GenAI SDK
- SQLite
- Python-dotenv

## Project Structure

```text
ai-engineering/
│
├── main.py
├── config.py
├── database.py
├── memory.py
├── chatbot.py
├── requirements.txt
├── .gitignore
├── .env
└── chat_history.db
```


## Installation

### 1. Clone the repository



### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure your Gemini API key

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Replace the placeholder with your own Gemini API key.

Never upload your actual API key to GitHub.

### 6. Run the chatbot

```bash
python main.py
```

## Memory Commands

The chatbot supports commands for managing saved user information.

Examples:

- `show my memories`
- `My learning goal has changed to AI Engineering.`
- `forget my learning goal`
- `forget my name`

Type `exit` to stop the chatbot.

