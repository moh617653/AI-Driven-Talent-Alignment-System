import streamlit as st
import pandas as pd
import os
import time
from utils.cv_parser import extract_text
from utils.jd_parser import clean_text
from utils.matcher import (
    categorize_skills,
    compute_cv_strength_breakdown,
    severity_buckets,
)
from utils.visualization import (
    plot_animated_donut,
    plot_radar,
    plot_gauge,
    plot_category_bars,
)

# ──────────────────────────────────────────────
#  PAGE CONFIG
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="Talent Intelligence & CV Matching Platform",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ──────────────────────────────────────────────
#  LOAD CSS
# ──────────────────────────────────────────────
def load_css():
    css_path = os.path.join("assets", "styles.css")
    if os.path.exists(css_path):
        with open(css_path, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()


# ──────────────────────────────────────────────
#  ANIMATED PARTICLES BACKGROUND
# ──────────────────────────────────────────────
st.markdown("""
<style>
@keyframes float1 { 0%,100%{transform:translate(0,0) scale(1);} 50%{transform:translate(30px,-40px) scale(1.1);} }
@keyframes float2 { 0%,100%{transform:translate(0,0) scale(1);} 50%{transform:translate(-25px,35px) scale(0.9);} }
@keyframes float3 { 0%,100%{transform:translate(0,0) scale(1);} 50%{transform:translate(40px,20px) scale(1.05);} }
@keyframes float4 { 0%,100%{transform:translate(0,0);} 50%{transform:translate(-15px,-25px);} }
@keyframes sparkle { 0%,100%{opacity:0.15;transform:scale(0.8);} 50%{opacity:0.4;transform:scale(1.2);} }
.floating-particles {
    position:fixed; top:0; left:0; width:100%; height:100%; pointer-events:none; z-index:0; overflow:hidden;
}
.particle {
    position:absolute; border-radius:50%; opacity:0.12;
}
.p1 { width:300px;height:300px;background:radial-gradient(circle,rgba(201,162,39,0.15),transparent 70%);top:10%;right:5%;animation:float1 18s ease-in-out infinite; }
.p2 { width:200px;height:200px;background:radial-gradient(circle,rgba(15,33,54,0.12),transparent 70%);top:60%;left:3%;animation:float2 22s ease-in-out infinite; }
.p3 { width:150px;height:150px;background:radial-gradient(circle,rgba(201,162,39,0.10),transparent 70%);bottom:15%;right:15%;animation:float3 15s ease-in-out infinite; }
.p4 { width:100px;height:100px;background:radial-gradient(circle,rgba(30,63,106,0.12),transparent 70%);top:35%;left:40%;animation:float4 20s ease-in-out infinite; }
.sparkle-dot {
    position:absolute; width:6px; height:6px; border-radius:50%; background:rgba(201,162,39,0.5);
}
.sd1 { top:20%;left:15%;animation:sparkle 4s ease-in-out infinite; }
.sd2 { top:45%;right:20%;animation:sparkle 5s ease-in-out infinite 1s; }
.sd3 { bottom:30%;left:35%;animation:sparkle 3.5s ease-in-out infinite 0.5s; }
.sd4 { top:70%;right:40%;animation:sparkle 4.5s ease-in-out infinite 2s; }
.sd5 { top:15%;left:60%;animation:sparkle 5.5s ease-in-out infinite 1.5s; }
</style>
<div class="floating-particles">
    <div class="particle p1"></div>
    <div class="particle p2"></div>
    <div class="particle p3"></div>
    <div class="particle p4"></div>
    <div class="sparkle-dot sd1"></div>
    <div class="sparkle-dot sd2"></div>
    <div class="sparkle-dot sd3"></div>
    <div class="sparkle-dot sd4"></div>
    <div class="sparkle-dot sd5"></div>
</div>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────
# ──────────────────────────────────────────────
#  PREMIUM HEADER (with logo)
# ──────────────────────────────────────────────
import base64

logo_path = os.path.join("assets", "logo.png")
logo_b64 = ""
if os.path.exists(logo_path):
    with open(logo_path, "rb") as img_file:
        logo_b64 = base64.b64encode(img_file.read()).decode()

logo_html = ""
if logo_b64:
    logo_html = f'<img src="data:image/png;base64,{logo_b64}" style="width:90px; height:90px; border-radius:14px; object-fit:cover; box-shadow:0 4px 20px rgba(0,0,0,0.3); flex-shrink:0;" />'

st.markdown(f"""
<div class="premium-header">
    <div class="header-glow-left"></div>
    <div style="display:flex; align-items:center; gap:24px;">
        {logo_html}
        <div>
            <div class="header-eyebrow">✦ Enterprise Platform</div>
            <h1 style="
                color: #FFFFFF !important;
                -webkit-text-fill-color: #FFFFFF !important;
                font-size: 28px !important;
                font-weight: 800 !important;
                font-family: 'Plus Jakarta Sans', sans-serif !important;
                margin: 0 !important;
                padding: 0 !important;
                letter-spacing: -0.02em;
                line-height: 1.3;
            ">Talent Intelligence &<br>CV Matching Platform</h1>
            <p style="
                color: #8896A8 !important;
                -webkit-text-fill-color: #8896A8 !important;
                font-size: 13.5px !important;
                font-weight: 400 !important;
                margin: 10px 0 0 0 !important;
                line-height: 1.6;
                max-width: 550px;
            ">Advanced multi-dimensional CV analysis with skill extraction, weighted scoring, gap analysis, and AI-powered recommendations.</p>
            <div style="display:flex; gap:24px; margin-top:16px;">
                <div style="display:flex; align-items:center; gap:6px;">
                    <div style="width:8px;height:8px;border-radius:50%;background:#10B981;box-shadow:0 0 8px rgba(16,185,129,0.4);"></div>
                    <span style="color:#8896A8 !important; -webkit-text-fill-color:#8896A8 !important; font-size:11px !important; font-weight:500;">System Active</span>
                </div>
                <div style="display:flex; align-items:center; gap:6px;">
                    <span style="color:#C9A227 !important; -webkit-text-fill-color:#C9A227 !important; font-size:11px !important; font-weight:600;">v2.0</span>
                    <span style="color:#5A6A7E !important; -webkit-text-fill-color:#5A6A7E !important; font-size:11px !important;">|</span>
                    <span style="color:#8896A8 !important; -webkit-text-fill-color:#8896A8 !important; font-size:11px !important; font-weight:500;">Multi-Engine Matching</span>
                </div>
            </div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────
#  UPLOAD SECTION
# ──────────────────────────────────────────────
st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

col_cv, col_jd = st.columns(2)

with col_cv:
    with st.container(border=True):
        st.markdown("""
        <div class="section-heading">
            <div class="icon-box cv">📄</div>
            <h2 style="margin:0 !important; padding:0 !important;">Upload Candidate CVs</h2>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("Drag and drop one or more resumes — **PDF** or **DOCX** accepted.")
        cv_files = st.file_uploader(
            "upload_cvs",
            type=["pdf", "docx"],
            accept_multiple_files=True,
            label_visibility="collapsed",
        )
        if cv_files:
            st.markdown(f"""
            <div class="file-badge">
                <span class="count">{len(cv_files)}</span>
                <span class="label">file{'s' if len(cv_files) > 1 else ''} ready for analysis</span>
            </div>
            """, unsafe_allow_html=True)

with col_jd:
    with st.container(border=True):
        st.markdown("""
        <div class="section-heading">
            <div class="icon-box jd">📋</div>
            <h2 style="margin:0 !important; padding:0 !important;">Job Description</h2>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("Enter the job requirements below or upload a description file.")
        jd_text_input = st.text_area(
            "jd_text",
            placeholder="Paste the full job description here…",
            height=160,
            label_visibility="collapsed",
        )
        jd_file = st.file_uploader(
            "upload_jd",
            type=["txt", "pdf", "docx"],
            label_visibility="collapsed",
        )


# ──────────────────────────────────────────────
#  ACTION BUTTON
# ──────────────────────────────────────────────
st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)

_, btn_col, _ = st.columns([1, 2, 1])
with btn_col:
    match_clicked = st.button("Run Analysis", use_container_width=True)

st.markdown("<div style='height:0.25rem'></div>", unsafe_allow_html=True)


# ──────────────────────────────────────────────
#  ANALYSIS ENGINE
# ──────────────────────────────────────────────
if match_clicked:
    if not cv_files:
        st.warning("Please upload at least one CV to continue.")
        st.stop()

    jd_text = jd_text_input
    if jd_file:
        jd_text = extract_text(jd_file)

    if not jd_text or not jd_text.strip():
        st.warning("Please provide a Job Description — paste text or upload a file.")
        st.stop()

    # ── Processing ──
    with st.spinner(""):
        progress_bar = st.progress(0, text="Reading candidate CVs…")
        time.sleep(0.2)

        jd_clean = clean_text(jd_text)
        cv_names = []
        cv_texts_raw = []
        cv_texts_clean = []

        for i, cv in enumerate(cv_files):
            cv_names.append(cv.name)
            raw_text = extract_text(cv)
            cv_texts_raw.append(raw_text)
            cv_texts_clean.append(clean_text(raw_text))
            progress_bar.progress(
                int((i + 1) / len(cv_files) * 40),
                text=f"Parsing {cv.name}…"
            )

        # Skill categorization & strength per CV
        progress_bar.progress(50, text="Categorizing skills…")
        time.sleep(0.2)

        cat_results = []       # categorize_skills output per CV
        strength_results = []  # compute_cv_strength_breakdown output per CV
        gap_results = []       # severity_buckets output per CV

        for i, (raw, clean_cv) in enumerate(zip(cv_texts_raw, cv_texts_clean)):
            cat = categorize_skills(jd_clean, clean_cv)
            stren = compute_cv_strength_breakdown(raw, cat)

            # Collect all missing skills across categories
            all_missing = []
            for key in ["technical", "soft", "tools", "domain"]:
                all_missing.extend(cat[key]["missing"])
            all_missing = sorted(set(all_missing))

            gaps = severity_buckets(all_missing)

            cat_results.append(cat)
            strength_results.append(stren)
            gap_results.append(gaps)

            progress_bar.progress(
                50 + int((i + 1) / len(cv_files) * 40),
                text=f"Analyzing {cv_names[i]}…"
            )

        progress_bar.progress(95, text="Generating visualizations…")
        time.sleep(0.2)
        progress_bar.progress(100, text="Analysis complete.")
        time.sleep(0.3)
        progress_bar.empty()

    # ══════════════════════════════════════════
    #  RESULTS
    # ══════════════════════════════════════════
    st.markdown("---")

    overall_scores = [s['overall'] for s in strength_results]
    best_idx = overall_scores.index(max(overall_scores))
    avg_score = round(sum(overall_scores) / len(overall_scores), 1)

    st.markdown("""
    <div class="results-heading">
        <div class="gold-bar"></div>
        <h2 style="margin:0 !important; padding:0 !important;">Matching Results</h2>
    </div>
    """, unsafe_allow_html=True)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("CVs Analyzed", len(cv_files))
    m2.metric("Best Match", f"{overall_scores[best_idx]}%")
    m3.metric("Top Candidate", cv_names[best_idx])
    m4.metric("Average Score", f"{avg_score}%")

    st.markdown("<div style='height:0.75rem'></div>", unsafe_allow_html=True)

    # ── Charts ──
    tab_donut, tab_breakdown, tab_radar, tab_table = st.tabs([
        "🍩 Match Overview", "📊 Score Breakdown", "🕸️ Radar Chart", "📋 Data Table"
    ])

    with tab_donut:
        sorted_indices = sorted(range(len(overall_scores)), key=lambda i: overall_scores[i], reverse=True)
        cols_per_row = min(len(cv_names), 4)
        rank_counter = 0
        for row_start in range(0, len(sorted_indices), cols_per_row):
            row_indices = sorted_indices[row_start:row_start + cols_per_row]
            donut_cols = st.columns(cols_per_row)
            for col_idx, cv_idx in enumerate(row_indices):
                rank_counter += 1
                with donut_cols[col_idx]:
                    fig_d = plot_animated_donut(overall_scores[cv_idx], cv_names[cv_idx], rank=rank_counter)
                    st.plotly_chart(fig_d, use_container_width=True, key=f"donut_{cv_idx}")

    with tab_breakdown:
        st.markdown(f"**Showing breakdown for top candidate: {cv_names[best_idx]}**")
        cat_scores = {
            "Technical": strength_results[best_idx]["technical"],
            "Soft Skills": strength_results[best_idx]["soft"],
            "Tools": strength_results[best_idx]["tools"],
            "Domain": strength_results[best_idx]["domain"],
            "CV Length": strength_results[best_idx]["length"],
        }
        fig_cats = plot_category_bars(cat_scores)
        st.pyplot(fig_cats, use_container_width=True)

    with tab_radar:
        if len(cv_names) >= 2:
            radar_scores = [s / 100.0 for s in overall_scores]
            fig_radar = plot_radar(cv_names, radar_scores)
            st.pyplot(fig_radar, use_container_width=True)
        else:
            st.info("Upload two or more CVs to generate a comparative radar chart.")

    with tab_table:
        df = pd.DataFrame({
            "Rank": range(1, len(cv_names) + 1),
            "Candidate": cv_names,
            "Overall (%)": overall_scores,
            "Technical (%)": [s["technical"] for s in strength_results],
            "Soft Skills (%)": [s["soft"] for s in strength_results],
            "Tools (%)": [s["tools"] for s in strength_results],
            "Domain (%)": [s["domain"] for s in strength_results],
            "Strength": [s["label"] for s in strength_results],
        })
        df = df.sort_values("Overall (%)", ascending=False).reset_index(drop=True)
        df["Rank"] = range(1, len(df) + 1)

        st.dataframe(
            df.style
            .background_gradient(cmap="YlOrBr", subset=["Overall (%)"])
            .format({
                "Overall (%)": "{}%",
                "Technical (%)": "{}%",
                "Soft Skills (%)": "{}%",
                "Tools (%)": "{}%",
                "Domain (%)": "{}%",
            }),
            use_container_width=True,
            hide_index=True,
        )

    # ══════════════════════════════════════════
    #  CV STRENGTH & RECOMMENDATIONS (per CV)
    # ══════════════════════════════════════════
    st.markdown("---")
    st.markdown("""
    <div class="results-heading">
        <div class="gold-bar"></div>
        <h2 style="margin:0 !important; padding:0 !important;">CV Strength & Recommendations</h2>
    </div>
    """, unsafe_allow_html=True)

    if len(cv_names) == 1:
        st.markdown(f"**{cv_names[0]}**")
        cv_tabs = None
    else:
        cv_tabs = st.tabs(cv_names)

    for idx in range(len(cv_names)):
        if cv_tabs is not None:
            container = cv_tabs[idx]
        else:
            container = st.container()

        with container:
            strength = strength_results[idx]
            cat = cat_results[idx]

            # Strength gauge + breakdown
            col_gauge, col_breakdown = st.columns([1, 2])

            with col_gauge:
                fig_gauge = plot_gauge(strength['overall'])
                st.pyplot(fig_gauge, use_container_width=True)

                badge_label = strength['label']
                if badge_label == 'Strong':
                    badge_color = '#16A34A'
                    badge_bg = 'rgba(22,163,74,0.08)'
                elif badge_label == 'Moderate':
                    badge_color = '#D4A72C'
                    badge_bg = 'rgba(212,167,44,0.08)'
                else:
                    badge_color = '#DC2626'
                    badge_bg = 'rgba(220,38,38,0.08)'

                st.markdown(f"""
                <div style="text-align:center; margin-top:-0.5rem;">
                    <span style="
                        display:inline-block;
                        background:{badge_bg};
                        color:{badge_color};
                        font-weight:700;
                        font-size:13px;
                        padding:5px 16px;
                        border-radius:6px;
                        border:1px solid {badge_color}22;
                    ">{badge_label}</span>
                </div>
                """, unsafe_allow_html=True)

            with col_breakdown:
                st.markdown("**Strength Breakdown**")
                dimensions = {
                    "Technical Skills": (strength["technical"], 100),
                    "Soft Skills": (strength["soft"], 100),
                    "Tools & Platforms": (strength["tools"], 100),
                    "Domain Knowledge": (strength["domain"], 100),
                    "CV Length / Depth": (strength["length"], 100),
                }
                for dim_name, (val, max_val) in dimensions.items():
                    pct = val / max_val if max_val else 0
                    bar_color = '#132237' if pct >= 0.7 else ('#C6930A' if pct >= 0.4 else '#DC2626')
                    st.markdown(f"""
                    <div style="margin-bottom:8px;">
                        <div style="display:flex; justify-content:space-between; margin-bottom:3px;">
                            <span style="font-size:12px; font-weight:600; color:#0F1B2D;">{dim_name}</span>
                            <span style="font-size:12px; font-weight:700; color:#64748B;">{val}%</span>
                        </div>
                        <div style="background:#E2E8F0; border-radius:4px; height:8px; overflow:hidden;">
                            <div style="background:{bar_color}; width:{val}%; height:100%; border-radius:4px; transition:width 0.5s ease;"></div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

            # AI Recommendations
            st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
            st.markdown("**AI Recommendations**")

            recs = []
            # Missing skills recommendations
            all_missing = []
            for key in ["technical", "soft", "tools", "domain"]:
                all_missing.extend(cat[key]["missing"])
            all_missing = sorted(set(all_missing))

            if all_missing:
                recs.append({
                    'icon': '🎯', 'category': 'Missing Skills',
                    'text': f"Add the following skills to strengthen your profile: <b>{', '.join(all_missing[:8])}</b>."
                })
            if strength["technical"] < 50:
                recs.append({
                    'icon': '💻', 'category': 'Technical Skills',
                    'text': "Expand your technical skill set — emphasize tools and technologies mentioned in the job description."
                })
            if strength["soft"] < 50:
                recs.append({
                    'icon': '🤝', 'category': 'Soft Skills',
                    'text': "Highlight soft skills such as leadership, teamwork, communication, and problem-solving with concrete examples."
                })
            if strength["domain"] < 50:
                recs.append({
                    'icon': '🏛️', 'category': 'Domain Knowledge',
                    'text': "Emphasize domain-specific experience such as compliance, governance, regulations, and policy work."
                })
            if strength["length"] < 50:
                recs.append({
                    'icon': '📐', 'category': 'CV Structure',
                    'text': "Your CV may be too short. Add more detail to experience descriptions — aim for 400–800 words with clear section headers."
                })
            if not recs:
                recs.append({
                    'icon': '✅', 'category': 'Excellent Match',
                    'text': "This CV is well-structured and aligns strongly with the job description. Fine-tune keyword density for even better results."
                })

            for rec in recs:
                st.markdown(f"""
                <div style="
                    background:#FFFFFF;
                    border:1px solid #E2E8F0;
                    border-left:4px solid #D4A72C;
                    border-radius:8px;
                    padding:12px 16px;
                    margin-bottom:8px;
                ">
                    <div style="font-size:11px; font-weight:700; color:#64748B; text-transform:uppercase; letter-spacing:0.06em; margin-bottom:4px;">
                        {rec['icon']} {rec['category']}
                    </div>
                    <div style="font-size:13px; color:#1E2432; line-height:1.5;">
                        {rec['text']}
                    </div>
                </div>
                """, unsafe_allow_html=True)

    # ══════════════════════════════════════════
    #  GAP ANALYSIS
    # ══════════════════════════════════════════
    st.markdown("---")
    st.markdown("""
    <div class="results-heading">
        <div class="gold-bar"></div>
        <h2 style="margin:0 !important; padding:0 !important;">Gap Analysis — Missing Requirements</h2>
    </div>
    """, unsafe_allow_html=True)

    for idx in range(len(cv_names)):
        cat = cat_results[idx]
        gaps = gap_results[idx]

        # Build table rows
        gap_rows = []
        category_map = [("technical", "Technical"), ("soft", "Soft Skills"), ("tools", "Tools"), ("domain", "Domain")]
        for cat_key, cat_label in category_map:
            for skill in cat[cat_key]["matched"]:
                gap_rows.append({"Skill": skill.title(), "Category": cat_label, "Status": "✅ Matched", "Severity": "—"})
            for skill in cat[cat_key]["missing"]:
                if skill in gaps.get("critical", []):
                    sev = "🔴 Critical"
                elif skill in gaps.get("important", []):
                    sev = "🟡 Important"
                else:
                    sev = "🔵 Minor"
                gap_rows.append({"Skill": skill.title(), "Category": cat_label, "Status": "❌ Missing", "Severity": sev})

        matched_n = sum(1 for r in gap_rows if "Matched" in r["Status"])
        missing_n = sum(1 for r in gap_rows if "Missing" in r["Status"])

        with st.expander(f"📄 {cv_names[idx]}  —  {matched_n} matched · {missing_n} missing", expanded=(idx == best_idx)):
            if gap_rows:
                gap_df = pd.DataFrame(gap_rows)
                # Sort: missing first, then by severity
                sev_order = {"🔴 Critical": 0, "🟡 Important": 1, "🔵 Minor": 2, "—": 3}
                stat_order = {"❌ Missing": 0, "✅ Matched": 1}
                gap_df["_so"] = gap_df["Status"].map(stat_order)
                gap_df["_sv"] = gap_df["Severity"].map(sev_order)
                gap_df = gap_df.sort_values(["_so", "_sv", "Category"]).drop(columns=["_so", "_sv"]).reset_index(drop=True)

                def _style_gap(row):
                    if "Missing" in row["Status"]:
                        return ["background-color: rgba(220,38,38,0.05); color: #B91C1C; font-weight: 600"] * len(row)
                    return ["background-color: rgba(22,163,74,0.04); color: #166534"] * len(row)

                st.dataframe(
                    gap_df.style.apply(_style_gap, axis=1),
                    use_container_width=True,
                    hide_index=True,
                    height=min(38 + len(gap_df) * 35, 420),
                )
            else:
                st.info("No skills data available for gap analysis.")



    # ── Footer ──
    st.markdown("""
    <div class="premium-footer">
        <p>Talent Intelligence & CV Matching Platform
        <span class="gold-dot"></span>Powered by Streamlit
        <span class="gold-dot"></span>© 2026</p>
    </div>
    """, unsafe_allow_html=True)
