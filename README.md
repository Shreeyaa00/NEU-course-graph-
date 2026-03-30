# NEU CS/DS Prerequisite Graph

An interactive visualization of Northeastern University's CS and DS 
course prerequisite relationships.

## Features
- 34 courses across 5 categories (Core CS, DS, Math, AI, Elective)
- 40 prereq connections visualized as a directed graph
- Click any course to highlight its full prerequisite chain
- See how many courses are needed before and unlocked after each course
- Stats bar showing graph complexity

## Built With
- Python, NetworkX, PyVis, Streamlit

## How to Run
pip install streamlit networkx pyvis pandas

streamlit run app.py
