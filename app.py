import streamlit as st
import networkx as nx
import pandas as pd
from pyvis.network import Network
import tempfile
import os

st.set_page_config(page_title="NEU Course Graph", layout="wide", page_icon="🎓")

st.markdown("""
<style>
    .stApp { background-color: #1a1a2e; }
    .block-container { padding: 1.5rem 2rem; }
    #MainMenu, footer, header { visibility: hidden; }
    iframe { border: none !important; border-radius: 12px !important; display: block !important; }
    h1, h2, h3, p, label { color: white !important; }
    .stSelectbox > div > div {
        background: rgba(255,255,255,0.06) !important;
        border: 1px solid rgba(255,255,255,0.12) !important;
        border-radius: 10px !important;
        color: white !important;
    }
    .stat-bar { display: flex; gap: 10px; margin: 2px 0 16px 0; flex-wrap: wrap; }
    .stat-pill {
        background: rgba(255,255,255,0.06);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 20px;
        padding: 5px 14px;
        font-size: 12px;
        color: rgba(255,255,255,0.65);
    }
    .stat-pill b { color: white; }
    .info-card {
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.09);
        border-radius: 12px;
        padding: 14px 16px;
        color: white;
        margin-bottom: 10px;
    }
    .stat-row { display: flex; gap: 8px; margin-bottom: 10px; }
    .stat-box {
        flex: 1;
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 10px;
        padding: 12px 8px;
        text-align: center;
        color: white;
    }
    .tag {
        background: rgba(255,255,255,0.11);
        border-radius: 5px;
        padding: 3px 9px;
        font-size: 11px;
        margin: 2px 2px 2px 0;
        display: inline-block;
        color: white;
    }
    .legend-row { display: flex; align-items: center; gap: 8px; margin: 6px 0; font-size: 12px; color: rgba(255,255,255,0.75); }
    .ldot { width: 11px; height: 11px; border-radius: 50%; flex-shrink: 0; }
    .chain-text { font-size: 12px; color: rgba(255,255,255,0.55); line-height: 1.9; }
    .section-label { font-size: 10px; color: rgba(255,255,255,0.35); text-transform: uppercase; letter-spacing: .8px; margin-bottom: 8px; }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    return pd.read_csv("neu_courses.csv")

df = load_data()

color_map = {
    "Core":     "#4e79a7",
    "DS Core":  "#f28e2b",
    "Math":     "#e15759",
    "AI":       "#76b7b2",
    "Elective": "#59a14f",
}

@st.cache_data
def build_graph(_df):
    G = nx.DiGraph()
    for _, row in _df.iterrows():
        G.add_node(row['course_id'],
                   name=row['course_name'],
                   category=row['category'],
                   prereqs=row['prereqs'],
                   color=color_map.get(row['category'], "#999"))
    for _, row in _df.iterrows():
        if row['prereqs'] != 'None':
            for prereq in str(row['prereqs']).split(';'):
                prereq = prereq.strip()
                if prereq in G.nodes:
                    G.add_edge(prereq, row['course_id'])
    return G

G = build_graph(df)

n_courses   = G.number_of_nodes()
n_edges     = G.number_of_edges()
n_cats      = df['category'].nunique()
most_needed = max(G.nodes(), key=lambda n: len(nx.ancestors(G, n)))

# ── Header ─────────────────────────────────────────────────
st.markdown("## 🎓 Northeastern University — CS/DS Prerequisite Graph")
st.markdown(f"""
<div class='stat-bar'>
  <div class='stat-pill'><b>{n_courses}</b> courses</div>
  <div class='stat-pill'><b>{n_edges}</b> prereq connections</div>
  <div class='stat-pill'><b>{n_cats}</b> categories</div>
  <div class='stat-pill'>Most complex: <b>{most_needed}</b> ({len(nx.ancestors(G, most_needed))} prereqs)</div>
</div>
""", unsafe_allow_html=True)

# ── Layout ──────────────────────────────────────────────────
col_graph, col_info = st.columns([3, 1])

with col_info:
    st.markdown("<p class='section-label'>Select a course</p>", unsafe_allow_html=True)
    selected = st.selectbox("", ["— Pick a course —"] + sorted(df['course_id'].tolist()),
                            label_visibility="collapsed")

    st.markdown("""
    <div class='info-card'>
      <p class='section-label'>Categories</p>
      <div class='legend-row'><div class='ldot' style='background:#4e79a7'></div>Core CS</div>
      <div class='legend-row'><div class='ldot' style='background:#f28e2b'></div>DS Core</div>
      <div class='legend-row'><div class='ldot' style='background:#e15759'></div>Math</div>
      <div class='legend-row'><div class='ldot' style='background:#59a14f'></div>Elective</div>
      <div class='legend-row'><div class='ldot' style='background:#76b7b2'></div>AI</div>
    </div>
    """, unsafe_allow_html=True)

    if selected != "— Pick a course —":
        nd          = G.nodes[selected]
        ancestors   = list(nx.ancestors(G, selected))
        descendants = list(nx.descendants(G, selected))
        cat_color   = color_map.get(nd['category'], '#999')

        prereq_tags = (
            "<span style='color:rgba(255,255,255,0.35);font-size:12px'>None — entry level</span>"
            if nd['prereqs'] == 'None'
            else "".join(f"<span class='tag'>{p.strip()}</span>"
                         for p in str(nd['prereqs']).split(';'))
        )

        st.markdown(f"""
        <div class='info-card'>
          <p style='font-size:19px;font-weight:bold;color:white;margin-bottom:2px'>{selected}</p>
          <p style='font-size:12px;color:rgba(255,255,255,0.45);margin-bottom:14px'>{nd['name']}</p>
          <p class='section-label'>Category</p>
          <p style='margin-bottom:12px'>
            <span style='background:{cat_color};padding:3px 12px;border-radius:6px;font-size:12px;color:white'>{nd['category']}</span>
          </p>
          <p class='section-label'>Direct prerequisites</p>
          <p>{prereq_tags}</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class='stat-row'>
          <div class='stat-box'>
            <p style='font-size:30px;font-weight:bold;margin:0'>{len(ancestors)}</p>
            <p style='font-size:10px;color:rgba(255,255,255,0.35);margin:4px 0 0 0'>needed before</p>
          </div>
          <div class='stat-box'>
            <p style='font-size:30px;font-weight:bold;margin:0'>{len(descendants)}</p>
            <p style='font-size:10px;color:rgba(255,255,255,0.35);margin:4px 0 0 0'>unlocked after</p>
          </div>
        </div>
        """, unsafe_allow_html=True)

        if ancestors:
            ordered = sorted(ancestors, key=lambda n: len(nx.ancestors(G, n)))
            chain   = " → ".join(ordered) + f" → <b style='color:white'>{selected}</b>"
            st.markdown(f"""
            <div class='info-card'>
              <p class='section-label'>Full prereq chain</p>
              <p class='chain-text'>{chain}</p>
            </div>""", unsafe_allow_html=True)

        if descendants:
            st.markdown(f"""
            <div class='info-card'>
              <p class='section-label'>Courses this unlocks</p>
              <p class='chain-text'>{'  ·  '.join(sorted(descendants))}</p>
            </div>""", unsafe_allow_html=True)

# ── Graph ───────────────────────────────────────────────────
with col_graph:
    highlighted = set()
    if selected != "— Pick a course —":
        highlighted = set([selected]
                          + list(nx.ancestors(G, selected))
                          + list(nx.descendants(G, selected)))

    net = Network(height="720px", width="100%", directed=True,
                  bgcolor="#1a1a2e", font_color="white")

    for node, data in G.nodes(data=True):
        color      = data['color']
        border_col = data['color']
        size       = 30
        font_col   = "white"
        font_size  = 14

        if highlighted:
            if node == selected:
                size       = 44
                border_col = "#ffffff"
                font_size  = 16
            elif node in highlighted:
                size       = 32
                border_col = data['color']
            else:
                color      = "#1e1e30"
                border_col = "#252538"
                size       = 18
                font_col   = "#252540"
                font_size  = 12

        net.add_node(node,
                     label=node,
                     title=f"{node} — {data['name']} ({data['category']})",
                     color={"background": color, "border": border_col,
                            "highlight": {"background": color, "border": "#ffffff"}},
                     size=size,
                     font={"color": font_col, "size": font_size})

    for src, tgt in G.edges():
        if highlighted:
            ec = "#cccccc" if (src in highlighted and tgt in highlighted) else "#1a1a2a"
            ew = 2 if (src in highlighted and tgt in highlighted) else 1
        else:
            ec, ew = "#44446a", 1.5
        net.add_edge(src, tgt, color=ec, width=ew)

    net.set_options("""
    {
      "physics": {
        "enabled": true,
        "stabilization": {"iterations": 300},
        "barnesHut": {
          "gravitationalConstant": -6000,
          "springLength": 130,
          "springConstant": 0.05,
          "centralGravity": 0.25
        }
      },
      "edges": {
        "arrows": {"to": {"enabled": true, "scaleFactor": 0.6}},
        "smooth": {"type": "curvedCW", "roundness": 0.15}
      },
      "nodes": {"borderWidth": 2, "shadow": false},
      "interaction": {"hover": true, "tooltipDelay": 80}
    }
    """)

    with tempfile.NamedTemporaryFile(delete=False, suffix=".html") as f:
        tmp_path = f.name
    net.save_graph(tmp_path)

    with open(tmp_path, "r", encoding="utf-8") as f:
        graph_html = f.read()

    # Remove pyvis white border
    graph_html = (graph_html
                  .replace("border: 1px solid lightgray;", "border: none;")
                  .replace("border:1px solid lightgray;", "border: none;"))
    os.unlink(tmp_path)

    st.markdown("<style>iframe{border:none!important;}</style>",
                unsafe_allow_html=True)
    st.components.v1.html(graph_html, height=720, scrolling=False)