import streamlit as st
import pandas as pd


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
        raise ValueError(f"Los valores {a} y {m} no son coprimos (mcd={mcd})")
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


def simular_ciclos(nombre, residuo, modulo_entero, periodo_real_dias, num_ciclos, desplazamiento_base=0):
    sol_tcr, _ = teorema_chino_resto([residuo], [modulo_entero])
    filas = []
    for k in range(1, num_ciclos + 1):
        estimado_dias = desplazamiento_base + sol_tcr + k * modulo_entero
        real_dias = desplazamiento_base + k * periodo_real_dias
        error_dias = abs(estimado_dias - real_dias)
        error_horas = error_dias * 24.0
        error_acumulado_por_ciclo = error_dias / k
        filas.append({
            "Ciclo (k)": k,
            "Estimado TCR (días)": estimado_dias,
            "Real acumulado (días)": round(real_dias, 4),
            "Error absoluto (días)": round(error_dias, 4),
            "Error absoluto (horas)": round(error_horas, 2),
            "Error medio por ciclo (días)": round(error_acumulado_por_ciclo, 5),
        })
    return pd.DataFrame(filas)


def resolver_sistema_tcr(texto_residuos, texto_modulos):
    residuos = [int(x.strip()) for x in texto_residuos.split(",") if x.strip()]
    modulos = [int(x.strip()) for x in texto_modulos.split(",") if x.strip()]
    if len(residuos) != len(modulos) or len(residuos) < 2:
        raise ValueError("Ingresa al menos dos residuos y dos módulos separados por comas.")
    for i in range(len(modulos)):
        for j in range(i + 1, len(modulos)):
            mcd, _, _ = mcd_extendido(modulos[i], modulos[j])
            if mcd != 1:
                raise ValueError(f"Los módulos {modulos[i]} y {modulos[j]} no son coprimos.")
    x_min, M_total = teorema_chino_resto(residuos, modulos)
    return x_min, M_total, residuos, modulos


st.set_page_config(page_title="Sistema Solar y TCR — Streamlit", layout="wide")
st.title("Calculadora Astronómica con Teorema Chino del Resto")
st.write("Simulación de múltiples ciclos, sucesos del sistema solar, cuantificación de error y sistemas de congruencias.")

catalogo_sucesos = {
    "Eclipse — Ciclo Saros (223 meses sinódicos)": {
        "modulo": 6585,
        "periodo_real": 223 * 29.530588853,
        "residuo_defecto": 11,
    },
    "Eclipse — Ciclo Inex (358 meses sinódicos)": {
        "modulo": 10572,
        "periodo_real": 358 * 29.530588853,
        "residuo_defecto": 0,
    },
    "Mercurio — Periodo sinódico": {
        "modulo": 116,
        "periodo_real": 115.8775,
        "residuo_defecto": 0,
    },
    "Venus — Periodo sinódico": {
        "modulo": 584,
        "periodo_real": 583.9214,
        "residuo_defecto": 0,
    },
    "Marte — Periodo sinódico": {
        "modulo": 780,
        "periodo_real": 779.9361,
        "residuo_defecto": 0,
    },
    "Júpiter — Periodo sinódico": {
        "modulo": 399,
        "periodo_real": 398.8840,
        "residuo_defecto": 0,
    },
    "Saturno — Periodo sinódico": {
        "modulo": 378,
        "periodo_real": 378.0919,
        "residuo_defecto": 0,
    },
    "Urano — Periodo sinódico": {
        "modulo": 370,
        "periodo_real": 369.6560,
        "residuo_defecto": 0,
    },
    "Neptuno — Periodo sinódico": {
        "modulo": 367,
        "periodo_real": 367.4867,
        "residuo_defecto": 0,
    },
    "Gran Conjunción Júpiter–Saturno": {
        "modulo": 7253,
        "periodo_real": 7253.46,
        "residuo_defecto": 0,
    },
}

pestana_ciclos, pestana_comparativa, pestana_sistema = st.tabs([
    "Simulador de múltiples ciclos",
    "Comparativa de sucesos del sistema solar",
    "Sistema de congruencias simultáneas (TCR)",
])

with pestana_ciclos:
    col1, col2 = st.columns(2)
    with col1:
        suceso = st.selectbox("Selecciona un suceso astronómico", list(catalogo_sucesos.keys()))
        info = catalogo_sucesos[suceso]
        residuo = st.number_input("Residuo objetivo (r)", value=int(info["residuo_defecto"]), step=1)
        modulo = st.number_input("Módulo entero aproximado (m en días)", value=int(info["modulo"]), min_value=1, step=1)
    with col2:
        periodo_real = st.number_input("Periodo real promedio (días)", value=float(info["periodo_real"]), format="%.6f")
        num_ciclos = st.slider("Cantidad de ciclos a simular (k)", min_value=1, max_value=50, value=10)
        desplazamiento = st.number_input("Día inicial de referencia (opcional)", value=0, step=1)

    df_ciclos = simular_ciclos(suceso, int(residuo), int(modulo), float(periodo_real), int(num_ciclos), int(desplazamiento))

    c1, c2, c3 = st.columns(3)
    ultimo = df_ciclos.iloc[-1]
    c1.metric("Estimación final (ciclo k)", f"{int(ultimo['Estimado TCR (días)'])} días")
    c2.metric("Error acumulado final", f"{ultimo['Error absoluto (días)']} días")
    c3.metric("Error final en horas", f"{ultimo['Error absoluto (horas)']} h")

    st.dataframe(df_ciclos, use_container_width=True)
    st.line_chart(df_ciclos.set_index("Ciclo (k)")[["Error absoluto (días)"]])

with pestana_comparativa:
    st.write("Compara el error tras varios ciclos entre distintos sucesos de eclipses y periodos sinódicos planetarios.")
    ciclos_comp = st.slider("Ciclos para comparar entre sucesos", min_value=1, max_value=30, value=5, key="comp_slider")

    resumen = []
    for nombre, datos in catalogo_sucesos.items():
        est = ciclos_comp * datos["modulo"]
        real = ciclos_comp * datos["periodo_real"]
        err_d = abs(est - real)
        resumen.append({
            "Suceso": nombre,
            "Módulo entero (días)": datos["modulo"],
            "Periodo real (días)": round(datos["periodo_real"], 4),
            f"Estimado {ciclos_comp} ciclos (días)": est,
            f"Real {ciclos_comp} ciclos (días)": round(real, 4),
            f"Error {ciclos_comp} ciclos (días)": round(err_d, 4),
            f"Error {ciclos_comp} ciclos (horas)": round(err_d * 24.0, 2),
        })

    df_comp = pd.DataFrame(resumen)
    st.dataframe(df_comp, use_container_width=True)
    st.bar_chart(df_comp.set_index("Suceso")[[f"Error {ciclos_comp} ciclos (días)"]])

with pestana_sistema:
    st.write("Resuelve $x \\equiv r_i \\pmod{m_i}$ para múltiples módulos coprimos dos a dos y evalúa su desfase frente a periodos reales.")
    col_a, col_b = st.columns(2)
    with col_a:
        txt_residuos = st.text_input("Residuos r_i (separados por coma)", value="2, 5, 7")
    with col_b:
        txt_modulos = st.text_input("Módulos coprimos m_i (separados por coma)", value="11, 13, 17")

    periodo_objetivo = st.number_input("Periodo real de referencia para medir error (días)", value=2431.0, format="%.4f")
    multiplos_M = st.slider("Múltiplos de M_total a inspeccionar", min_value=1, max_value=15, value=5)

    if st.button("Resolver sistema TCR"):
        try:
            x_min, M_total, r_lista, m_lista = resolver_sistema_tcr(txt_residuos, txt_modulos)
            st.success(f"Solución mínima: x ≡ {x_min} (mod {M_total})")

            filas_sis = []
            for n in range(multiplos_M):
                x_k = x_min + n * M_total
                err_d = abs(x_k - periodo_objetivo)
                filas_sis.append({
                    "Índice (n)": n,
                    "x = x_min + n·M (días)": x_k,
                    "Periodo referencia (días)": periodo_objetivo,
                    "Diferencia / error (días)": round(err_d, 4),
                    "Diferencia / error (horas)": round(err_d * 24.0, 2),
                })
            st.dataframe(pd.DataFrame(filas_sis), use_container_width=True)
        except ValueError as exc:
            st.error(str(exc))
