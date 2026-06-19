# 📚 Smart Study Snapshot

An AI-powered study assistant that generates summaries, bullet points, and quizzes from any text. Built with Streamlit and OpenAI.

![App Screenshot](screenshot.png)

## ✨ Features

- 🤖 **AI-Powered Analysis**: Uses OpenAI to analyze any text
- 📝 **Instant Summaries**: Get 3-sentence summaries of any content
- 🎯 **Key Bullets**: Extract 5 main takeaways from your text
- 🧠 **Auto-Generated Quizzes**: Test your understanding with 3 multiple-choice questions
- 📤 **File Upload**: Upload .txt files directly
- 📋 **Copy to Clipboard**: Copy any section with one click (no page reload!)
- 📊 **Progress Tracking**: Visual progress bar during processing
- 🎨 **Clean UI**: Professional, responsive design

## 🚀 Live Demo

[Link to your deployed app will go here]

## 🛠️ Tech Stack

- **Frontend**: Streamlit
- **Backend**: Python
- **AI**: OpenAI API (GPT-3.5-Turbo / GPT-4)
- **Styling**: Custom CSS
- **Deployment**: Streamlit Cloud

## 📦 Installation

### Prerequisites

- Python 3.8 or higher
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))

### Setup

**1. Clone the repository**
- git clone https://github.com/mehersaqib931/study-snapshopt-project3-panaversity-AI-101.git
- cd study-snapshot
###  Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Set up OpenAI API key**

Create a `.streamlit/secrets.toml` file:

```python
OPENAI_API_KEY = "your-openai-api-key-here"
```

**5. Run the app**
```bash
streamlit run app.py
```

