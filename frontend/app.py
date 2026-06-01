import streamlit as st
import requests
import json

# ── PAGE CONFIG ───────────────────────────────────────────────
st.set_page_config(
    page_title="Sprint Management System",
    page_icon="🚀",
    layout="wide"
)

st.title("🚀 Intelligent Sprint Management System")
st.caption("Multi-agent AI system powered by LangGraph + Groq")

BACKEND_URL = "http://localhost:8000"

# ── SAMPLE DATA ───────────────────────────────────────────────
SAMPLE_BACKLOG = json.dumps([
    {"id": "B1", "title": "fix login", "description": "login page is broken"},
    {"id": "B2", "title": "add search", "description": "users need search functionality"},
    {"id": "B3", "title": "payment gateway", "description": "integrate stripe"},
    {"id": "B4", "title": "email notifications", "description": "send emails on signup"},
    {"id": "B5", "title": "dashboard charts", "description": "add analytics charts"}
], indent=2)

SAMPLE_TEAM = json.dumps([
    {"name": "Ali",   "skills": ["Python", "FastAPI", "PostgreSQL"], "capacity_hours": 40, "level": "senior"},
    {"name": "Sara",  "skills": ["React", "JavaScript", "CSS"],      "capacity_hours": 40, "level": "mid"},
    {"name": "Usman", "skills": ["Python", "Django", "Redis"],       "capacity_hours": 32, "level": "junior"}
], indent=2)

SAMPLE_PAST_SPRINTS = json.dumps([
    {
        "sprint": "Sprint 1",
        "planned_points": 24, "completed_points": 18,
        "blockers": ["unclear requirements on payment feature", "developer sick for 2 days"],
        "velocity": 18
    },
    {
        "sprint": "Sprint 2",
        "planned_points": 20, "completed_points": 20,
        "blockers": ["none"],
        "velocity": 20
    }
], indent=2)


# ── TABS ──────────────────────────────────────────────────────
tab_input, tab_plan, tab_risks, tab_assignments, tab_retro, tab_report = st.tabs([
    "📥 Input", "📋 Sprint Plan", "⚠️ Risks", "👥 Assignments", "🔄 Retro", "📊 Final Report"
])


# ── TAB 1: INPUT ──────────────────────────────────────────────
with tab_input:
    st.subheader("Enter Sprint Data")

    col1, col2 = st.columns(2)

    with col1:
        backlog_input = st.text_area(
            "📝 Backlog (JSON)",
            value=SAMPLE_BACKLOG,
            height=280,
            help="List of backlog items. Each item needs id, title, description."
        )
        team_input = st.text_area(
            "👥 Team (JSON)",
            value=SAMPLE_TEAM,
            height=200,
            help="List of team members with name, skills, capacity_hours, level."
        )

    with col2:
        past_sprints_input = st.text_area(
            "📈 Past Sprints (JSON)",
            value=SAMPLE_PAST_SPRINTS,
            height=200,
            help="Historical sprint data for retrospective analysis."
        )

        st.markdown("### How it works")
        st.markdown("""
        1. **Agent 1 — Groomer** cleans your backlog *(Reflection)*
        2. **Agent 2 — Planner** selects sprint tasks *(ReAct)*
        3. **Agent 3 — Risk Detector** finds blockers *(Reflection)*
        4. **Agent 4 — Allocator** assigns tasks to devs *(Tool Use)*
        5. **Agent 5 — Retro** writes retrospective *(Multi-Agent)*
        6. **Synthesizer** combines everything into a final report
        """)

    # Run button
    if st.button("🚀 Run Sprint Analysis", type="primary", use_container_width=True):
        try:
            backlog      = json.loads(backlog_input)
            team         = json.loads(team_input)
            past_sprints = json.loads(past_sprints_input)
        except json.JSONDecodeError as e:
            st.error(f"❌ Invalid JSON: {e}")
            st.stop()

        with st.spinner("⏳ Running 5 agents... this takes 20-40 seconds"):
            try:
                response = requests.post(
                    f"{BACKEND_URL}/sprint",
                    json={"backlog": backlog, "team": team, "past_sprints": past_sprints},
                    timeout=120
                )
                response.raise_for_status()
                data = response.json()
                st.session_state["result"] = data
                st.success("✅ Analysis complete! Check the tabs above.")

            except requests.exceptions.ConnectionError:
                st.error("❌ Cannot connect to backend. Make sure FastAPI is running: `uvicorn main:app --reload`")
            except requests.exceptions.Timeout:
                st.error("❌ Request timed out. The agents are taking too long. Try again.")
            except Exception as e:
                st.error(f"❌ Error: {e}")


# ── HELPER: CHECK IF RESULT EXISTS ───────────────────────────
def get_result():
    return st.session_state.get("result", None)


# ── TAB 2: SPRINT PLAN ────────────────────────────────────────
with tab_plan:
    st.subheader("📋 Sprint Plan")
    result = get_result()
    if not result:
        st.info("Run the analysis first from the Input tab.")
    else:
        sprint_plan = result.get("sprint_plan", [])
        if sprint_plan:
            total_points = sum(t.get("story_points", 0) for t in sprint_plan)
            col1, col2, col3 = st.columns(3)
            col1.metric("Total Tasks",   len(sprint_plan))
            col2.metric("Total Points",  total_points)
            col3.metric("Team Capacity", f"{len(result.get('assignments', []))*8} pts")

            st.markdown("### Selected Tasks")
            for task in sprint_plan:
                priority_color = {"must": "🔴", "should": "🟡", "could": "🟢", "wont": "⚫"}.get(
                    task.get("priority", "").lower(), "⚪"
                )
                with st.expander(f"{priority_color} {task.get('title', 'Unknown')} — {task.get('story_points', 0)} pts"):
                    st.write(f"**ID:** {task.get('id', 'N/A')}")
                    st.write(f"**Priority:** {task.get('priority', 'N/A').upper()}")
                    st.write(f"**Story Points:** {task.get('story_points', 0)}")
                    st.write(f"**Reasoning:** {task.get('reasoning', 'N/A')}")
        else:
            st.warning("No sprint plan data available.")


# ── TAB 3: RISKS ──────────────────────────────────────────────
with tab_risks:
    st.subheader("⚠️ Risk Report")
    result = get_result()
    if not result:
        st.info("Run the analysis first from the Input tab.")
    else:
        risks = result.get("risks", [])
        if risks:
            high   = [r for r in risks if r.get("severity") == "high"]
            medium = [r for r in risks if r.get("severity") == "medium"]
            low    = [r for r in risks if r.get("severity") == "low"]

            col1, col2, col3 = st.columns(3)
            col1.metric("🔴 High",   len(high))
            col2.metric("🟡 Medium", len(medium))
            col3.metric("🟢 Low",    len(low))

            for risk in risks:
                sev = risk.get("severity", "low")
                icon = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(sev, "⚪")
                with st.expander(f"{icon} [{sev.upper()}] {risk.get('description', 'Unknown risk')}"):
                    st.write(f"**Type:** {risk.get('risk_type', 'N/A')}")
                    st.write(f"**Affected Tasks:** {', '.join(risk.get('affected_tasks', []))}")
                    st.write(f"**Mitigation:** {risk.get('mitigation', 'N/A')}")
        else:
            st.success("✅ No risks identified.")


# ── TAB 4: ASSIGNMENTS ────────────────────────────────────────
with tab_assignments:
    st.subheader("👥 Task Assignments")
    result = get_result()
    if not result:
        st.info("Run the analysis first from the Input tab.")
    else:
        assignments = result.get("assignments", [])
        if assignments:
            # Workload per developer
            workload = {}
            for a in assignments:
                dev = a.get("assigned_to", "Unknown")
                pts = a.get("story_points", 0)
                workload[dev] = workload.get(dev, 0) + pts

            st.markdown("### Workload per Developer")
            cols = st.columns(len(workload))
            for i, (dev, pts) in enumerate(workload.items()):
                cols[i].metric(dev, f"{pts} pts")

            st.markdown("### Task Assignments")
            for a in assignments:
                risk_flag = a.get("risk_flag", "none")
                flag_icon = {"high": "🔴", "medium": "🟡", "low": "🟢", "none": ""}.get(risk_flag, "")
                with st.expander(f"{flag_icon} {a.get('task_title', 'Unknown')} → **{a.get('assigned_to', 'TBD')}**"):
                    st.write(f"**Task ID:** {a.get('task_id', 'N/A')}")
                    st.write(f"**Assigned to:** {a.get('assigned_to', 'N/A')}")
                    st.write(f"**Story Points:** {a.get('story_points', 0)}")
                    st.write(f"**Skill Match:** {a.get('skill_match', 'N/A')}")
                    st.write(f"**Risk Flag:** {risk_flag.upper()}")
        else:
            st.warning("No assignment data available.")


# ── TAB 5: RETROSPECTIVE ──────────────────────────────────────
with tab_retro:
    st.subheader("🔄 Sprint Retrospective")
    result = get_result()
    if not result:
        st.info("Run the analysis first from the Input tab.")
    else:
        retro = result.get("retro_report", {})
        if retro:
            col1, col2, col3 = st.columns(3)

            with col1:
                st.markdown("### ✅ Went Well")
                for item in retro.get("went_well", []):
                    st.success(item)

            with col2:
                st.markdown("### ❌ Went Wrong")
                for item in retro.get("went_wrong", []):
                    st.error(item)

            with col3:
                st.markdown("### 🎯 Action Items")
                for item in retro.get("action_items", []):
                    st.info(item)

            st.markdown("### 📈 Trend Analysis")
            st.write(retro.get("trend_analysis", "No trend analysis available."))
        else:
            st.warning("No retrospective data available.")


# ── TAB 6: FINAL REPORT ───────────────────────────────────────
with tab_report:
    st.subheader("📊 Executive Sprint Report")
    result = get_result()
    if not result:
        st.info("Run the analysis first from the Input tab.")
    else:
        report = result.get("final_report", {})
        if report:
            # Recommendation badge
            rec = report.get("recommendation", "proceed")
            rec_color = {
                "proceed": "success",
                "proceed with caution": "warning",
                "replanning needed": "error"
            }.get(rec.lower(), "info")
            getattr(st, rec_color)(f"**Recommendation: {rec.upper()}**")

            st.markdown("### Sprint Summary")
            st.write(report.get("sprint_summary", ""))

            col1, col2, col3 = st.columns(3)
            col1.metric("Total Tasks",   report.get("total_tasks", 0))
            col2.metric("Total Points",  report.get("total_points", 0))
            col3.metric("Capacity Used", report.get("capacity_used", "N/A"))

            col_a, col_b, col_c = st.columns(3)

            with col_a:
                st.markdown("### ⚠️ Top Risks")
                for r in report.get("top_risks", []):
                    st.warning(r)

            with col_b:
                st.markdown("### 👥 Key Assignments")
                for a in report.get("key_assignments", []):
                    st.info(a)

            with col_c:
                st.markdown("### 🎯 Retro Highlights")
                for h in report.get("retro_highlights", []):
                    st.success(h)

            # Download button
            st.download_button(
                label="⬇️ Download Full Report (JSON)",
                data=json.dumps(result, indent=2),
                file_name="sprint_report.json",
                mime="application/json"
            )
        else:
            st.warning("No final report available.")
