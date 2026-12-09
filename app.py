import streamlit as st
import pandas as pd
from lms_backend.db import get_connection, load_table, connection_status

st.set_page_config(page_title="Learnova LMS", page_icon="🎓", layout="wide")

st.markdown("""
<style>
  .stApp { background: #f6f8fc; }
  [data-testid="stSidebar"] { background: #111827; }
  [data-testid="stSidebar"] * { color: #f9fafb !important; }
  .hero { padding: 1.5rem 1.7rem; border-radius: 18px;
          background: linear-gradient(115deg,#172554,#2563eb); color: white;
          margin-bottom: 1.2rem; }
  .hero h1 { color: white; margin: 0; }
  .hero p { color: #dbeafe; margin: .35rem 0 0 0; }
  div[data-testid="stMetric"] { background: white; padding: 16px;
      border: 1px solid #e5eaf2; border-radius: 14px; }
  .small-muted { color: #64748b; font-size: .9rem; }
</style>
""", unsafe_allow_html=True)

def get_data(key):
    try:
        return load_table(key)
    except Exception as exc:
        st.warning(f"Could not load '{key}' from Databricks: {exc}")
        return pd.DataFrame()

with st.sidebar:
    st.markdown("## 🎓 LEARNOVA")
    st.caption("Learning Management System")
    page = st.radio("NAVIGATION", [
        "Dashboard", "My Courses", "Quiz Center",
        "Learning Analytics", "AI Learning Assistant", "Backend Status"
    ], key="nav")
    st.divider()
    st.caption("Databricks-powered LMS")

st.markdown("""
<div class="hero">
  <h1>Learning Management System</h1>
  <p>Your learning journey, courses, assessments and AI-powered insights.</p>
</div>
""", unsafe_allow_html=True)

if page == "Dashboard":
    st.subheader("Student Dashboard")
    courses = get_data("courses")
    enrollments = get_data("enrollments")
    attempts = get_data("quiz_attempts")

    c1, c2, c3 = st.columns(3)
    c1.metric("Available courses", len(courses) if not courses.empty else "—")
    c2.metric("Enrollments", len(enrollments) if not enrollments.empty else "—")
    c3.metric("Quiz attempts", len(attempts) if not attempts.empty else "—")

    left, right = st.columns([1.4, 1])
    with left:
        st.markdown("### Recently available courses")
        if courses.empty:
            st.info("No course rows loaded. Configure the courses table in Streamlit secrets.")
        else:
            st.dataframe(courses.head(8), use_container_width=True, hide_index=True)
    with right:
        st.markdown("### Quick actions")
        st.button("📚 Browse courses", use_container_width=True,
                  on_click=lambda: st.session_state.update(_page="My Courses"))
        st.button("📝 Open quiz center", use_container_width=True,
                  on_click=lambda: st.session_state.update(_page="Quiz Center"))
        st.button("📊 View analytics", use_container_width=True,
                  on_click=lambda: st.session_state.update(_page="Learning Analytics"))
        st.caption("Use the navigation menu to open each section.")

elif page == "My Courses":
    st.subheader("📚 Course Catalogue")
    courses = get_data("courses")
    if courses.empty:
        st.info("Connect your Databricks courses table to display the catalogue.")
    else:
        search = st.text_input("Search courses")
        view = courses.copy()
        if search:
            view = view[view.astype(str).apply(
                lambda col: col.str.contains(search, case=False, na=False)
            ).any(axis=1)]
        st.dataframe(view, use_container_width=True, hide_index=True)
        st.caption("Course enrolment actions must be connected to your existing backend write operation.")

elif page == "Quiz Center":
    st.subheader("📝 Quiz Center")
    quizzes = get_data("quizzes")
    attempts = get_data("quiz_attempts")
    tab1, tab2 = st.tabs(["Available quizzes", "My attempts"])
    with tab1:
        if quizzes.empty:
            st.info("Configure the quizzes table to show available assessments.")
        else:
            st.dataframe(quizzes, use_container_width=True, hide_index=True)
    with tab2:
        if attempts.empty:
            st.info("No quiz attempts loaded.")
        else:
            st.dataframe(attempts, use_container_width=True, hide_index=True)
    st.warning("Quiz submission is not wired yet. It must call the actual quiz backend function; do not write quiz results directly from this template.")

elif page == "Learning Analytics":
    st.subheader("📊 Learning Analytics")
    analytics = get_data("analytics")
    attempts = get_data("quiz_attempts")
    if not analytics.empty:
        st.dataframe(analytics, use_container_width=True, hide_index=True)
    elif not attempts.empty:
        st.markdown("#### Quiz attempt data")
        st.dataframe(attempts, use_container_width=True, hide_index=True)
        st.caption("Connect your Quiz Analytics Agent output table here for agent-generated insights.")
    else:
        st.info("Configure the analytics or quiz_attempts table in secrets.toml.")

elif page == "AI Learning Assistant":
    st.subheader("🤖 AI Learning Assistant")
    st.write("Ask questions about your course content.")
    question = st.text_area("Your question", placeholder="Explain the topic I am studying...")
    if st.button("Ask assistant", type="primary"):
        if not question.strip():
            st.error("Enter a question first.")
        else:
            st.info("Frontend is ready. Connect this button to your existing Multi-Agent AI System or serving endpoint.")
            st.code("TODO: call your real LMS agent function / endpoint with the question")
    st.caption("No AI response is fabricated by this starter. The agent integration needs your backend function or endpoint.")

elif page == "Backend Status":
    st.subheader("🔌 Databricks Backend Connection")
    ok, message = connection_status()
    if ok:
        st.success(message)
    else:
        st.error(message)
    st.markdown("#### Configured table mappings")
    try:
        tables = st.secrets.get("tables", {})
        if tables:
            st.json(dict(tables))
        else:
            st.info("No table mappings configured yet.")
    except Exception:
        st.info("Add .streamlit/secrets.toml using the example file.")
    st.markdown("#### Required connection settings")
    st.code("server_hostname\nhttp_path\naccess_token\ncatalog\nschema\ntables")

