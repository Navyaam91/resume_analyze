from django.conf import settings
from django.shortcuts import render, redirect
from .forms import ResumeForm
from .models import Resume
import PyPDF2
import docx
import requests

API_URL = "https://api-inference.huggingface.co/models/google/flan-t5-base"


def get_local_summary(text):
    text = " ".join(text.split())
    if not text:
        return "No readable text was found in this resume."

    words = text.split()
    return " ".join(words[:80]) + ("..." if len(words) > 80 else "")


def get_summary(text):
    token = getattr(settings, "HUGGINGFACE_API_TOKEN", "")
    if not token:
        return get_local_summary(text)

    headers = {"Authorization": f"Bearer {token}"}

    try:
        response = requests.post(API_URL, headers=headers, json={
            "inputs": f"Summarize this resume in 3 short sentences:\n\n{text[:2000]}"
        }, timeout=20)
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.RequestException:
        return get_local_summary(text)
    except ValueError:
        return get_local_summary(text)

    if isinstance(data, list) and data and "generated_text" in data[0]:
        return data[0]["generated_text"]

    if isinstance(data, dict) and "generated_text" in data:
        return data["generated_text"]

    if isinstance(data, dict) and "error" in data:
        return get_local_summary(text)

    return get_local_summary(text)


SKILLS = ["Python", "Django", "SQL", "JavaScript", "React"]

def extract_skills(text):
    found = []
    for skill in SKILLS:
        if skill.lower() in text.lower():
            found.append(skill)
    return found
    
def get_suggestions(skills):
    suggestions = []

    if "Python" not in skills:
        suggestions.append("Add Python projects")

    if "Django" not in skills:
        suggestions.append("Learn Django for backend")

    return suggestions


def extract_text(file_path):
    if file_path.endswith('.pdf'):
        text = ""
        with open(file_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                if page.extract_text():
                    text += page.extract_text()
        return text

    elif file_path.endswith('.docx'):
        doc = docx.Document(file_path)
        return "\n".join([p.text for p in doc.paragraphs])

    return ""
def analyze_resume(request, id):
    resume = Resume.objects.get(id=id)
    text = extract_text(resume.file.path)

    summary = get_summary(text)
    skills = extract_skills(text)
    suggestions = get_suggestions(skills)

    return render(request, 'result.html', {
        'summary': summary,
        'skills': skills,
        'suggestions': suggestions
    })

# 1. Upload View
def upload_resume(request):
    if request.method == 'POST':
        form = ResumeForm(request.POST, request.FILES)
        if form.is_valid():
            resume = form.save()
            return redirect('analyze_resume', resume.id)
    else:
        form = ResumeForm()

    return render(request, 'upload.html', {'form': form})

