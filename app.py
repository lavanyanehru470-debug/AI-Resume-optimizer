import streamlit as st
from google import genai

st.set_page_config(page_title="AI Resume & Cover Letter Optimizer", page_icon="📄", layout="wide")

st.title("📄 AI Resume & Cover Letter Optimizer")
st.caption("Built with Prompt Engineering & Gemini API")

with st.sidebar:
    st.header("Setup")
    api_key = st.text_input("Enter your Gemini API Key", type="password", help="Get a free key from aistudio.google.com")
    st.markdown("---")
    st.markdown("**How it works:**\n1. Paste your resume\n2. Paste the target job description\n3. Choose optimization mode & download results")

if not api_key:
    st.info("👈 Add your free **Gemini API Key** in the sidebar to start. Get one from Google AI Studio.")
    st.stop()

client = genai.Client(api_key=api_key)

col1, col2 = st.columns(2)

with col1:
    resume_text = st.text_area("Paste Your Resume Content", height=280, placeholder="Paste your skills, experience, projects, and education here...")

with col2:
    jd_text = st.text_area("Paste Job Description (JD)", height=280, placeholder="Paste the job role requirements and responsibilities here...")

task = st.selectbox(
    "Select Optimization Mode",
    [
        "ATS Score, Missing Keywords & Bullet Rewrite",
        "Tailored Cover Letter Generator",
        "Interview Prep Questions (Role-Specific)"
    ]
)

SYSTEM_PROMPT = """
You are a senior Technical Recruiter and ATS (Applicant Tracking System) Resume Specialist.
Your goal is to help candidates align their resume with a specific Job Description accurately without fabricating experience.

Rules:
- Never invent degrees, companies, or fake metrics. Only reframe and sharpen what is already in the resume.
- Be specific, practical, and structured using clear Markdown headings and bullet points.
- Highlight exact skill/keyword gaps between the resume and JD.
"""

def build_user_prompt(mode: str, resume: str, jd: str) -> str:
    if mode == "ATS Score, Missing Keywords & Bullet Rewrite":
        return f"""
Analyze the following Resume against the Job Description:

### RESUME:
{resume}

### JOB DESCRIPTION:
{jd}

Provide:
1. **Estimated ATS Alignment Score (0–100)** with a 2-sentence explanation.
2. **Missing / Under-represented Keywords & Skills** from the JD.
3. **Rewritten Resume Bullet Points** (up to 5 high-impact bullets using strong action verbs and clear outcome framing).
4. **Quick Formatting / Section Tips** to improve readability.
"""
    elif mode == "Tailored Cover Letter Generator":
        return f"""
Write a concise, tailored cover letter (around 200–250 words) using the candidate's real background and the target Job Description.

### RESUME:
{resume}

### JOB DESCRIPTION:
{jd}

Keep the tone confident, natural, and direct—avoid generic filler clichés.
"""
    else:
        return f"""
Based on the candidate's resume and the target Job Description, generate:
1. **5 Technical / Role-Specific Questions** likely to come up.
2. **3 Behavioral / Situational Questions**.
3. **Key Talking Points** the candidate should prepare from their background.

### RESUME:
{resume}

### JOB DESCRIPTION:
{jd}
"""

if st.button("Generate Optimization", type="primary"):
    if not resume_text.strip() or not jd_text.strip():
        st.warning("Please paste both your **Resume** and the **Job Description** first.")
    else:
        with st.spinner("Analyzing and crafting your output..."):
            try:
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=build_user_prompt(task, resume_text, jd_text),
                    config={
                        "system_instruction": SYSTEM_PROMPT,
                        "temperature": 0.4,
                    },
                )
                st.markdown("---")
                st.markdown(response.text)

                st.download_button(
                    label="📥 Download Result (.md)",
                    data=response.text,
                    file_name="optimized_resume_output.md",
                    mime="text/markdown"
                )
            except Exception as e:
                st.error(f"Error generating response: {e}")
