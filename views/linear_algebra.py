import streamlit as st


def render():
    st.title("🧬 Aljabar Linear")
    st.write("Materi dan operasi dasar Aljabar Linear.")

    st.divider()

    tab1, tab2, tab3 = st.tabs(
        ["📐 Vektor", "🔢 Matriks", "📊 Operasi Matriks"]
    )

    with tab1:
        st.subheader("Operasi Vektor")

        col1, col2 = st.columns(2)

        with col1:
            st.write("**Vektor A**")
            a1 = st.number_input("A₁", value=1.0, key="a1")
            a2 = st.number_input("A₂", value=2.0, key="a2")

        with col2:
            st.write("**Vektor B**")
            b1 = st.number_input("B₁", value=3.0, key="b1")
            b2 = st.number_input("B₂", value=4.0, key="b2")

        st.write("### Hasil")

        penjumlahan = (a1 + b1, a2 + b2)
        pengurangan = (a1 - b1, a2 - b2)
        dot_product = a1 * b1 + a2 * b2

        st.write(f"**A + B** = {penjumlahan}")
        st.write(f"**A - B** = {pengurangan}")
        st.write(f"**A · B** = {dot_product}")

    with tab2:
        st.subheader("Matriks 2 × 2")

        col1, col2 = st.columns(2)

        with col1:
            st.write("**Matriks A**")
            a11 = st.number_input("A₁₁", value=1.0, key="m_a11")
            a12 = st.number_input("A₁₂", value=2.0, key="m_a12")
            a21 = st.number_input("A₂₁", value=3.0, key="m_a21")
            a22 = st.number_input("A₂₂", value=4.0, key="m_a22")

        with col2:
            st.write("**Matriks B**")
            b11 = st.number_input("B₁₁", value=5.0, key="m_b11")
            b12 = st.number_input("B₁₂", value=6.0, key="m_b12")
            b21 = st.number_input("B₂₁", value=7.0, key="m_b21")
            b22 = st.number_input("B₂₂", value=8.0, key="m_b22")

        st.write("### Matriks A")
        st.table([
            [a11, a12],
            [a21, a22],
        ])

        st.write("### Matriks B")
        st.table([
            [b11, b12],
            [b21, b22],
        ])

    with tab3:
        st.subheader("Operasi Matriks")

        tambah = [
            [a11 + b11, a12 + b12],
            [a21 + b21, a22 + b22],
        ]

        kurang = [
            [a11 - b11, a12 - b12],
            [a21 - b21, a22 - b22],
        ]

        perkalian = [
            [
                a11 * b11 + a12 * b21,
                a11 * b12 + a12 * b22,
            ],
            [
                a21 * b11 + a22 * b21,
                a21 * b12 + a22 * b22,
            ],
        ]

        determinan_a = a11 * a22 - a12 * a21
        determinan_b = b11 * b22 - b12 * b21

        st.write("### A + B")
        st.table(tambah)

        st.write("### A - B")
        st.table(kurang)

        st.write("### A × B")
        st.table(perkalian)

        st.write(f"### Determinan A = `{determinan_a}`")
        st.write(f"### Determinan B = `{determinan_b}`")
        