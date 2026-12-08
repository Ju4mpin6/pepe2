import streamlit as st


def mcd_extendido(a, b):
    if b == 0:
        return a, 1, 0
    mcd, x1, y1 = mcd_extendido(b, a % b)
    x = y1
    y = x1 - (a // b) * y1
    return mcd, x, y


def inverso_modular(a, m):
    mcd, x, _ = mcd_extendido(a % m, m)
    if mcd != 1:
        raise ValueError("Los modulos deben ser coprimos")
    return x % m


def teorema_chino_resto(residuos, modulos):
    producto_total = 1
    for m in modulos:
        producto_total *= m

    solucion = 0
    for r, m in zip(residuos, modulos):
        M_i = producto_total // m
        inv_i = inverso_modular(M_i, m)
        solucion = (solucion + r * M_i * inv_i) % producto_total

    return solucion, producto_total


def estimar_evento(periodo_real_dias, modulo_entero, residuo_objetivo, ciclos):
    dias_tcr, ciclo_total = teorema_chino_resto([residuo_objetivo], [modulo_entero])
    dias_estimados = dias_tcr + ciclos * modulo_entero
    dias_reales = ciclos * periodo_real_dias
    error_dias = abs(dias_estimados - dias_reales)
    error_horas = error_dias * 24.0
    return dias_estimados, dias_reales, error_dias, error_horas, ciclo_total


st.set_page_config(page_title="Eclipses y Sistema Solar (TCR)", layout="centered")
st.title("Eclipses y Sistema Solar con Teorema Chino del Resto")
st.write("Estima ciclos astronómicos con congruencias modulares y revisa el error frente al periodo real en días.")

presets = {
    "Ciclo Saros (eclipse)": {
        "residuo": 11,
        "modulo": 6585,
        "periodo_real": 223 * 29.530588853,
        "ciclos": 1,
    },
    "Conjunción sinódica Júpiter–Saturno": {
        "residuo": 0,
        "modulo": 7253,
        "periodo_real": 7253.46,
        "ciclos": 1,
    },
}

evento = st.selectbox("Evento astronómico", list(presets.keys()))
p = presets[evento]

residuo = st.number_input("Residuo objetivo (r)", value=int(p["residuo"]), step=1)
modulo = st.number_input("Módulo entero en días (m)", value=int(p["modulo"]), min_value=1, step=1)
periodo_real = st.number_input("Periodo real promedio en días", value=float(p["periodo_real"]), format="%.4f")
ciclos = st.number_input("Número de ciclos (k)", value=int(p["ciclos"]), min_value=1, step=1)

if st.button("Calcular"):
    dias_est, dias_real, err_dias, err_horas, ciclo_total = estimar_evento(
        periodo_real, int(modulo), int(residuo), int(ciclos)
    )

    st.divider()
    st.write(f"**Módulo base del sistema:** {ciclo_total} días")
    st.write(f"**Estimación (módulo entero):** {dias_est} días")
    st.write(f"**Periodo real acumulado:** {dias_real:.4f} días")
    st.write(f"**Error absoluto:** {err_dias:.4f} días ({err_horas:.2f} horas)")
