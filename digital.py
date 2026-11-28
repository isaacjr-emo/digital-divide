import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Kenya Digital Divide Dashboard",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .stApp { background-color: #0d1117; color: #e6edf3; }
    [data-testid="stSidebar"] { background-color: #161b22; border-right: 1px solid #30363d; }
    .kpi-card {
        background: linear-gradient(135deg, #1c2128, #21262d);
        border: 1px solid #30363d; border-radius: 10px;
        padding: 18px 16px; text-align: center; margin-bottom: 8px;
    }
    .kpi-value { font-size: 1.9rem; font-weight: 700; color: #58a6ff; line-height: 1.1; }
    .kpi-label { font-size: 0.72rem; color: #8b949e; text-transform: uppercase; letter-spacing: 0.1em; margin-top: 5px; }
    .kpi-sub   { font-size: 0.8rem; color: #c9d1d9; margin-top: 3px; }
    .section-title {
        font-size: 0.68rem; font-weight: 600; color: #58a6ff;
        text-transform: uppercase; letter-spacing: 0.12em;
        margin: 18px 0 10px 0; border-left: 3px solid #58a6ff; padding-left: 10px;
    }
    #MainMenu, footer, header { visibility: hidden; }
    .block-container { padding-top: 0.8rem; padding-bottom: 1rem; }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    df = pd.read_excel("digital_divide.xlsx", sheet_name="ICT_by_county")
    df.columns = df.columns.str.strip()
    df = df[df["region_type"] == "county"].copy()
    df["gender_gap"] = df["internet_use_male_pct"] - df["internet_use_female_pct"]
    return df

df = load_data()

with st.sidebar:
    st.markdown("## 🌍 Kenya ICT Dashboard")
    st.markdown("**KNBS Survey 2023/24**")
    st.markdown(f"*{len(df)} counties*")
    st.divider()
    counties = sorted(df["county"].unique().tolist())
    selected = st.multiselect("Filter Counties", counties, default=counties)
    st.divider()
    metric_choice = st.radio("Primary Metric", ["Internet Use %", "Mobile Ownership %", "Computer Use %"])
    metric_col = {"Internet Use %": "internet_use_total_pct", "Mobile Ownership %": "mobile_own_total_pct", "Computer Use %": "computer_use_total_pct"}[metric_choice]
    st.divider()
    top_n = st.slider("Top N counties", 5, 47, 10)
    st.divider()
    st.caption("Source: KNBS ICT Survey 2023/24")

dff = df[df["county"].isin(selected)].copy()

st.markdown("## 🌍 Kenya Digital Divide Dashboard")
st.markdown("*KNBS Household ICT Survey 2023/24 · 47 Counties*")
st.divider()

k1, k2, k3, k4 = st.columns(4)
top_county = dff.loc[dff["internet_use_total_pct"].idxmax(), "county"] if not dff.empty else "—"
avg_net  = dff["internet_use_total_pct"].mean()
avg_mob  = dff["mobile_own_total_pct"].mean()
avg_gap  = dff["gender_gap"].mean()
avg_comp = dff["computer_use_total_pct"].mean()

for col, val, label, sub in zip(
    [k1, k2, k3, k4],
    [avg_net, avg_mob, avg_gap, avg_comp],
    ["Avg Internet Use", "Avg Mobile Ownership", "Avg Gender Gap", "Avg Computer Use"],
    ["Selected counties", "Selected counties", "Male − Female", f"Top: {top_county}"]
):
    with col:
        st.markdown(f"""<div class="kpi-card">
            <div class="kpi-value">{val:.1f}%</div>
            <div class="kpi-label">{label}</div>
            <div class="kpi-sub">{sub}</div>
        </div>""", unsafe_allow_html=True)

# Row 1
c1, c2 = st.columns([3, 2])
with c1:
    st.markdown('<div class="section-title">Mobile Ownership vs Internet Use by County</div>', unsafe_allow_html=True)
    bar_df = dff[["county","mobile_own_total_pct","internet_use_total_pct"]].sort_values("internet_use_total_pct", ascending=False)
    fig1 = go.Figure()
    fig1.add_trace(go.Bar(x=bar_df["county"], y=bar_df["mobile_own_total_pct"], name="Mobile Ownership", marker_color="#58a6ff", opacity=0.9))
    fig1.add_trace(go.Bar(x=bar_df["county"], y=bar_df["internet_use_total_pct"], name="Internet Use", marker_color="#f78166", opacity=0.9))
    fig1.update_layout(barmode="group", plot_bgcolor="#161b22", paper_bgcolor="#161b22", font_color="#e6edf3",
        legend=dict(orientation="h", y=1.1), margin=dict(t=5,b=60,l=5,r=5), height=320,
        xaxis=dict(tickangle=-45, gridcolor="#21262d"), yaxis=dict(gridcolor="#21262d", title="%"))
    st.plotly_chart(fig1, use_container_width=True)

with c2:
    st.markdown('<div class="section-title">Internet Gender Gap (Male − Female)</div>', unsafe_allow_html=True)
    gap_df = dff[["county","gender_gap"]].sort_values("gender_gap", ascending=True)
    colors = ["#f78166" if v > dff["gender_gap"].mean() else "#58a6ff" for v in gap_df["gender_gap"]]
    fig2 = go.Figure(go.Bar(x=gap_df["gender_gap"], y=gap_df["county"], orientation="h", marker_color=colors,
        text=gap_df["gender_gap"].round(1).astype(str)+"%", textposition="outside"))
    fig2.update_layout(plot_bgcolor="#161b22", paper_bgcolor="#161b22", font_color="#e6edf3",
        margin=dict(t=5,b=5,l=5,r=40), height=320,
        xaxis=dict(gridcolor="#21262d", title="Gap (%)"), yaxis=dict(gridcolor="#21262d"))
    st.plotly_chart(fig2, use_container_width=True)

# Row 2
c3, c4 = st.columns([2, 3])
with c3:
    st.markdown(f'<div class="section-title">Top {top_n} Counties — {metric_choice}</div>', unsafe_allow_html=True)
    rank_df = dff[["county", metric_col]].sort_values(metric_col, ascending=False).head(top_n)
    fig3 = go.Figure(go.Bar(x=rank_df[metric_col], y=rank_df["county"], orientation="h", marker_color="#3fb950",
        text=rank_df[metric_col].round(1).astype(str)+"%", textposition="outside"))
    fig3.update_layout(plot_bgcolor="#161b22", paper_bgcolor="#161b22", font_color="#e6edf3",
        margin=dict(t=5,b=5,l=5,r=40), height=340,
        xaxis=dict(gridcolor="#21262d"), yaxis=dict(autorange="reversed"))
    st.plotly_chart(fig3, use_container_width=True)

with c4:
    st.markdown('<div class="section-title">Mobile Ownership vs Internet Use — Scatter</div>', unsafe_allow_html=True)
    fig4 = px.scatter(dff, x="mobile_own_total_pct", y="internet_use_total_pct", text="county",
        color="gender_gap", color_continuous_scale="RdBu_r",
        labels={"mobile_own_total_pct":"Mobile Ownership %","internet_use_total_pct":"Internet Use %","gender_gap":"Gender Gap"})
    fig4.update_traces(textposition="top center", marker=dict(size=9))
    fig4.update_layout(plot_bgcolor="#161b22", paper_bgcolor="#161b22", font_color="#e6edf3",
        margin=dict(t=5,b=5,l=5,r=5), height=340,
        xaxis=dict(gridcolor="#21262d"), yaxis=dict(gridcolor="#21262d"))
    st.plotly_chart(fig4, use_container_width=True)

# Row 3
st.markdown('<div class="section-title">Male vs Female Internet Use — All Selected Counties</div>', unsafe_allow_html=True)
gen_df = dff[["county","internet_use_male_pct","internet_use_female_pct"]].sort_values("internet_use_male_pct", ascending=False)
fig5 = go.Figure()
fig5.add_trace(go.Bar(x=gen_df["county"], y=gen_df["internet_use_male_pct"], name="Male", marker_color="#58a6ff"))
fig5.add_trace(go.Bar(x=gen_df["county"], y=gen_df["internet_use_female_pct"], name="Female", marker_color="#f78166"))
fig5.update_layout(barmode="group", plot_bgcolor="#161b22", paper_bgcolor="#161b22", font_color="#e6edf3",
    legend=dict(orientation="h", y=1.06), margin=dict(t=5,b=60,l=5,r=5), height=270,
    xaxis=dict(tickangle=-45, gridcolor="#21262d"), yaxis=dict(gridcolor="#21262d", title="Internet Use (%)"))
st.plotly_chart(fig5, use_container_width=True)

# Row 4
st.markdown('<div class="section-title">Computer Use — Male vs Female</div>', unsafe_allow_html=True)
comp_df = dff[["county","computer_use_male_pct","computer_use_female_pct"]].sort_values("computer_use_male_pct", ascending=False)
fig6 = go.Figure()
fig6.add_trace(go.Bar(x=comp_df["county"], y=comp_df["computer_use_male_pct"], name="Male", marker_color="#d2a8ff"))
fig6.add_trace(go.Bar(x=comp_df["county"], y=comp_df["computer_use_female_pct"], name="Female", marker_color="#ffa657"))
fig6.update_layout(barmode="group", plot_bgcolor="#161b22", paper_bgcolor="#161b22", font_color="#e6edf3",
    legend=dict(orientation="h", y=1.06), margin=dict(t=5,b=60,l=5,r=5), height=260,
    xaxis=dict(tickangle=-45, gridcolor="#21262d"), yaxis=dict(gridcolor="#21262d", title="Computer Use (%)"))
st.plotly_chart(fig6, use_container_width=True)

with st.expander("📊 View Raw Data"):
    cols = ["county","internet_use_total_pct","internet_use_male_pct","internet_use_female_pct",
            "mobile_own_total_pct","computer_use_total_pct","gender_gap"]
    st.dataframe(dff[cols].sort_values("internet_use_total_pct", ascending=False).reset_index(drop=True), use_container_width=True)
    st.download_button("⬇️ Download CSV", dff.to_csv(index=False).encode("utf-8"), "kenya_ict_filtered.csv", "text/csv")
