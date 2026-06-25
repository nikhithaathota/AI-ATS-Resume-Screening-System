#!/usr/bin/env python
# coding: utf-8




import pandas as pd


import re
import string

from PyPDF2 import PdfReader

import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

import warnings
warnings.filterwarnings("ignore")




try:
    stop_words = set(stopwords.words("english"))
except LookupError:
    nltk.download("stopwords")
    stop_words = set(stopwords.words("english"))

try:
    lemmatizer = WordNetLemmatizer()
    lemmatizer.lemmatize("running")
except LookupError:
    nltk.download("wordnet")
    lemmatizer = WordNetLemmatizer()




try:
    skills_df = pd.read_csv("skill2vec_10K.csv")
except FileNotFoundError:
    raise FileNotFoundError(
        "skill2vec_10K.csv not found. Place it in the project folder."
    )









def clean_text(text):

    text = str(text).lower()

    text = re.sub(r"http\S+", " ", text)

    text = re.sub(r"\d+", " ", text)

    text = text.translate(
        str.maketrans('', '', string.punctuation)
    )

    words = text.split()

    words = [
        lemmatizer.lemmatize(word)
        for word in words
        if word not in stop_words
    ]

    return " ".join(words)

def extract_resume_text(uploaded_file):

    try:
        reader = PdfReader(uploaded_file)

        text = ""

        for page in reader.pages:

            page_text = page.extract_text()

            if page_text:
                text += page_text + " "

        return text

    except Exception:
        return ""



all_skills = set()

for column in skills_df.columns:
    skills = skills_df[column].dropna().astype(str).str.lower().tolist()

    for skill in skills:
        skill = skill.strip()
        if skill != "":
            all_skills.add(skill)






def extract_skills(text):

    text = text.lower()
    words = text.split()

    extracted = []

    for skill in all_skills:

        if len(skill.split()) == 1:
            if skill in words:
                extracted.append(skill)
        else:
            if skill in text:
                extracted.append(skill)

    return list(set(extracted))




vectorizer = TfidfVectorizer()







def calculate_similarity(resume, jd):

    tfidf = vectorizer.fit_transform([resume, jd])

    similarity = cosine_similarity(tfidf[0:1], tfidf[1:2])

    return round(similarity[0][0] * 100, 2)













def matching_skills(resume_skills, jd_skills):

    return list(set(resume_skills).intersection(set(jd_skills)))



def missing_skills(resume_skills, jd_skills):

    return list(set(jd_skills).difference(set(resume_skills)))




def skill_match_percentage(match_skills, jd_skills):

    if len(jd_skills) == 0:
        return 0

    return round((len(match_skills) / len(jd_skills)) * 100, 2)








def calculate_ats(similarity, skill_match):

    score = (0.7 * similarity) + (0.3 * skill_match)

    return round(score, 2)








def recommendation(score):

    if score >= 85:
        return "Highly Recommended"

    elif score >= 70:
        return "Recommended"

    elif score >= 50:
        return "Average Fit"

    else:
        return "Needs Improvement"


def analyze_resume(uploaded_resume, job_description):

    # Check Job Description
    if not job_description.strip():
        return {
            "similarity": 0,
            "skill_match": 0,
            "matching_skills": [],
            "missing_skills": [],
            "ats_score": 0,
            "recommendation": "Please enter the Job Description."
        }

    # Extract Resume Text
    resume_text = extract_resume_text(uploaded_resume)

    # Check Resume Text
    if not resume_text.strip():
        return {
            "similarity": 0,
            "skill_match": 0,
            "matching_skills": [],
            "missing_skills": [],
            "ats_score": 0,
            "recommendation": "Resume text could not be extracted."
        }

    # Clean Resume and Job Description
    clean_resume = clean_text(resume_text)
    clean_jd = clean_text(job_description)

    # Extract Skills
    resume_skills = extract_skills(clean_resume)
    jd_skills = extract_skills(clean_jd)

    # Calculate Similarity
    similarity = calculate_similarity(clean_resume, clean_jd)

    # Matching Skills
    matching = sorted(matching_skills(resume_skills, jd_skills))

    # Missing Skills
    missing = sorted(missing_skills(resume_skills, jd_skills))

    # Skill Match Percentage
    skill_match = skill_match_percentage(matching, jd_skills)

    # ATS Score
    ats_score = calculate_ats(similarity, skill_match)

    # Recommendation
    rec = recommendation(ats_score)

    return {
        "similarity": similarity,
        "skill_match": skill_match,
        "matching_skills": matching,
        "missing_skills": missing,
        "ats_score": ats_score,
        "recommendation": rec
    }