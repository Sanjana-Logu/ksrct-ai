import streamlit as st
import re
from datetime import datetime
from difflib import SequenceMatcher

# ── Page Config ────────────────────────────────────────────────
st.set_page_config(
    page_title="KSRCT AI Assistant",
    page_icon="🎓",
    layout="wide"
)

# ── Custom CSS ─────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #001a3a 0%, #003366 60%, #00254d 100%);
    color: white;
}
section[data-testid="stSidebar"] * { color: white !important; }
section[data-testid="stSidebar"] .stMarkdown p,
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 { color: white !important; }

/* Metric cards in sidebar */
.metric-card {
    background: rgba(255,255,255,0.10);
    border: 1px solid rgba(255,255,255,0.18);
    border-radius: 12px;
    padding: 14px 16px;
    margin: 8px 0;
    backdrop-filter: blur(6px);
}
.metric-card .metric-value {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.6em;
    font-weight: 800;
    color: #7dd3fc !important;
    line-height: 1.1;
}
.metric-card .metric-label {
    font-size: 0.75em;
    opacity: 0.80;
    margin-top: 2px;
}
.metric-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }

/* Main area */
.main { background: #f5f7fb; }
.block-container { padding-top: 1.5rem !important; }

/* Header */
.chat-header {
    background: linear-gradient(135deg, #003366 0%, #0055aa 60%, #0077cc 100%);
    color: white;
    padding: 18px 24px;
    border-radius: 16px;
    margin-bottom: 16px;
    display: flex;
    align-items: center;
    gap: 14px;
    box-shadow: 0 4px 20px rgba(0,51,102,0.25);
}
.chat-header h1 { margin: 0; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 1.5em; }
.chat-header p  { margin: 3px 0 0; font-size: 0.82em; opacity: 0.88; }
.badge {
    display: inline-block;
    background: rgba(255,255,255,0.2);
    border-radius: 20px;
    padding: 2px 10px;
    font-size: 0.7em;
    margin-right: 5px;
    font-weight: 600;
}

/* Chat container */
.chat-box {
    background: white;
    border-radius: 16px;
    padding: 20px;
    min-height: 420px;
    max-height: 520px;
    overflow-y: auto;
    box-shadow: 0 2px 12px rgba(0,0,0,0.07);
    border: 1px solid #e4e9f0;
    margin-bottom: 12px;
}
.chat-box::-webkit-scrollbar { width: 5px; }
.chat-box::-webkit-scrollbar-track { background: #f1f5f9; border-radius: 5px; }
.chat-box::-webkit-scrollbar-thumb { background: #cbd5e1; border-radius: 5px; }

/* Bubbles */
.user-row { display: flex; justify-content: flex-end; margin: 8px 0; align-items: flex-end; gap: 8px; }
.bot-row  { display: flex; justify-content: flex-start; margin: 8px 0; align-items: flex-end; gap: 8px; }
.avatar {
    width: 32px; height: 32px; border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 1em; flex-shrink: 0;
}
.avatar-user { background: #003366; }
.avatar-bot  { background: linear-gradient(135deg, #0055aa, #0077cc); }
.user-bubble {
    background: linear-gradient(135deg, #003366, #0055aa);
    color: white;
    padding: 10px 15px;
    border-radius: 18px 18px 4px 18px;
    max-width: 72%;
    font-size: 0.9em;
    line-height: 1.65;
    box-shadow: 0 2px 8px rgba(0,51,102,0.2);
}
.bot-bubble {
    background: white;
    color: #1e293b;
    padding: 10px 15px;
    border-radius: 18px 18px 18px 4px;
    max-width: 76%;
    font-size: 0.9em;
    line-height: 1.65;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    border: 1px solid #e8edf5;
}
.msg-time { font-size: 0.68em; color: #94a3b8; margin-top: 3px; text-align: right; }

/* Quick buttons */
.quick-label { font-size: 0.82em; font-weight: 600; color: #475569; margin-bottom: 6px; }

/* Confidence badge */
.conf-badge {
    display: inline-block;
    font-size: 0.65em;
    padding: 1px 7px;
    border-radius: 20px;
    margin-left: 6px;
    font-weight: 600;
    vertical-align: middle;
}
.conf-high   { background: #dcfce7; color: #16a34a; }
.conf-medium { background: #fef9c3; color: #ca8a04; }
.conf-low    { background: #fee2e2; color: #dc2626; }

/* Sidebar section title */
.sidebar-section {
    font-size: 0.7em;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    opacity: 0.6;
    margin: 16px 0 6px;
    padding-bottom: 4px;
    border-bottom: 1px solid rgba(255,255,255,0.15);
}

/* Topic pill */
.topic-pill {
    display: inline-block;
    background: rgba(255,255,255,0.15);
    border-radius: 20px;
    padding: 3px 10px;
    font-size: 0.73em;
    margin: 2px 2px;
    cursor: default;
}

/* Stagger animation */
@keyframes fadeUp {
  from { opacity: 0; transform: translateY(8px); }
  to   { opacity: 1; transform: translateY(0); }
}
.bot-row, .user-row { animation: fadeUp 0.25s ease; }

/* Input row */
.stTextInput > div > div > input {
    border-radius: 12px !important;
    border: 1.5px solid #d1d9e6 !important;
    padding: 10px 14px !important;
    font-size: 0.93em !important;
    background: white !important;
}
.stTextInput > div > div > input:focus {
    border-color: #0055aa !important;
    box-shadow: 0 0 0 3px rgba(0,85,170,0.12) !important;
}
.stButton > button {
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: 0.85em !important;
}
</style>
""", unsafe_allow_html=True)

# ── Knowledge Base ─────────────────────────────────────────────
knowledge_base = {
    "general": {
        "keywords": ["about", "ksrct", "college", "rangasamy", "overview", "founded", "established", "campus", "size", "acre"],
        "synonyms": ["institute", "university", "institution", "school", "history", "when", "who started"],
        "category": "About",
        "answer": """🎓 K S Rangasamy College of Technology (KSRCT)

• Founded: 1994
• Location: KSR Kalvi Nagar, Tiruchengode - 637 215, Tamil Nadu
• Campus Size: 300 acres
• Affiliated to: Anna University, Chennai
• Approved by: AICTE, New Delhi
• Accredited by: NAAC with A++ (CGPA: 3.56)
• NBA Accredited: 9 Courses under Tier-I
• NIRF Ranking: 201–300 Band (Engineering 2024)
• TNEA Code: 2607
• Founder Chairman: Lion Dr. K.S. Rangasamy MJF
• Website: www.ksrct.ac.in"""
    },
    "courses": {
        "keywords": ["course", "department", "branch", "program", "b.e", "b.tech", "m.e", "m.tech", "mba", "phd", "study", "engineering", "undergraduate", "postgraduate"],
        "synonyms": ["degree", "specialization", "stream", "major", "discipline", "what can i study", "available programs", "offered"],
        "category": "Academics",
        "answer": """📚 KSRCT Programmes:

🔹 UG Programs (B.E / B.Tech) — 14 Programs:
  • Computer Science & Engineering (CSE)
  • Information Technology (IT)
  • Computer Science & Business Systems (CSBS)
  • Artificial Intelligence & Data Science (AI&DS)
  • Artificial Intelligence & Machine Learning (AIML)
  • Electronics & Communication Engineering (ECE)
  • Electronics Engineering - VLSI Design & Technology
  • Electrical & Electronics Engineering (EEE)
  • Mechanical Engineering
  • Mechatronics Engineering
  • Civil Engineering
  • Textile Technology
  • Biotechnology
  • Nano Science & Technology
  • Food Technology

🔹 PG Programs (M.E / M.Tech / MBA) — 11 Programs:
  • M.E - Various specializations
  • M.Tech - Biotechnology (DBT Sponsored)
  • MBA - Management Studies

🔹 Research Programs:
  • 20 PhD Programmes available

📌 View all: https://ksrct.ac.in/schools-department.php"""
    },
    "accreditation": {
        "keywords": ["accreditation", "naac", "nba", "aicte", "nirf", "ranking", "approval", "recognition", "autonomous", "qs"],
        "synonyms": ["certified", "grade", "rated", "quality", "standard", "award", "achievement"],
        "category": "Rankings",
        "answer": """🏆 KSRCT Accreditation & Rankings:

✅ NAAC Accredited — A++ Grade (CGPA: 3.56)
✅ NBA Accredited — 9 Courses under Tier-I
✅ AICTE Approved, New Delhi
✅ Affiliated to Anna University, Chennai
✅ NIRF Ranking: 201–300 Band (Engineering 2024)
✅ DST-FIST Sponsored Institution
✅ DSIR Recognized SIRO
✅ NTTM: ₹8.48 Crores received
✅ DBT Sponsored M.Tech Biotech
✅ Autonomous Institution"""
    },
    "fees": {
        "keywords": ["fee", "fees", "cost", "tuition", "payment", "amount", "hostel fee", "semester", "online payment"],
        "synonyms": ["price", "charges", "how much", "expensive", "afford", "money", "pay", "installment"],
        "category": "Fees",
        "answer": """💰 KSRCT Fee Structure (Approximate):

🔹 B.E / B.Tech Programs:
  • Tuition Fee: ₹75,000 – ₹95,000 per year
  • Special Fee: ₹10,000 – ₹15,000 per year

🔹 Hostel Fee:
  • Boys & Girls Hostel: ₹60,000 – ₹75,000 per year
  (Includes accommodation + food)

🔹 PG Programs (M.E / MBA):
  • Tuition Fee: ₹50,000 – ₹80,000 per year

💳 Online Fee Payment:
  • https://fees.ksrctdigipro.in/
  • ERP Portal: https://erp.ksrei.org/PrimeERP_KSR/Login.aspx

📌 Contact admissions office for exact current fees."""
    },
    "facilities": {
        "keywords": ["facility", "facilities", "campus", "lab", "library", "hostel", "canteen", "sports", "wifi", "transport", "infrastructure", "amenities", "digital"],
        "synonyms": ["amenity", "resource", "accommodation", "building", "room", "gym", "internet", "bus", "food court"],
        "category": "Campus",
        "answer": """🏫 KSRCT Campus Facilities:

📚 Academic:
  • State-of-the-art Laboratories
  • Central Library: http://library.ksrct.ac.in/
  • Digital Campus & E-Learning Resources
  • High-speed Wi-Fi Campus
  • Smart Classrooms
  • AICTE Idea Lab: https://idealab.ksrct.ac.in/

🏠 Residential:
  • Separate Boys & Girls Hostels
  • 24/7 Security & CCTV Surveillance
  • Mess with nutritious food

🏃 Sports & Recreation:
  • Cricket, Football, Basketball grounds
  • Indoor Games & Gymnasium

🚌 Other:
  • College Bus Transport (multiple routes)
  • Canteen & Food Court
  • Medical Center & ATM on Campus
  • Online Grievance Portal: https://ksrct.edugrievance.com/"""
    },
    "admission": {
        "keywords": ["admission", "apply", "application", "join", "eligibility", "cutoff", "tnea", "counselling", "entrance", "register", "enroll", "brochure", "tnea code"],
        "synonyms": ["how to get in", "how to join", "getting admission", "apply online", "application process", "requirements", "qualification"],
        "category": "Admission",
        "answer": """📝 KSRCT Admission Process:

🔹 TNEA Code: 2607

🔹 For B.E / B.Tech (UG):
  • Eligibility: 10+2 with Physics, Chemistry & Maths
  • Admission through: TNEA Counselling
  • Website: www.tneaonline.org

🔹 For M.E / M.Tech (PG):
  • Admission through: TANCET / GATE Score

🔹 For MBA:
  • Admission through: TANCET / MAT / CAT Score

🔹 Apply Online:
  • https://admission.ksrctdigipro.in/Application

📄 Download Brochure:
  • https://ksrct.ac.in/assets/pdf/admission/KSRCT_Brochure.pdf

📌 Contact: admission@ksrct.ac.in"""
    },
    "scholarship": {
        "keywords": ["scholarship", "financial", "merit", "stipend", "aid", "fund", "free", "concession", "bursary"],
        "synonyms": ["discount", "waiver", "grant", "assistance", "support", "subsidy", "help", "benefit"],
        "category": "Scholarship",
        "answer": """🎓 KSRCT Scholarship Programs:

🔹 Merit-based Scholarships:
  • For top academic performers
  • Based on semester results & CGPA

🔹 Need-based Scholarships:
  • Financial assistance for deserving students

🔹 Government Scholarships:
  • SC/ST/BC/MBC scholarships via Tamil Nadu government
  • Post-Matric Scholarship
  • NSP (National Scholarship Portal)

🔹 Other Scholarships:
  • DST-FIST, NTTM schemes available
  • DBT sponsored programs

📌 Scholarship Portal:
  https://sites.google.com/ksrct.ac.in/ksrctscholarshipsection/home"""
    },
    "placement": {
        "keywords": ["placement", "job", "recruit", "company", "salary", "package", "career", "hire", "campus", "lpa", "empower"],
        "synonyms": ["employment", "work", "offer", "hired", "internship", "opportunity", "industry", "corporate"],
        "category": "Placement",
        "answer": """💼 KSRCT Placement (EmpowerU):

🏆 Recent Placements:
  • Puroshothaman H (AI&DS) → Integrate — 12 LPA
  • Vishal Kumar E (CSE) → Tiger Analytics — 6.5 LPA
  • Harish Ragavendar R (CSBS) → Tiger Analytics — 6.5 LPA
  • Manonavaneethan M (AI&DS) → Virtuospark — 6.5 LPA
  • Jeevitha D (CSE) → Hexaware Technologies — 6 LPA
  • Sruthi R (CSE) → Hexaware Technologies — 6 LPA
  • Nikhil Pravin M (Textile) → Decathlon Sports — 6 LPA
  • Boopalan S (MBA) → Rinex Technologies — 9 LPA
  • Gopika K H (CSE) → Accenture — 4 LPA

🔹 Top Recruiters:
  TCS, Infosys, Wipro, Cognizant, HCL, Zoho,
  Capgemini, Accenture, Tiger Analytics, Hexaware,
  Data Patterns, Tessolve, Decathlon & many more.

📞 Placement Contact:
  • +91 63697 16179 | +91 94455 88688
  • placement@ksrct.ac.in"""
    },
    "innovation": {
        "keywords": ["innovation", "startup", "incubation", "idea lab", "aicte", "iic", "acic", "msme", "entrepreneur", "research", "patent", "ipr"],
        "synonyms": ["invention", "project", "technology", "develop", "create", "build", "incubate", "venture", "business idea"],
        "category": "Innovation",
        "answer": """🚀 KSRCT Innovation & Startups:

🔹 AICTE Idea Lab:
  • https://idealab.ksrct.ac.in/
  • Cutting-edge innovation facility

🔹 IIC (Institution's Innovation Council):
  • https://iic.ksrct.ac.in/

🔹 ACIC & MSME Business Incubator:
  • Co-working spaces for startups
  • Expert guidance & mentorship
  • Access to funding opportunities
  • Workshops & entrepreneurship support

🔹 Research:
  • DST-FIST Sponsored Institution
  • DSIR Recognized SIRO
  • Research funding, publications, IPR & consultancy
  • Multiple Research Centres

📌 More info: https://ksrct.ac.in/innovation.php"""
    },
    "events": {
        "keywords": ["event", "events", "activity", "activities", "fest", "symposium", "workshop", "seminar", "cultural", "technical", "nss", "club", "dakshaa"],
        "synonyms": ["function", "program", "celebration", "competition", "hackathon", "conference", "occasion"],
        "category": "Events",
        "answer": """🎉 KSRCT Events & Activities:

🔹 Major Events:
  • Dakshaa T26 — Ultimate Techno-Cultural Fest (Feb 2026)
  • Annual Cultural Fest — Music, Dance, Drama, DJ Evening
  • Sports Day & Athletic Meet

🔹 Technical Events:
  • National Level Symposiums (department-wise)
  • Hackathons & Coding Contests
  • Project Expos & Paper Presentations
  • Guest Lectures & Expert Lecture Series

🔹 Student Clubs & Organizations:
  • NSS (National Service Scheme)
  • NCC, Rotaract Club
  • IEEE Student Chapter
  • Entrepreneurship Development Cell

📌 Latest news: https://ksrct.ac.in"""
    },
    "faculty": {
        "keywords": ["faculty", "professor", "staff", "teacher", "hod", "head", "principal", "doctor", "lecturer", "chairman", "leadership"],
        "synonyms": ["instructor", "mentor", "guide", "educator", "academic", "teaching"],
        "category": "Faculty",
        "answer": """👨‍🏫 KSRCT Faculty & Leadership:

🔹 Founder Chairman:
  • Lion Dr. K.S. Rangasamy MJF

🔹 Faculty Strength:
  • 500+ highly qualified faculty members
  • Large number of faculty with PhD
  • Actively involved in research & publications

📌 Leadership Team: https://ksrct.ac.in/leadershipteam.php"""
    },
    "hod": {
        "keywords": ["hod", "head of department", "head", "department head", "who is hod", "hod name", "hod list"],
        "synonyms": ["department leader", "department chief", "who heads", "who leads"],
        "category": "Faculty",
        "answer": """👨‍🏫 KSRCT HOD List (All Departments):

🔹 Computing & IT:
  • CSE     — Dr. S. Madhavi
  • AIML    — Dr. C. Rajan
  • AI&DS   — Dr. S. Sarumathi
  • CSBS    — Dr. K. Sakthivel
  • IT      — Dr. R. Poonkuzhali
  • MCA     — Dr. Puneitha Prabhu

🔹 Electrical & Electronics:
  • EEE     — Dr. G. Vijayagowri
  • ECE     — Dr. C. Rajasekaran
  • VLSI    — Dr. P. Kumar

🔹 Mechanical & Civil:
  • Mech    — Dr. A. Murugesan
  • Mechat. — Dr. N. Tiruvenkadam
  • Civil   — Dr. P. Magesh Kumar

🔹 Life Sciences:
  • Biotech       — Dr. B. Kalpana
  • Food Tech     — Dr. K. Prabha
  • Textile       — Dr. N. Sukumar

🔹 Management:
  • MBA           — Dr. M. Vijayakumar

🔹 Science & Humanities:
  • Maths         — Dr. K. Senthil Vadivu
  • Physics       — Dr. V. Vasudevan
  • Chemistry     — Dr. T. Sukantha"""
    },
    "cse_faculty": {
        "keywords": ["cse faculty", "cse staff", "computer science faculty", "cse professors"],
        "synonyms": ["cse teachers", "cse lecturers", "cse department people", "cs faculty"],
        "category": "Faculty",
        "answer": """👩‍🏫 CSE Department – Faculty Members:

🔹 HOD: Dr. S. Madhavi — Professor & Head
🔹 Professors: Dr. B. G. Geetha, Dr. A. Gnanabaskaran, Dr. D. Muthusankar
🔹 Associate Professors: Dr. P. Kaladevi, Dr. P. Senthilraja, Dr. K. Poongodi
🔹 Assistant Professors:
  P. Sathishkumar, S. Rajkumar, R. Baskar, T. Subalaxmi,
  M. Saradha, A. Gowthami, S. Vadivel, B. Janani,
  M. Varshana Devi, P. Thangamariappan, K. Kaviarasu,
  S. B. Thamarai Selvi, K. Dinesh Kumar, J. Arun,
  S. Mithuna, R. Revathi, T. Ravi Kumar, Mohana G.
🔹 Non-Teaching: K. Karthi, P. Bhoopathi Rajan, S. Sakthivel, N. Balaji"""
    },
    "it_faculty": {
        "keywords": ["it faculty", "it staff", "information technology faculty", "it professors"],
        "synonyms": ["it teachers", "it lecturers"],
        "category": "Faculty",
        "answer": """👩‍🏫 IT Department – Faculty Members:

🔹 HOD: Dr. R. Poonkuzhali — Professor & Head
🔹 Professors: Dr. J. Nithya, Dr. K. Prasanth, Dr. M. Sangeetha, Dr. S. Karthikeyan
🔹 Associate Professors: Sqn Ldr Dr. V. R. Sadasivam, Dr. R. Chithra, Dr. C. Nallusamy
🔹 Assistant Professors:
  Ms. V. P. Dhivya, Mr. M. Thilakraj, Ms. S. Geetha,
  Mr. N. Anbarasu, Ms. B. Manimegalai, Mr. K. C. Mohanraj,
  Mr. K. Saravanan, Mr. R. Arunkumar, Mr. S. Arulmurugan,
  Mr. P. Dineshkumar, Mr. K. Senthilkumar, Ms. S. Keerthana
🔹 Non-Teaching: T. Chitra, A. Sathiyaraj, P. Sowmiya, N. Suresh"""
    },
    "ece_faculty": {
        "keywords": ["ece faculty", "ece staff", "electronics faculty", "ece professors"],
        "synonyms": ["ece teachers", "electronics lecturers"],
        "category": "Faculty",
        "answer": """👩‍🏫 ECE Department – Faculty Members:

🔹 HOD: Dr. C. Rajasekaran — Professor & Head
🔹 Professors: Dr. K. B. Jayanthi, Dr. P. Kumar, Dr. S. Malarkhodi, Dr. P. Babu, Dr. J. Nithya
🔹 Associate Professors: Dr. S. Gomathi, Dr. S. Vasanthi, Dr. K. Sivasubramanian
🔹 Assistant Professors:
  Mrs. S. S. Thamilselvi, Mrs. K. Vanitha, Dr. D. Mugilan,
  Mrs. M. Devaki, Mr. S. Jayamani
🔹 Non-Teaching: Mr. S. Kandasamy, Mrs. B. Rajeshwari, Mr. B. Dineshbabu"""
    },
    "eee_faculty": {
        "keywords": ["eee faculty", "eee staff", "electrical faculty", "eee professors"],
        "synonyms": ["eee teachers", "electrical lecturers"],
        "category": "Faculty",
        "answer": """👩‍🏫 EEE Department – Faculty Members:

🔹 HOD: Dr. G. Vijayagowri — Professor & Head
🔹 Professors: Dr. M. K. Elango, Dr. P. Aravindan, Dr. T. Venkatesan
🔹 Associate Professors: Dr. R. Balamurugan, Dr. D. Srividhya
🔹 Assistant Professors:
  Mr. S. Srinivasan, Ms. N. Kayalvizhi, Ms. R. Radhamani,
  Mr. N. Rajasekaran, Ms. S. Jaividhya, Mr. A. Thangadurai,
  Mr. M. Dhanapal, Mr. S. Sriram Senthil"""
    },
    "mech_faculty": {
        "keywords": ["mech faculty", "mech staff", "mechanical faculty", "mechanical professors"],
        "synonyms": ["mech teachers", "mechanical lecturers"],
        "category": "Faculty",
        "answer": """👩‍🏫 Mechanical Engineering – Faculty Members:

🔹 HOD: Dr. A. Murugesan — Professor & Head
🔹 Professors: Dr. A. Kumaravel, Dr. P. S. Sampath, Dr. K. Mohan, Dr. S. Gopalakrishnan
🔹 Assistant / Associate Professors: Mr. C. Ramesh, Mr. S. Sakthivel, Mr. S. Karthick
🔹 Non-Teaching: R. Jeevitha, N. Murugesan, A. Ayyavu, R. Dhanasekaran, P. Manikandan"""
    },
    "civil_faculty": {
        "keywords": ["civil faculty", "civil staff", "civil department faculty", "civil professors"],
        "synonyms": ["civil teachers", "civil lecturers"],
        "category": "Faculty",
        "answer": """👩‍🏫 Civil Engineering – Faculty Members:

🔹 HOD: Dr. P. Mageshkumar — Professor & Head
🔹 Professors: Dr. G. Vennila, Dr. N. Ramesh, Dr. S. Ramesh
🔹 Associate Professors: Dr. J. Abdul Bari, Dr. D. Sivakumar
🔹 Assistant Professors:
  Dr. S. Gunasekar, Dr. K. Yuvaraj,
  Dr. K. Vijaya Sundravel, Mr. K. Angu Senthil"""
    },
    "aids_faculty": {
        "keywords": ["aids faculty", "ai ds faculty", "ai&ds faculty", "data science faculty", "ai ds professors"],
        "synonyms": ["ai data science teachers", "aids lecturers"],
        "category": "Faculty",
        "answer": """👩‍🏫 AI & Data Science – Faculty Members:

🔹 HOD: Dr. S. Sarumathi — Professor & Head
🔹 Professors: Dr. G. Karthikeyan, Dr. M. Shyamalagowri
🔹 Associate Professors: Dr. K. Mahalakshmi, Dr. R. Chithra
🔹 Assistant Professors:
  R. Arunkumar, S. Arulmurugan, P. Dineshkumar,
  K. Senthilkumar, S. Keerthana, N. Sathiyapriya,
  S. Pavithra, E. Hemalatha"""
    },
    "aiml_faculty": {
        "keywords": ["aiml faculty", "aiml staff", "ai ml faculty", "aiml professors"],
        "synonyms": ["aiml teachers", "machine learning faculty"],
        "category": "Faculty",
        "answer": """👩‍🏫 AIML – AI & Machine Learning Faculty:

🔹 HOD: Dr. C. Rajan — Professor & Head
🔹 Professor: Dr. R. Poonkuzhali
🔹 Associate Professor: Dr. K. Mahalakshmi
🔹 Assistant Professors:
  Mr. R. Arunkumar, Mr. P. Dineshkumar,
  Mr. K. Senthilkumar, Ms. S. Keerthana, Ms. N. Sathiyapriya"""
    },
    "mba_faculty": {
        "keywords": ["mba faculty", "mba staff", "management faculty", "mba professors"],
        "synonyms": ["mba teachers", "management lecturers", "business faculty"],
        "category": "Faculty",
        "answer": """👩‍🏫 MBA – Management Studies Faculty:

🔹 HOD: Dr. M. Vijayakumar — Professor & Head
🔹 Professors: Dr. R. Hemamalini (HR), Dr. M. Ramakrishnan (Mktg & Finance), Dr. H. Kalaiarasi
🔹 Assistant Professors:
  Mr. V. S. Vijayachander, Dr. E. Kalaivani,
  Dr. M. Mohanraj, Mr. A. S. Ramakrishnan, Mr. S. Arulnandhisivam"""
    },
    "csbs_faculty": {
        "keywords": ["csbs faculty", "csbs staff", "computer science business systems faculty", "csbs professors"],
        "synonyms": ["csbs teachers", "csbs lecturers"],
        "category": "Faculty",
        "answer": """👩‍🏫 CSBS – CS & Business Systems Faculty:

🔹 HOD: Dr. K. Sakthivel — Professor & Head
🔹 Associate Professors: Dr. M. Saradha, Dr. R. Revathi
🔹 Assistant Professors:
  Mr. S. Rajkumar, Ms. T. Subalaxmi,
  Mr. K. Dinesh Kumar, Mr. J. Arun, Ms. S. Mithuna"""
    },
    "exam": {
        "keywords": ["exam", "examination", "result", "mark", "grade", "cgpa", "internal", "external", "coe", "calendar", "schedule"],
        "synonyms": ["test", "assessment", "score", "performance", "academic record", "semester result"],
        "category": "Exams",
        "answer": """📝 KSRCT Examination & Results:

🔹 Examination Portal (COE): https://ksrct.ac.in/coe.php
🔹 ERP Portal (Results & Attendance): https://erp.ksrei.org/PrimeERP_KSR/Login.aspx
🔹 PSDS (Programming Skill Development): https://ksrctdigipro.in/
🔹 Academic Calendar 2024-25: https://ksrct.ac.in/assets/pdf/academic calendar/academic_calendar2024-25.pdf

🔹 Exam Types:
  • Internal Assessments (IA) — conducted by college
  • External Exams — conducted by Anna University

📌 For grievances: https://ksrct.edugrievance.com/"""
    },
    "contact": {
        "keywords": ["contact", "phone", "email", "address", "location", "reach", "call", "website", "map", "fax"],
        "synonyms": ["number", "helpline", "support", "office", "where", "directions", "how to contact"],
        "category": "Contact",
        "answer": """📞 KSRCT Contact Information:

📍 Address: KSR Kalvi Nagar, Tiruchengode - 637 215
   Namakkal District, Tamil Nadu, India

📞 Phone: (04288) 274741 to 274744
📠 Fax: 04288 – 274745
📧 Email: info@ksrct.ac.in | principal@ksrct.ac.in
🌐 Website: www.ksrct.ac.in
📱 Placement: +91 63697 16179 | +91 94455 88688

🔗 Useful Links:
  • Online Fee Payment: https://fees.ksrctdigipro.in/
  • Grievance Portal: https://ksrct.edugrievance.com/
  • Apply Now: https://admission.ksrctdigipro.in/Application

🕐 Office Hours: Mon–Sat, 9:00 AM – 5:00 PM"""
    }
}

# ── Enhanced NLP Engine ────────────────────────────────────────
def normalize(text):
    """Normalize text: lowercase, remove punctuation, collapse spaces."""
    text = text.lower().strip()
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text

def fuzzy_score(a, b):
    """Fuzzy string similarity 0–1."""
    return SequenceMatcher(None, a, b).ratio()

def token_overlap(query_tokens, keyword):
    """Check if keyword tokens appear in query tokens (partial match)."""
    kw_tokens = keyword.split()
    return any(qt in keyword or fuzzy_score(qt, kw_t) > 0.82
               for qt in query_tokens for kw_t in kw_tokens)

def get_response(user_input):
    text = normalize(user_input)
    tokens = text.split()

    # ── Greetings ──
    greetings = ["hi", "hello", "hey", "good morning", "good afternoon",
                 "vanakkam", "hai", "howdy", "greetings", "sup", "good evening"]
    if any(g in text for g in greetings) and len(tokens) <= 5:
        return ("👋 Vanakkam! Welcome to KSRCT AI Assistant!\n\n"
                "I can help you with:\n"
                "• 📚 Courses & Departments\n• 💰 Fee Structure\n"
                "• 🏫 Campus Facilities\n• 📝 Admission Process\n"
                "• 🎓 Scholarships\n• 👨‍🏫 Faculty & HODs\n"
                "• 🎉 Events\n• 💼 Placements\n"
                "• 🚀 Innovation & Research\n• 📝 Exams & Results\n"
                "• 🏆 Rankings\n• 📞 Contact\n\n"
                "What would you like to know? 😊", 1.0)

    # ── Farewells ──
    farewells = ["bye", "goodbye", "thank you", "thanks", "ok bye", "thank", "tata", "cya"]
    if any(f in text for f in farewells) and len(tokens) <= 5:
        return "👋 Thank you! Best of luck with your KSRCT journey! 🎓", 1.0

    # ── Scoring ──
    scores = {}
    for topic, data in knowledge_base.items():
        score = 0.0
        all_keywords = data["keywords"] + data.get("synonyms", [])

        for kw in all_keywords:
            if kw in text:
                # Exact substring match
                weight = 2.0 if kw in data["keywords"] else 1.0
                score += weight
            elif token_overlap(tokens, kw):
                # Token-level fuzzy match
                weight = 1.5 if kw in data["keywords"] else 0.8
                score += weight

        # Fuzzy whole-query similarity against each keyword phrase
        for kw in all_keywords:
            fs = fuzzy_score(text, kw)
            if fs > 0.65:
                score += fs * 1.5

        if score > 0:
            scores[topic] = score

    if not scores:
        return ("🤔 I didn't quite understand that. Try asking about:\n"
                "• Courses  • Fees  • Facilities  • Admission\n"
                "• Scholarships  • Faculty  • Events\n"
                "• Placements  • Innovation  • Exams  • Contact"), 0.0

    best_topic = max(scores, key=scores.get)
    best_score = scores[best_topic]

    # Normalize confidence (cap at 1.0)
    max_possible = len(knowledge_base[best_topic]["keywords"]) * 2.0
    confidence = min(best_score / max(max_possible * 0.4, 1), 1.0)

    return knowledge_base[best_topic]["answer"], confidence

# ── Session State ──────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "bot", "text": (
            "👋 Vanakkam! I am the KSRCT AI Assistant.\n\n"
            "I can help you with Courses, Fees, Facilities, Admission, Scholarships, "
            "Faculty, Events, Placements, Innovation, Exams, and Contact info.\n\n"
            "What would you like to know? 😊"
        ), "time": datetime.now().strftime("%I:%M %p"), "confidence": 1.0}
    ]
if "total_queries" not in st.session_state:
    st.session_state.total_queries = 0
if "topic_counts" not in st.session_state:
    st.session_state.topic_counts = {}
if "chat_input_key" not in st.session_state:
    st.session_state.chat_input_key = 0

# ── Helper: send message ───────────────────────────────────────
def send_message(text):
    text = text.strip()
    if not text:
        return
    now = datetime.now().strftime("%I:%M %p")
    st.session_state.messages.append({"role": "user", "text": text, "time": now})
    response, confidence = get_response(text)
    st.session_state.messages.append({"role": "bot", "text": response, "time": now, "confidence": confidence})
    st.session_state.total_queries += 1
    # Track topic
    for topic, data in knowledge_base.items():
        if data["answer"] == response:
            cat = data.get("category", "Other")
            st.session_state.topic_counts[cat] = st.session_state.topic_counts.get(cat, 0) + 1
    st.session_state.chat_input_key += 1

# ── SIDEBAR DASHBOARD ──────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding: 12px 0 8px;'>
      <div style='font-size:2.5em;'>🎓</div>
      <div style='font-family:"Plus Jakarta Sans",sans-serif; font-size:1.1em; font-weight:800; color:white;'>KSRCT</div>
      <div style='font-size:0.72em; opacity:0.7; color:white;'>AI Assistant Dashboard</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sidebar-section">📊 Session Stats</div>', unsafe_allow_html=True)

    total_msgs = len([m for m in st.session_state.messages if m["role"] == "user"])
    bot_msgs   = len([m for m in st.session_state.messages if m["role"] == "bot"])

    st.markdown(f"""
    <div class="metric-grid">
      <div class="metric-card">
        <div class="metric-value">{total_msgs}</div>
        <div class="metric-label">Questions Asked</div>
      </div>
      <div class="metric-card">
        <div class="metric-value">{bot_msgs}</div>
        <div class="metric-label">Answers Given</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # Avg confidence
    confidences = [m.get("confidence", 1.0) for m in st.session_state.messages if m["role"] == "bot" and m.get("confidence", 1.0) < 1.0]
    avg_conf = (sum(confidences) / len(confidences) * 100) if confidences else 0
    if confidences:
        st.markdown(f"""
        <div class="metric-card" style="margin-top:4px;">
          <div class="metric-value">{avg_conf:.0f}%</div>
          <div class="metric-label">Avg Answer Confidence</div>
        </div>
        """, unsafe_allow_html=True)

    # Topic frequency
    if st.session_state.topic_counts:
        st.markdown('<div class="sidebar-section">🔥 Topics Explored</div>', unsafe_allow_html=True)
        sorted_topics = sorted(st.session_state.topic_counts.items(), key=lambda x: x[1], reverse=True)
        for topic, count in sorted_topics[:6]:
            pct = int(count / sum(st.session_state.topic_counts.values()) * 100)
            st.markdown(f"""
            <div style="margin: 5px 0;">
              <div style="display:flex; justify-content:space-between; font-size:0.78em; margin-bottom:3px;">
                <span>{topic}</span><span style="opacity:0.7;">{count}x</span>
              </div>
              <div style="background:rgba(255,255,255,0.12); border-radius:20px; height:5px; overflow:hidden;">
                <div style="background:linear-gradient(90deg,#38bdf8,#818cf8); width:{pct}%; height:100%; border-radius:20px;"></div>
              </div>
            </div>
            """, unsafe_allow_html=True)

    # College quick info
    st.markdown('<div class="sidebar-section">🏫 College At A Glance</div>', unsafe_allow_html=True)
    facts = [
        ("📅", "Founded", "1994"),
        ("🗺️", "Location", "Tiruchengode, TN"),
        ("🌿", "Campus", "300 Acres"),
        ("⭐", "NAAC Grade", "A++ (3.56)"),
        ("🏅", "NBA Courses", "9 Tier-I"),
        ("🎓", "Faculty", "500+"),
        ("🔬", "PhD Programs", "20"),
        ("🏢", "TNEA Code", "2607"),
    ]
    for icon, label, val in facts:
        st.markdown(f"""
        <div style="display:flex; justify-content:space-between; font-size:0.78em; padding:4px 0; border-bottom:1px solid rgba(255,255,255,0.08);">
          <span style="opacity:0.75;">{icon} {label}</span>
          <span style="font-weight:600; color:#7dd3fc;">{val}</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = [
            {"role": "bot", "text": "Chat cleared! How can I help you? 😊",
             "time": datetime.now().strftime("%I:%M %p"), "confidence": 1.0}
        ]
        st.session_state.topic_counts = {}
        st.session_state.total_queries = 0
        st.rerun()

# ── MAIN CHAT AREA ─────────────────────────────────────────────
st.markdown("""
<div class="chat-header">
  <div style="font-size:2.2em;">🎓</div>
  <div>
    <h1>KSRCT AI Assistant</h1>
    <p>K S Rangasamy College of Technology — Intelligent Chatbot
       <span class="badge">NAAC A++</span>
       <span class="badge">NBA Accredited</span>
       <span class="badge">NIRF 201–300</span>
    </p>
  </div>
</div>
""", unsafe_allow_html=True)

# Quick Buttons
st.markdown('<div class="quick-label">⚡ Quick Questions</div>', unsafe_allow_html=True)
quick = {
    "📚 Courses":       "What courses are offered at KSRCT?",
    "💰 Fees":          "What is the fee structure?",
    "📝 Admission":     "How to apply for admission at KSRCT?",
    "🏫 Facilities":    "What are the campus facilities?",
    "🎓 Scholarship":   "What scholarships are available?",
    "💼 Placements":    "What is the placement record?",
    "🏆 Rankings":      "What are KSRCT accreditations?",
    "👨‍🏫 HOD List":     "Show me the HOD list of all departments",
    "🎉 Events":        "What events happen at KSRCT?",
    "🚀 Innovation":    "Tell me about innovation and startups",
    "📝 Exams":         "How to check exam results?",
    "📞 Contact":       "What is the contact information?",
}
cols = st.columns(6)
for i, (label, query) in enumerate(quick.items()):
    with cols[i % 6]:
        if st.button(label, key=f"q_{i}", use_container_width=True):
            send_message(query)
            st.rerun()

st.markdown("<br>", unsafe_allow_html=True)

# Chat Display
chat_html = '<div class="chat-box" id="chat-end">'
for msg in st.session_state.messages:
    t = msg.get("time", "")
    if msg["role"] == "user":
        txt = msg["text"].replace("\n", "<br>")
        chat_html += f"""
        <div class="user-row">
          <div>
            <div class="user-bubble">{txt}</div>
            <div class="msg-time">{t}</div>
          </div>
          <div class="avatar avatar-user">👤</div>
        </div>"""
    else:
        txt  = msg["text"].replace("\n", "<br>")
        conf = msg.get("confidence", 1.0)
        if conf >= 0.6:
            badge = f'<span class="conf-badge conf-high">✓ {int(conf*100)}%</span>'
        elif conf >= 0.3:
            badge = f'<span class="conf-badge conf-medium">~ {int(conf*100)}%</span>'
        elif conf > 0:
            badge = f'<span class="conf-badge conf-low">? {int(conf*100)}%</span>'
        else:
            badge = ""
        chat_html += f"""
        <div class="bot-row">
          <div class="avatar avatar-bot">🎓</div>
          <div>
            <div class="bot-bubble">{txt}{badge}</div>
            <div class="msg-time">{t}</div>
          </div>
        </div>"""
chat_html += '</div>'
st.markdown(chat_html, unsafe_allow_html=True)

# Input
col1, col2 = st.columns([5, 1])
with col1:
    user_input = st.text_input(
        "", placeholder="Ask anything about KSRCT...",
        label_visibility="collapsed",
        key=f"input_{st.session_state.chat_input_key}"
    )
with col2:
    send = st.button("Send 🎓", use_container_width=True, type="primary")

if send and user_input and user_input.strip():
    send_message(user_input)
    st.rerun()

st.markdown("""
<center><small style="color:#94a3b8; font-size:0.75em;">
🎓 KSRCT AI Assistant · Enhanced NLP Engine · Data from ksrct.ac.in · Built with Python & Streamlit
</small></center>
""", unsafe_allow_html=True)
