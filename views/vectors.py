"""Menu Vector Operations and Visualization."""
import numpy as np
import streamlit as st
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from utils.style import section_title

C_U, C_V, C_R, C_G, C_O = "#4338ca", "#06b6d4", "#e11d48", "#10b981", "#f59e0b"
EPS = 1e-9


def _g(x):
    x = 0.0 if abs(x) < 1e-12 else float(x)
    return f"{x:.6g}"


def pm(v):
    return r"\begin{pmatrix}" + r"\\".join(_g(x) for x in v) + r"\end{pmatrix}"


def fmt(v):
    return "(" + ", ".join(_g(x) for x in v) + ")"


def _norm(v):
    return float(np.linalg.norm(v))


def _angle_deg(a, b):
    c = float(a @ b) / (_norm(a) * _norm(b))
    return float(np.degrees(np.arccos(np.clip(c, -1.0, 1.0))))


def _arc_points(a, b, r, n=30):
    """Arc points between a and b (slerp), None if parallel."""
    ua, ub = a / _norm(a), b / _norm(b)
    th = float(np.arccos(np.clip(ua @ ub, -1.0, 1.0)))
    if th < 1e-6 or abs(th - np.pi) < 1e-6:
        return None
    ts = np.linspace(0, 1, n)
    return [r * (np.sin((1 - t) * th) * ua + np.sin(t * th) * ub) / np.sin(th) for t in ts]


class Canvas:
    """Unified interface to plot vectors in 2D (Matplotlib) or 3D (Plotly)."""

    def __init__(self, d, points, title=None):
        self.d = d
        pts = np.array([np.zeros(d)] + [np.asarray(p, float) for p in points])
        self.lim = max(float(np.abs(pts).max()) * 1.25, 1.5)
        self.has_legend = False
        if d == 2:
            self.fig, self.ax = plt.subplots(figsize=(5.2, 5.2))
            self.ax.set_xlim(-self.lim, self.lim)
            self.ax.set_ylim(-self.lim, self.lim)
            self.ax.set_aspect("equal")
            self.ax.grid(alpha=.3)
            self.ax.axhline(0, color="#6b7280", lw=1)
            self.ax.axvline(0, color="#6b7280", lw=1)
            if title:
                self.ax.set_title(title, fontsize=10)
        else:
            self.fig = go.Figure()
            axis = dict(range=[-self.lim, self.lim], showbackground=False,
                        gridcolor="#d1d5db", zerolinecolor="#6b7280")
            self.fig.update_layout(
                height=520, margin=dict(l=0, r=0, t=30 if title else 0, b=0),
                title=dict(text=title, font=dict(size=13)) if title else None,
                scene=dict(xaxis=dict(axis, title="x"), yaxis=dict(axis, title="y"),
                           zaxis=dict(axis, title="z"), aspectmode="cube"),
                legend=dict(orientation="h", y=-0.02))

    def arrow(self, vec, origin=None, color=C_U, label=None, dashed=False, width=2.5):
        vec = np.asarray(vec, float)
        o = np.zeros(self.d) if origin is None else np.asarray(origin, float)
        if _norm(vec) < EPS:
            return
        t = o + vec
        if self.d == 2:
            self.ax.annotate("", xy=t, xytext=o, arrowprops=dict(
                arrowstyle="-|>", color=color, lw=width, linestyle="--" if dashed else "-",
                shrinkA=0, shrinkB=0))
            if label:
                self.ax.plot([], [], color=color, lw=width, linestyle="--" if dashed else "-", label=label)
                self.has_legend = True
        else:
            self.fig.add_trace(go.Scatter3d(
                x=[o[0], t[0]], y=[o[1], t[1]], z=[o[2], t[2]], mode="lines",
                line=dict(color=color, width=width * 2, dash="dash" if dashed else "solid"),
                name=label or "", showlegend=bool(label), hoverinfo="name"))
            if not dashed:
                self._cone(t, vec, color)

    def _cone(self, tip, direction, color):
        d = direction / _norm(direction)
        length = min(0.14 * self.lim, 0.4 * _norm(direction))
        radius = 0.35 * length
        a = np.array([1.0, 0, 0]) if abs(d[0]) < 0.9 else np.array([0, 1.0, 0])
        e1 = np.cross(d, a); e1 /= _norm(e1)
        e2 = np.cross(d, e1)
        base = tip - d * length
        n = 16
        ang = np.linspace(0, 2 * np.pi, n, endpoint=False)
        ring = np.array([base + radius * (np.cos(t) * e1 + np.sin(t) * e2) for t in ang])
        verts = np.vstack([tip, ring])
        self.fig.add_trace(go.Mesh3d(
            x=verts[:, 0], y=verts[:, 1], z=verts[:, 2],
            i=[0] * n, j=[1 + k for k in range(n)], k=[1 + (k + 1) % n for k in range(n)],
            color=color, flatshading=True, showlegend=False, hoverinfo="skip"))

    def polygon(self, pts, color=C_U, alpha=0.15, label=None):
        pts = [np.asarray(p, float) for p in pts]
        if self.d == 2:
            P = np.array(pts)
            self.ax.fill(P[:, 0], P[:, 1], color=color, alpha=alpha, label=label)
            self.has_legend = self.has_legend or bool(label)
        else:
            P = np.array(pts)
            self.fig.add_trace(go.Mesh3d(
                x=P[:, 0], y=P[:, 1], z=P[:, 2], i=[0, 0], j=[1, 2], k=[2, 3],
                color=color, opacity=alpha * 2, name=label or "", showlegend=bool(label),
                hoverinfo="skip"))

    def line(self, pts, color=C_O, label=None, dashed=False, width=2):
        P = np.array(pts, float)
        if self.d == 2:
            self.ax.plot(P[:, 0], P[:, 1], color=color, lw=width, linestyle="--" if dashed else "-", label=label)
            self.has_legend = self.has_legend or bool(label)
        else:
            self.fig.add_trace(go.Scatter3d(
                x=P[:, 0], y=P[:, 1], z=P[:, 2], mode="lines",
                line=dict(color=color, width=width * 2, dash="dash" if dashed else "solid"),
                name=label or "", showlegend=bool(label), hoverinfo="name"))

    def unit_circle(self):
        if self.d == 2:
            t = np.linspace(0, 2 * np.pi, 200)
            self.ax.plot(np.cos(t), np.sin(t), color="#9ca3af", lw=1, linestyle=":")
        else:
            u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 30), np.linspace(0, np.pi, 20))
            self.fig.add_trace(go.Surface(
                x=np.cos(u) * np.sin(v), y=np.sin(u) * np.sin(v), z=np.cos(v), opacity=0.12,
                showscale=False, colorscale=[[0, "#9ca3af"], [1, "#9ca3af"]], hoverinfo="skip"))

    def show(self):
        if self.d == 2:
            if self.has_legend:
                self.ax.legend(loc="upper left", fontsize=8)
            self.fig.tight_layout()
            st.pyplot(self.fig)
            plt.close(self.fig)
        else:
            st.plotly_chart(self.fig, width="stretch")


def _vec_input(label, key, defaults, d):
    st.markdown(f"**{label}**")
    cols = st.columns(d)
    return np.array([cols[i].number_input(["x", "y", "z"][i], value=float(defaults[i]),
                                          step=1.0, format="%g", key=f"{key}{i}") for i in range(d)])


def _tab_add(u, v, d):
    w = u + v
    L, R = st.columns([1, 1.2])
    with L:
        st.markdown("**Vector Addition**: add the corresponding components.")
        st.latex(r"\vec{u}+\vec{v}=" + pm(u) + "+" + pm(v) + "=" + pm(w))
        st.metric("Result u + v", fmt(w))
        st.metric("Magnitude ‖u + v‖", f"{_norm(w):.4f}")
        st.caption("Visualization: parallelogram rule. Dashed lines = shifted vector copies (tip-to-tail method).")
    with R:
        c = Canvas(d, [u, v, w], "u + v")
        c.polygon([np.zeros(d), u, w, v], C_R, 0.10)
        c.arrow(u, color=C_U, label="u")
        c.arrow(v, color=C_V, label="v")
        c.arrow(v, origin=u, color=C_V, dashed=True)
        c.arrow(u, origin=v, color=C_U, dashed=True)
        c.arrow(w, color=C_R, label="u + v", width=3)
        c.show()


def _tab_sub(u, v, d):
    w = u - v
    L, R = st.columns([1, 1.2])
    with L:
        st.markdown("**Vector Subtraction**: subtract the corresponding components.")
        st.latex(r"\vec{u}-\vec{v}=" + pm(u) + "-" + pm(v) + "=" + pm(w))
        st.metric("Result u − v", fmt(w))
        st.metric("Magnitude ‖u − v‖ (distance between tips)", f"{_norm(w):.4f}")
        st.caption("u − v points from the tip of v to the tip of u (dashed line).")
    with R:
        c = Canvas(d, [u, v, w], "u − v")
        c.arrow(u, color=C_U, label="u")
        c.arrow(v, color=C_V, label="v")
        c.arrow(w, color=C_R, label="u − v", width=3)
        c.arrow(w, origin=v, color=C_R, dashed=True)
        c.show()


def _tab_scalar(u, v, d):
    L, R = st.columns([1, 1.2])
    with L:
        which = st.radio("Vector to scale", ["u", "v"], horizontal=True, key="sc_which")
        a = u if which == "u" else v
        k = st.slider("Scalar c", -5.0, 5.0, 2.0, 0.1, key="sc_k")
        w = k * a
        st.markdown("**Scalar Multiplication**: multiply each component by c.")
        st.latex(rf"c\,\vec{{{which}}}={_g(k)}\cdot" + pm(a) + "=" + pm(w))
        st.metric(f"Result c·{which}", fmt(w))
        st.metric("Magnitude ‖c·a‖ = |c|·‖a‖", f"{_norm(w):.4f}")
        if abs(k) < EPS:
            st.info("c = 0 → results in the zero vector.")
        elif k < 0:
            st.info("c < 0 → direction is **reversed**.")
        elif k > 1:
            st.info("c > 1 → vector is **stretched** (same direction).")
        elif k < 1:
            st.info("0 < c < 1 → vector is **compressed** (same direction).")
        else:
            st.info("c = 1 → vector remains unchanged.")
    with R:
        c = Canvas(d, [a, w], f"c · {which}")
        c.arrow(a, color=C_U, label=which)
        c.arrow(w, color=C_R, label=f"c · {which}", width=3)
        c.show()


def _tab_dot(u, v, d):
    dot = float(u @ v)
    nu, nv = _norm(u), _norm(v)
    L, R = st.columns([1, 1.2])
    with L:
        st.markdown("**Dot Product**: sum of products of corresponding components (returns a scalar).")
        terms = " + ".join(f"({_g(a)})({_g(b)})" for a, b in zip(u, v))
        st.latex(r"\vec{u}\cdot\vec{v}=\sum_i u_i v_i=" + terms + "=" + _g(dot))
        st.metric("u · v", _g(dot))
        if nu > EPS and nv > EPS:
            th = _angle_deg(u, v)
            st.latex(r"\vec{u}\cdot\vec{v}=\|u\|\|v\|\cos\theta=" + f"{nu:.4f}\\cdot{nv:.4f}\\cdot\\cos({th:.2f}^\\circ)")
            if abs(dot) < 1e-9:
                st.success("u · v = 0 → vectors are **perpendicular (orthogonal)**.")
            elif dot > 0:
                st.info("u · v > 0 → angle is **acute** (< 90°).")
            else:
                st.info("u · v < 0 → angle is **obtuse** (> 90°).")
        else:
            st.warning("One of the vectors is the zero vector.")
    with R:
        c = Canvas(d, [u, v], "u · v and projection of u onto v")
        c.arrow(u, color=C_U, label="u")
        c.arrow(v, color=C_V, label="v")
        if nv > EPS and nu > EPS:
            p = (dot / nv ** 2) * v
            c.line([u, p], C_G, "perpendicular drop to v", dashed=True)
            c.arrow(p, color=C_G, label="proj_v u", width=3)
            arc = _arc_points(u, v, 0.3 * min(nu, nv))
            if arc is not None:
                c.line(arc, C_O, "angle θ")
        c.show()


def _tab_cross():
    st.markdown("**Cross Product** is defined for **3D vectors** only. The result is a vector **perpendicular** to both u and v.")
    c1, c2 = st.columns(2)
    with c1:
        a = _vec_input("Vector u (3D)", "cpu", (2, 1, 0), 3)
    with c2:
        b = _vec_input("Vector v (3D)", "cpv", (0, 2, 1), 3)
    w = np.cross(a, b)
    area = _norm(w)

    L, R = st.columns([1, 1.3])
    with L:
        st.latex(r"\vec{u}\times\vec{v}=\begin{pmatrix}u_2v_3-u_3v_2\\u_3v_1-u_1v_3\\u_1v_2-u_2v_1\end{pmatrix}")
        st.latex(r"=\begin{pmatrix}"
                 rf"({_g(a[1])})({_g(b[2])})-({_g(a[2])})({_g(b[1])})\\"
                 rf"({_g(a[2])})({_g(b[0])})-({_g(a[0])})({_g(b[2])})\\"
                 rf"({_g(a[0])})({_g(b[1])})-({_g(a[1])})({_g(b[0])})"
                 r"\end{pmatrix}=" + pm(w))
        st.metric("u × v", fmt(w))
        m1, m2 = st.columns(2)
        m1.metric("‖u × v‖ = parallelogram area", f"{area:.4f}")
        m2.metric("Triangle area = ½‖u × v‖", f"{area / 2:.4f}")
        st.markdown("**Verification:**")
        st.write(f"• (u × v) · u = **{_g(w @ a)}** and (u × v) · v = **{_g(w @ b)}** → both are 0, confirming orthogonality.")
        st.write(f"• v × u = **{fmt(np.cross(b, a))}** = −(u × v) (not commutative).")
        if area < EPS:
            st.warning("u and v are parallel (or zero) → u × v is the zero vector.")
        st.caption("Right-hand rule: curl fingers from u to v; thumb points along u × v.")
    with R:
        show_rev = st.checkbox("Also show v × u", key="cp_rev")
        pts = [a, b, a + b, w] + ([-w] if show_rev else [])
        c = Canvas(3, pts, "u × v (3D, rotatable)")
        c.polygon([np.zeros(3), a, a + b, b], C_G, 0.18, "parallelogram (area = ‖u × v‖)")
        c.arrow(a, color=C_U, label="u")
        c.arrow(b, color=C_V, label="v")
        c.arrow(w, color=C_R, label="u × v", width=3)
        if show_rev:
            c.arrow(-w, color=C_O, label="v × u", width=3)
        c.show()


def _tab_mag(u, v, d):
    L, R = st.columns([1, 1.2])
    nu, nv = _norm(u), _norm(v)
    with L:
        st.markdown("**Magnitude (Length)** of a vector: square root of the sum of squared components.")
        for name, vec, n in (("u", u, nu), ("v", v, nv)):
            squares = " + ".join(f"({_g(x)})^2" for x in vec)
            st.latex(rf"\|\vec{{{name}}}\|=\sqrt{{{squares}}}={n:.4f}")
        m1, m2 = st.columns(2)
        m1.metric("‖u‖", f"{nu:.4f}")
        m2.metric("‖v‖", f"{nv:.4f}")
        st.markdown("**Unit Vectors** (length 1, same direction):")
        if nu > EPS:
            st.write(f"û = u / ‖u‖ = **{fmt(u / nu)}**")
        if nv > EPS:
            st.write(f"v̂ = v / ‖v‖ = **{fmt(v / nv)}**")
        st.caption("Dotted circle/sphere = set of all unit vectors.")
    with R:
        c = Canvas(d, [u, v], "Magnitude and Unit Vectors")
        c.unit_circle()
        c.arrow(u, color=C_U, label="u")
        c.arrow(v, color=C_V, label="v")
        if nu > EPS:
            c.arrow(u / nu, color=C_R, label="û (unit)", width=3)
        if nv > EPS:
            c.arrow(v / nv, color=C_O, label="v̂ (unit)", width=3)
        c.show()


def _tab_angle(u, v, d):
    nu, nv = _norm(u), _norm(v)
    L, R = st.columns([1, 1.2])
    with L:
        st.markdown("**Angle Between Two Vectors** computed from the dot product.")
        if nu < EPS or nv < EPS:
            st.warning("Angle is undefined for the zero vector.")
        else:
            dot = float(u @ v)
            cos = float(np.clip(dot / (nu * nv), -1, 1))
            th = _angle_deg(u, v)
            st.latex(r"\theta=\arccos\left(\frac{\vec{u}\cdot\vec{v}}{\|\vec{u}\|\|\vec{v}\|}\right)"
                     rf"=\arccos\left(\frac{{{_g(dot)}}}{{{nu:.4f}\cdot{nv:.4f}}}\right)=\arccos({cos:.4f})")
            m1, m2, m3 = st.columns(3)
            m1.metric("θ (degrees)", f"{th:.3f}°")
            m2.metric("θ (radians)", f"{np.radians(th):.4f}")
            m3.metric("cos θ", f"{cos:.4f}")
            if abs(th) < 1e-6:
                st.info("θ = 0° → same direction.")
            elif abs(th - 180) < 1e-6:
                st.info("θ = 180° → opposite direction.")
            elif abs(th - 90) < 1e-6:
                st.success("θ = 90° → perpendicular.")
            elif th < 90:
                st.info("θ is acute (< 90°).")
            else:
                st.info("θ is obtuse (> 90°).")
    with R:
        c = Canvas(d, [u, v], "Angle θ between u and v")
        c.arrow(u, color=C_U, label="u")
        c.arrow(v, color=C_V, label="v")
        if nu > EPS and nv > EPS:
            arc = _arc_points(u, v, 0.35 * min(nu, nv))
            if arc is not None:
                c.line(arc, C_R, f"θ = {_angle_deg(u, v):.1f}°", width=3)
        c.show()


def _tab_proj(u, v, d):
    L, R = st.columns([1, 1.2])
    with L:
        mode = st.radio("Projection direction", ["Project u onto v", "Project v onto u"],
                        horizontal=True, key="pj_mode")
        a, b, na, nb = (u, v, "u", "v") if mode.startswith("Project u") else (v, u, "v", "u")
        nb_len = _norm(b)
        if nb_len < EPS:
            st.warning(f"Vector {nb} is the zero vector; projection is undefined.")
            return
        k = float(a @ b) / nb_len ** 2
        p = k * b
        perp = a - p
        st.markdown(f"**Vector Projection** of {na} onto {nb}:")
        st.latex(rf"\mathrm{{proj}}_{{\vec{{{nb}}}}}\vec{{{na}}}=\frac{{\vec{{{na}}}\cdot\vec{{{nb}}}}}"
                 rf"{{\|\vec{{{nb}}}\|^2}}\,\vec{{{nb}}}=\frac{{{_g(a @ b)}}}{{{_g(nb_len ** 2)}}}"
                 + pm(b) + "=" + pm(p))
        m1, m2 = st.columns(2)
        m1.metric(f"proj_{nb} {na}", fmt(p))
        m2.metric("Scalar projection (component)", f"{(a @ b) / nb_len:.4f}")
        st.markdown(f"Orthogonal component: {na} − proj = **{fmt(perp)}**")
        st.write(f"• Orthogonality check: (orthogonal component) · {nb} = **{_g(perp @ b)}** ≈ 0")
    with R:
        c = Canvas(d, [a, b, p], f"Projection of {na} onto {nb}")
        c.arrow(a, color=C_U if na == "u" else C_V, label=na)
        c.arrow(b, color=C_V if nb == "v" else C_U, label=nb)
        c.arrow(p, color=C_G, label=f"proj_{nb} {na}", width=3)
        c.arrow(perp, origin=p, color=C_R, label="orthogonal component", dashed=True)
        c.show()


def render():
    st.markdown(
        """
        <style>
        /* Pastikan semua teks, label input, metrik, dan judul di Vector Operations hitam tegas */
        [data-testid="stAppViewContainer"] h1,
        [data-testid="stAppViewContainer"] h2,
        [data-testid="stAppViewContainer"] h3,
        [data-testid="stAppViewContainer"] h4,
        [data-testid="stAppViewContainer"] p,
        [data-testid="stAppViewContainer"] label,
        [data-testid="stAppViewContainer"] .stMarkdown,
        [data-testid="stAppViewContainer"] [data-testid="stMetricValue"],
        [data-testid="stAppViewContainer"] [data-testid="stMetricLabel"] {
            color: #111827 !important;
        }
        /* Kotak/kartu hasil atau kontainer berborder jadi pink lembut sesuai tema */
        [data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #fce7f3 !important;
            border: 1.5px solid #f9a8d4 !important;
            border-radius: 16px !important;
        }
        /* Jaga tombol menu tetap teks putih */
        [data-testid="stPopover"] button,
        [data-testid="stPopover"] button * {
            background-color: #1f2937 !important;
            color: #ffffff !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    section_title("➕ Vector Operations and Visualization")
    st.markdown("Enter the components of vectors **u** and **v**, choose the dimension (2D or 3D), and select an operation tab. Results and plots update automatically.")

    dim = st.radio("Vector dimension", ["2D", "3D"], horizontal=True)
    d = 2 if dim == "2D" else 3
    c1, c2 = st.columns(2)
    with c1:
        u = _vec_input("Vector u", "vu", (3, 2, 1), d)
    with c2:
        v = _vec_input("Vector v", "vv", (1, 3, 2), d)
    st.caption(f"u = {fmt(u)},  v = {fmt(v)}.  The **Cross Product (3D)** tab uses its own 3D inputs.")

    tabs = st.tabs(["Addition", "Subtraction", "Scalar Multiplication", "Dot Product",
                    "Cross Product (3D)", "Magnitude", "Angle", "Projection"])
    with tabs[0]:
        _tab_add(u, v, d)
    with tabs[1]:
        _tab_sub(u, v, d)
    with tabs[2]:
        _tab_scalar(u, v, d)
    with tabs[3]:
        _tab_dot(u, v, d)
    with tabs[4]:
        _tab_cross()
    with tabs[5]:
        _tab_mag(u, v, d)
    with tabs[6]:
        _tab_angle(u, v, d)
    with tabs[7]:
        _tab_proj(u, v, d)

