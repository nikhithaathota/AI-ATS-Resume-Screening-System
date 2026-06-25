import streamlit as st
from backend import analyze_resume

# -----------------------------
# Page Configuration
# -----------------------------
st.set_page_config(
    page_title="AI Powered ATS",
    page_icon="📄",
    layout="wide"
)

# -----------------------------
# Title
# -----------------------------
st.title("📄 AI Powered ATS Resume Screening System")

st.write("Upload your Resume (PDF) and Paste the Job Description.")

st.markdown("---")

# -----------------------------
# Input Section
# -----------------------------
uploaded_resume = st.file_uploader(
    "📂 Upload Resume",
    type=["pdf"]
)

job_description = st.text_area(
    "📝 Paste Job Description",
    height=250
)

# -----------------------------
# Analyze Button
# -----------------------------
if st.button("🚀 Analyze Resume"):

    if uploaded_resume is None:
        st.warning("Please upload a Resume PDF.")

    elif job_description.strip() == "":
        st.warning("Please enter the Job Description.")

    else:

        with st.spinner("Analyzing Resume..."):

            result = analyze_resume(
                uploaded_resume,
                job_description
            )

        st.success("Analysis Completed Successfully!")

        st.markdown("---")

        # -----------------------------
        # Score Cards
        # -----------------------------

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "ATS Score",
                f"{result['ats_score']}%"
            )

        with col2:
            st.metric(
                "Similarity",
                f"{result['similarity']}%"
            )

        with col3:
            st.metric(
                "Skill Match",
                f"{result['skill_match']}%"
            )

        st.markdown("---")

        # -----------------------------
        # Skills Section
        # -----------------------------

        left, right = st.columns(2)

        with left:

            st.subheader("✅ Matching Skills")

            if result["matching_skills"]:

                for skill in result["matching_skills"]:
                    st.success(skill)

            else:
                st.info("No Matching Skills Found")

        with right:

            st.subheader("❌ Missing Skills")

            if result["missing_skills"]:

                for skill in result["missing_skills"]:
                    st.error(skill)

            else:
                st.success("No Missing Skills")

        st.markdown("---")

        # -----------------------------
        # Recommendation
        # -----------------------------

        st.subheader("🏆 Hiring Recommendation")

        if result["recommendation"] == "Highly Recommended":
            st.success("⭐⭐⭐ Highly Recommended")

        elif result["recommendation"] == "Recommended":
            st.info("⭐⭐ Recommended")

        elif result["recommendation"] == "Average Fit":
            st.warning("⭐ Average Fit")

        else:
            st.error("Needs Improvement")

        st.markdown("---")

        # -----------------------------
        # Download Report
        # -----------------------------

        report = f"""
AI Powered ATS Report

ATS Score : {result['ats_score']}%

Similarity : {result['similarity']}%

Skill Match : {result['skill_match']}%

Recommendation : {result['recommendation']}

Matching Skills:
{', '.join(result['matching_skills'])}

Missing Skills:
{', '.join(result['missing_skills'])}
"""

        st.download_button(
            label="📥 Download Report",
            data=report,
            file_name="ATS_Report.txt",
            mime="text/plain"
        )