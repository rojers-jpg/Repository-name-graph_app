import streamlit as st
from utils.style import card, section_title
from utils.config import APP_NAME, APP_SUBTITLE, APP_ICON

OBJECTIVES = [
    "Implement vector operations (addition, subtraction, scalar multiplication, dot product, "
    "cross product, magnitude, angle, and projection) with interactive inputs",
    "Visualize vectors in 2D and 3D, including the cross product in three dimensions",
    "Demonstrate geometric transformations (rotation, scaling, reflection, shearing, translation) "
    "using transformation matrices on uploaded images",
    "Build an interactive web application with Python and Streamlit",
    "Deploy the application with GitHub and Streamlit Community Cloud",
]

MENUS = [
    ("➕ Vector Operations and Visualization",
     "<p>Enter vector components, run eight vector operations, and see the results in 2D or 3D. "
     "The cross product is visualized with three-dimensional vectors.</p>"),
    ("🖼️ Geometric Transformations",
     "<p>Upload an image, choose a transformation, adjust its parameters, and compare the original "
     "and transformed image together with the transformation matrix.</p>"),
]

TECH = {
    "Frontend": ["Streamlit", "Matplotlib", "Plotly"],
    "Backend": ["Python", "NumPy", "Pandas", "Pillow"],
    "Concepts": ["Vectors", "Dot & Cross Product", "Projection", "Transformation Matrices",
                 "Homogeneous Coordinates"],
    "Deployment": ["GitHub", "Streamlit Community Cloud"],
    "Design": ["Custom CSS", "Google Fonts"],
}


def render():
    st.markdown(
        f"""
        <div class="hero">
            <span class="eyebrow">{APP_ICON} Linear Algebra • Final Project</span>
            <h1>{APP_NAME}</h1>
            <h2>{APP_SUBTITLE}</h2>
            <p>An interactive web application that connects mathematical concepts, computation,
            and graphical visualization: from vector operations to matrix-based geometric
            transformations of images.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    section_title("🧭 Main Menus")
    cols = st.columns(2)
    for col, (title, body) in zip(cols, MENUS):
        with col:
            card(title, body)

    section_title("🎯 Project Objectives")
    cols = st.columns(2)
    for i, obj in enumerate(OBJECTIVES):
        with cols[i % 2]:
            card(f"Objective {i + 1}", f"<p>{obj}</p>")
            st.write("")

    section_title("🛠️ Technologies Used")
    cols = st.columns(len(TECH))
    for col, (cat, items) in zip(cols, TECH.items()):
        with col:
            badges = "".join(f'<span class="badge">{t}</span>' for t in items)
            card(cat, badges)
