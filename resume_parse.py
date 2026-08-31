import os
import time
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel, Field

load_dotenv()
my_api_key = os.getenv("GROQ_API_KEY")
if not my_api_key:
    raise ValueError("API error: GROQ_API_KEY not found in environment.")

client = Groq(api_key=my_api_key)

model = "openai/gpt-oss-120b"

job_description="""

# Paste your target job description below

Description
At Amazon, we hire the best minds in technology to innovate and build on behalf of our customers. The focus we have on our customers is why we are one of the world's most beloved brands - customer obsession is part of our company DNA. Our Software Development Engineers (SDEs) use technology to solve complex problems and get to see the impact of their work first-hand. The challenges SDEs solve for at Amazon are big and influence millions of customers, sellers, and products around the world. We are looking for individuals who are passionate about creating new products, features, and services from scratch while managing ambiguity and the pace of a company where development cycles are measured in weeks, not years. If this sounds interesting to you, apply and come chart your own path at Amazon.
Applications are reviewed on a rolling basis. For an update on your status, or to confirm your application was submitted successfully, please login to your candidate portal. NOTE: Amazon works with a high volume of applicants, so we appreciate your patience as we review applications


Key job responsibilities
Key job responsibilities
• Collaborate with experienced cross-disciplinary Amazonians to conceive, design, and bring innovative products and services to market.
• Design and build innovative technologies in a large distributed computing environment and help lead fundamental changes in the industry.
• Create solutions to run predictions on distributed systems with exposure to innovative technologies at incredible scale and speed.
• Build distributed storage, index, and query systems that are scalable, fault-tolerant, low cost, and easy to manage/use.
• Design and code the right solutions starting with broadly defined problems.
• Work in an agile environment to deliver high-quality software.

Basic Qualifications
- 1+ years of non-internship professional software development experience
- Experience programming with at least one software programming language

Preferred Qualifications
- Bachelor's degree in computer science or equivalent
"""
class jobD(BaseModel):
    role:str
    required_skill: list[str]
    prefferd_skill: list[str]
    minimum_experience:float|None
    educational_requirements:list[str]
    responsibilities:list[str]    
    
jobd_schema= jobD.model_json_schema()

system_prompt=f"""
You are an expert HR Specialist and Technical Recruiter.
Evaluate the provided candidate resume against the given job description.
    
Output ONLY a valid JSON matching this schema:
{jobd_schema}
IMPORTANT:
Do not return the schema itself.
Do not return fields like ""properties", "title", or "type".
Fill the schema with actual information extracted from the job description.

If minimum experience is not menrion, return null.
If information for a list is missing, return an empty list.
Do not invent information.

"""

user_prompt=f"""
Analyze the following job description:
{job_description}
"""
message_system={
    "role": "system",
    "content": system_prompt
}
message_user={
    "role": "user",
    "content": user_prompt
}
response_format={
    "type": "json_object"
}
messages=[message_system, message_user]

response = client.chat.completions.create(model=model, messages=messages,response_format=response_format)
answer = response.choices[0].message.content

raw_json=answer

import json
job_data=json.loads(raw_json)
job = jobD(**job_data)

print(job.minimum_experience)
print(job.educational_requirements)

class MatchResults(BaseModel):
    score: float
    detail: dict
class Experience(BaseModel):
    company: str | None = None
    role: str | None = None
    duratin:  str | None = None
    description : str | None = None
    skills_used: list[str] = []
class Resume(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    
    total_experience_years : float | None = None
    
    skills_list: list[str] = []
    experiences : list[Experience] = []
    projects : list[str] = []
    certifications : list[str] = []
    
resume_schema = Resume.model_json_schema()
def final_score(job, resume):
    match_schema = MatchResults.model_json_schema()
    prompt = f"""
    You are an HR recruiter.
    Compare the candidate's resume with the job description.
    
    JOB DESCRIPTION:
    {job.model_dump_json(indent=2)}
    
    CANDIATE RESUME:
    {resume.model_dump_json(indent=2)}
    return JSON matching this schema
    {match_schema}
    Give me:
    1. Candiate name
    2. Matching skills
    3. Missing important skills
    4. Whether experience requirement is met
    5. Overalll match percentage from 0 to 100
    6. A short final verdict
    
    keep the response coonsise and easy to read  
    
    """
    message =  {
        "role": "user",
        "content": prompt
    }
    messages=[message]
    response_format={
        "type": "json_object"
    }
    response=client.chat.completions.create(model=model, messages=messages, response_format=response_format)
    data = json.loads(response.choices[0].message.content)
    return MatchResults(**data)
def parse_resume(resume_text):
    system_prompt= f"""
    You are an expert resume parser.
    Extract information from the resume basd on its meaning,
    not only based on exact section headings.
    Different resume may use different hedings.
    
    For example:
    - Experience
    - Professional Experience
    - Work history
    - Employment
    - Internships
    
    These may all contain relevent experience, internships or projects.
    
    return only valid JSON matching schhema;
    {resume_schema}
    
    Important rules:
    1. Do not invent information.
    2. If a value is not available, return null.
    3. If a list has no information, return an empty list.
    r. Include internships inside experiences.
    5. Extract skills mentioned across the entire resume.
    
    """
    user_prompt = f"""
    parse the following resume:
    {resume_text}
    """
    message_system={
        "role": "system",
        "content": system_prompt
    }
    message_user = {
        "role": "user",
        "content": user_prompt
    }
    messages=[message_system, message_user]
    response_format={
        "type": "json_object"
    }
    response=client.chat.completions.create(model=model, messages=messages, response_format=response_format)
    raw_output= response.choices[0].message.content
    data = json.loads(raw_output)
    resume = Resume(**data)
    return resume
 
from pypdf import PdfReader 
from docx import Document
def read_pdf(file_path):
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text

def read_docx(file_path):
    document = Document(file_path)
    text = ""
    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            text += paragraph.text + "\n"
            
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    text += cell.text + "\n"
    return text

def read_resume(file_path):
    if file_path.suffix.lower() == ".pdf" :
        return read_pdf(file_path)
    elif file_path.suffix.lower() == ".docx" :
        return read_docx(file_path)
    else : 
        return None
    
resume_folder = Path("resumes")
all_results=[]
for file_path in resume_folder.iterdir():
    if file_path.suffix.lower() not in [".pdf", ".docx"]:
        continue

    print("\nProcessing: ", file_path.name)
    resume_text = read_resume(file_path)
    parsed_resume = parse_resume(resume_text)
    time.sleep(5)
    result = final_score(job, parsed_resume)
    time.sleep(5)
    print("Score: ", result.score)
    all_results.append({
        "name": parsed_resume.name,
        "score": result.score,
        "details": result.detail
    })
all_results.sort(
    key = lambda candidate: candidate["score"],
    reverse = True
)


final_output= all_results[:]

print("Candidate")
for candidate in final_output:
    print(
        candidate["name"],
        "-",
        candidate["score"],
        "%"   
    )

top_2 =all_results[:2]
worst_2= all_results[-2:]

print("Top 2 Candidates")
for candidate in top_2:
    print(
        candidate["name"],
        "-",
        candidate["score"],
        "%"   
    )    
    
    print(candidate["details"])

print("Lowest 2 Candidates")
for candidate in worst_2:
    print(
        candidate["name"],
        "-",
        candidate["score"],
        "%" 
    )
    print(candidate["details"])
    
   
    

    
     
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    