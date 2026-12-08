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
        raise ValueError(f"No existe inverso modular de {a} modulo {m} (mcd={mcd})")
    return x % m


def verificar_coprimalidad_dos_a_dos(modulos):
    for i in range(len(modulos)):
        for j in range(i + 1, len(modulos)):
            mcd, _, _ = mcd_extendido(modulos[i], modulos[j])
            if mcd != 1:
                return False, modulos[i], modulos[j], mcd
    return True, None, None, 1


def construir_tcr_coprimo(residuos, modulos):
    M = 1
    for m in modulos:
        M *= m

    x0 = 0
    detalle = []
    for i, (a_i, m_i) in enumerate(zip(residuos, modulos)):
        M_i = M // m_i
        y_i = inverso_modular(M_i, m_i)
        termino = a_i * M_i * y_i
        x0 = (x0 + termino) % M
        detalle.append({
            "i": i + 1,
            "a_i": a_i,
            "m_i": m_i,
            "M_i = M / m_i": M_i,
            "y_i (inverso mod m_i)": y_i,
            "a_i * M_i * y_i": termino,
        })

    return x0, M, pd.DataFrame(detalle)


def simular_ciclos_celestes(
    residuo_base,
    modulo_discreto,
    duracion_continua_real,
    num_ciclos,
    meses_por_ciclo=1,
    duracion_mes_real=None,
):
    x0, _ = construir_tcr_coprimo([residuo_base], [modulo_discreto])[:2]
    filas = []
    for k in range(1, num_ciclos + 1):
        tiempo_discreto = x0 + k * modulo_discreto
        tiempo_continuo = k * duracion_continua_real
        error_dias = abs(tiempo_discreto - tiempo_continuo)
        error_horas = error_dias * 24.0
        fila = {
            "Ciclo (k)": k,
            "Instante discreto TCR (días)": tiempo_discreto,
            "Duración continua real (días)": round(tiempo_continuo, 4),
            "Error acumulado (días)": round(error_dias, 4),
            "Error acumulado (horas)": round(error_horas, 2),
        }
        if duracion_mes_real is not None:
            meses_acumulados = k * meses_por_ciclo
            tiempo_meses_reales = meses_acumulados * duracion_mes_real
            fila["Meses acumulados"] = meses_acumulados
            fila["Desfase vs mes real (días)"] = round(abs(tiempo_discreto - tiempo_meses_reales), 4)
        filas.append(fila)
    return pd.DataFrame(filas)


st.set_page_config(
    page_title="Teorema Chino del Residuo y Ciclos Celestes",
    layout="wide",
)
st.title("Teorema Chino del Residuo: Construcción Algebraica y Ciclos Celestes")
st.write(
    "Resolución de congruencias lineales en Z, verificación de coprimalidad y análisis discreto vs. continuo de ciclos lunares y Saros."
)

# Datos del documento (meses lunares y ciclo de Saros)
MES_SINODICO = 29.53
MES_DRACONICO = 27.21
MES_ANOMALISTICO = 27.55

SAROS_MESES_SINODICOS = 223
SAROS_MESES_DRACONICOS = 242
SAROS_MESES_ANOMALISTICOS = 239

SAROS_DIAS_SINODICO = 6585.32
SAROS_DIAS_DRACONICO = 6585.36
SAROS_DIAS_ANOMALISTICO = 6585.54

pestana_tcr, pestana_ciclos, pestana_saros = st.tabs([
    "Construcción TCR y Congruencias",
    "Simulación de Ciclos y Error Continuo",
    "Ciclo de Saros y Meses Lunares",
])

with pestana_tcr:
    st.subheader("Sistema de congruencias: x ≡ a_i (mod m_i)")
    col1, col2 = st.columns(2)
    with col1:
        txt_residuos = st.text_input("Residuos a_i (separados por coma)", value="1, 2")
    with col2:
        txt_modulos = st.text_input("Módulos m_i (separados por coma)", value="5, 7")

    if st.button("Construir solución"):
        try:
            residuos = [int(v.strip()) for v in txt_residuos.split(",") if v.strip()]
            modulos = [int(v.strip()) for v in txt_modulos.split(",") if v.strip()]

            if len(residuos) != len(modulos) or len(residuos) == 0:
                st.error("Debe haber la misma cantidad no nula de residuos a_i y módulos m_i.")
            elif any(m <= 0 for m in modulos):
                st.error("Los módulos m_i deben ser enteros positivos.")
            else:
                coprimos, m_a, m_b, d = verificar_coprimalidad_dos_a_dos(modulos)
                if coprimos:
                    x0, M, df_det = construir_tcr_coprimo(residuos, modulos)
                    st.success(f"Módulos coprimos dos a dos. Solución única: x ≡ {x0} (mod {M})")
                    st.write(f"Producto total M = {M} | Clase residual mínima positiva: {x0}")
                    st.dataframe(df_det, use_container_width=True)
                else:
                    st.warning(
                        f"Los módulos {m_a} y {m_b} no son coprimos (mcd = {d}). "
                        "El caso general no coprimo requiere compatibilidad a_i ≡ a_j (mod mcd(m_i, m_j)) y solución módulo mcm."
                    )
                    compatibles = True
                    for i in range(len(residuos)):
                        for j in range(i + 1, len(residuos)):
                            g, _, _ = mcd_extendido(modulos[i], modulos[j])
                            if (residuos[i] - residuos[j]) % g != 0:
                                compatibles = False
                                st.error(
                                    f"Incompatibilidad entre congruencias {i+1} y {j+1}: "
                                    f"{residuos[i]} no es congruente con {residuos[j]} (mod {g})."
                                )
                    if compatibles:
                        st.info("Las congruencias son compatibles entre sí módulo mcd(m_i, m_j).")
        except ValueError as err:
            st.error(str(err))

with pestana_ciclos:
    st.subheader("Simulación de múltiples ciclos: discretización vs. periodo continuo")
    perfiles = {
        "Mes sinódico (fases lunares)": {"m_disc": 30, "real": MES_SINODICO, "r": 0, "meses": 1, "mes_ref": MES_SINODICO},
        "Mes dracónico (nodos orbitales)": {"m_disc": 27, "real": MES_DRACONICO, "r": 0, "meses": 1, "mes_ref": MES_DRACONICO},
        "Mes anomalístico (perigeo)": {"m_disc": 28, "real": MES_ANOMALISTICO, "r": 0, "meses": 1, "mes_ref": MES_ANOMALISTICO},
        "Ciclo de Saros (referencia sinódica)": {"m_disc": 6585, "real": SAROS_DIAS_SINODICO, "r": 11, "meses": SAROS_MESES_SINODICOS, "mes_ref": MES_SINODICO},
    }

    perfil_sel = st.selectbox("Ciclo de referencia", list(perfiles.keys()))
    cfg = perfiles[perfil_sel]

    c1, c2, c3 = st.columns(3)
    with c1:
        r_ciclo = st.number_input("Residuo inicial a_1", value=int(cfg["r"]), step=1)
        m_ciclo = st.number_input("Módulo discreto entero (días)", value=int(cfg["m_disc"]), min_value=1, step=1)
    with c2:
        real_ciclo = st.number_input("Duración continua real por ciclo (días)", value=float(cfg["real"]), format="%.4f")
        num_k = st.slider("Número de ciclos (k)", min_value=1, max_value=85, value=10)
    with c3:
        meses_k = st.number_input("Meses por ciclo", value=int(cfg["meses"]), min_value=1, step=1)
        mes_real = st.number_input("Duración del mes real (días)", value=float(cfg["mes_ref"]), format="%.4f")

    df_sim = simular_ciclos_celestes(
        residuo_base=int(r_ciclo),
        modulo_discreto=int(m_ciclo),
        duracion_continua_real=float(real_ciclo),
        num_ciclos=int(num_k),
        meses_por_ciclo=int(meses_k),
        duracion_mes_real=float(mes_real),
    )

    ultimo = df_sim.iloc[-1]
    m1, m2, m3 = st.columns(3)
    m1.metric("Instante discreto final (k)", f"{int(ultimo['Instante discreto TCR (días)'])} días")
    m2.metric("Duración continua final", f"{ultimo['Duración continua real (días)']} días")
    m3.metric("Error acumulado final", f"{ultimo['Error acumulado (días)']} días ({ultimo['Error acumulado (horas)']} h)")

    st.dataframe(df_sim, use_container_width=True)

with pestana_saros:
    st.subheader("Alineación de los tres meses lunares en el Ciclo de Saros")
    st.write(
        "Un eclipse requiere sincronizar fase lunar (mes sinódico), paso por nodos (mes dracónico) "
        "y distancia Tierra-Luna (mes anomalístico); en un Saros cada serie abarca cerca de 70-85 eclipses con deriva."
    )

    saros_k = st.slider("Cantidad de ciclos de Saros a evaluar", min_value=1, max_value=85, value=1, key="saros_slider")
    modulo_saros_entero = st.number_input("Módulo entero de Saros (días)", value=6585, min_value=1, step=1)

    x0_s, _ = construir_tcr_coprimo([0], [modulo_saros_entero])[:2]
    estimado_s = x0_s + saros_k * modulo_saros_entero

    tabla_saros = pd.DataFrame([
        {
            "Ciclo lunar": "Mes sinódico (fases lunares)",
            "Duración del mes (días)": MES_SINODICO,
            "Meses en k Saros": saros_k * SAROS_MESES_SINODICOS,
            "Duración real en k Saros (días)": round(saros_k * SAROS_DIAS_SINODICO, 2),
            "Estimado discreto (días)": estimado_s,
            "Diferencia vs estimado (días)": round(abs(estimado_s - saros_k * SAROS_DIAS_SINODICO), 2),
        },
        {
            "Ciclo lunar": "Mes dracónico (nodos orbitales)",
            "Duración del mes (días)": MES_DRACONICO,
            "Meses en k Saros": saros_k * SAROS_MESES_DRACONICOS,
            "Duración real en k Saros (días)": round(saros_k * SAROS_DIAS_DRACONICO, 2),
            "Estimado discreto (días)": estimado_s,
            "Diferencia vs estimado (días)": round(abs(estimado_s - saros_k * SAROS_DIAS_DRACONICO), 2),
        },
        {
            "Ciclo lunar": "Mes anomalístico (perigeo)",
            "Duración del mes (días)": MES_ANOMALISTICO,
            "Meses en k Saros": saros_k * SAROS_MESES_ANOMALISTICOS,
            "Duración real en k Saros (días)": round(saros_k * SAROS_DIAS_ANOMALISTICO, 2),
            "Estimado discreto (días)": estimado_s,
            "Diferencia vs estimado (días)": round(abs(estimado_s - saros_k * SAROS_DIAS_ANOMALISTICO), 2),
        },
    ])

    st.dataframe(tabla_saros, use_container_width=True)
    st.caption(
        "Nota del modelo físico: discretizar magnitudes continuas acumula error, cada serie de Saros dura solo 70-85 eclipses "
        "y la mecánica celeste (gravitación y perturbaciones) determina la trayectoria exacta."
    )
