# LLM Resume Evaluator

An automated HR tool built using Python, Groq API, and Pydantic. It parses candidate resumes (PDF/DOCX) from a folder and evaluates them against a given Job Description using structured JSON output.

## Features
- Extracts requirements from job descriptions automatically.
- Parses unstructured PDF and DOCX resumes into clean, structured schemas.
- Evaluates candidate match percentages, matching skills, missing skills, and short hiring verdicts.

## Setup Instructions

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/devanshmakwanaa/resume-evaluator.git](https://github.com/devanshmakwanaa/resume-evaluator.git)
   cd resume-evaluator
   ```
   

2. **Set up environment variables:**
   Create a `.env` file in the root directory and add your Groq API key:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   ```

3. **Add Resumes & Run:**
   Place your candidate `.pdf` or `.docx` files in the `resumes/` folder and run:
   ```bash
   python resume_parse.py
   ```