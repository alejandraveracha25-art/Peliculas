from flask import Flask, render_template, request
import pandas as pd
import numpy as np
import skfuzzy as fuzz
import json

app = Flask(__name__)

# Cargar dataset
data = pd.read_csv('peliculas_dataset.csv', encoding='ISO-8859-1')

# Normalizar títulos
data['titulo'] = data['titulo'].str.strip().str.lower()

# Valor máximo posible de Σ difusa
MAX_AFINIDAD = 13


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/recomendar', methods=['GET', 'POST'])
def recomendar():
    recomendaciones = None
    pelicula_seleccionada = None

    # ------------------------------------------------------
    # ---------------------- POST ---------------------------
    # ------------------------------------------------------
    if request.method == 'POST':
        respuestas = request.form.to_dict()
        print("\nRespuestas del usuario:", respuestas)

        banda = int(respuestas.get('banda_sonora', 5))
        efectos = int(respuestas.get('efectos', 5))
        final_triste = int(respuestas.get('final_triste', 5))
        descubrir = int(respuestas.get('descubrir', 5))

        # Universo difuso
        x = np.arange(0, 11, 1)

        banda_fuerte = fuzz.trimf(x, [5, 10, 10])
        efectos_altos = fuzz.trimf(x, [5, 10, 10])

        banda_user_fuerte = fuzz.interp_membership(x, banda_fuerte, banda)
        efectos_user_altos = fuzz.interp_membership(x, efectos_altos, efectos)

        # Calcular afinidad
        data['afinidad'] = 0.0

        for i, row in data.iterrows():
            afinidad = 0

            # Reglas normales
            if respuestas.get('genero') and respuestas['genero'].lower() in str(row['genero']).lower():
                afinidad += 3
            if respuestas.get('plataforma') and respuestas['plataforma'].lower() in str(row['plataforma']).lower():
                afinidad += 2
            if respuestas.get('clasificacion') and respuestas['clasificacion'] in str(row['clasificacion']):
                afinidad += 1
            if respuestas.get('premios') and respuestas['premios'].lower() in str(row['premios']).lower():
                afinidad += 1

            # Banda difusa
            try:
                pb = int(row['banda_sonora'])
                b_peli = fuzz.interp_membership(x, banda_fuerte, pb)
                afinidad += min(banda_user_fuerte, b_peli) * 3
            except:
                pass

            # Efectos difusos
            try:
                pe = np.random.randint(0, 10)
                e_peli = fuzz.interp_membership(x, efectos_altos, pe)
                afinidad += min(efectos_user_altos, e_peli) * 3
            except:
                pass

            # NORMALIZACIÓN 0–1
            afinidad_norm = afinidad / MAX_AFINIDAD
            data.at[i, 'afinidad'] = afinidad_norm

        recomendaciones = data.sort_values(by='afinidad', ascending=False).head(4)
        pelicula_seleccionada = recomendaciones.iloc[0]

    # ------------------------------------------------------
    # ---------------------- GET ----------------------------
    # ------------------------------------------------------
    else:
        titulo_pelicula = request.args.get('titulo')
        if not titulo_pelicula:
            return "Error: No se proporcionó el título."

        titulo_pelicula = titulo_pelicula.strip().lower()
        pelicula_seleccionada = data[data['titulo'] == titulo_pelicula]

        if pelicula_seleccionada.empty:
            return "Error: No se encontró la película."

        pelicula_seleccionada = pelicula_seleccionada.iloc[0]

        x = np.arange(0, 11, 1)
        banda_fuerte = fuzz.trimf(x, [5, 10, 10])
        efectos_altos = fuzz.trimf(x, [5, 10, 10])

        banda_user_fuerte = 1
        efectos_user_altos = 1

        data['afinidad'] = 0.0

        for i, row in data.iterrows():
            afinidad = 0

            if pelicula_seleccionada['genero'].lower() in str(row['genero']).lower():
                afinidad += 3
            if pelicula_seleccionada['plataforma'].lower() in str(row['plataforma']).lower():
                afinidad += 2
            if pelicula_seleccionada['clasificacion'] in str(row['clasificacion']):
                afinidad += 1
            if pelicula_seleccionada['premios'] in str(row['premios']):
                afinidad += 1

            try:
                pb = int(row['banda_sonora'])
                b_peli = fuzz.interp_membership(x, banda_fuerte, pb)
                afinidad += min(banda_user_fuerte, b_peli) * 3
            except:
                pass

            try:
                pe = np.random.randint(0, 10)
                e_peli = fuzz.interp_membership(x, efectos_altos, pe)
                afinidad += min(efectos_user_altos, e_peli) * 3
            except:
                pass

            # NORMALIZAR 0–1
            data.at[i, 'afinidad'] = afinidad / MAX_AFINIDAD

        recomendaciones = data.sort_values(by='afinidad', ascending=False).head(4)

    # ------------------------------------------------------
    # DATOS PARA TEMPLATE
    # ------------------------------------------------------
    afinidad = round(pelicula_seleccionada['afinidad'], 3)

    peliculas_similares = recomendaciones.iloc[1:].to_dict('records')

    # Enviar lista Σ
    coincidencias = recomendaciones[['titulo', 'afinidad']].to_dict('records')

    return render_template(
        'resultado.html',
        titulo=pelicula_seleccionada['titulo'],
        genero=pelicula_seleccionada['genero'],
        duracion=pelicula_seleccionada['duracion'],
        plataforma=pelicula_seleccionada['plataforma'],
        clasificacion=pelicula_seleccionada['clasificacion'],
        tipo_de_final=pelicula_seleccionada['tipo_de_final'],
        premios=pelicula_seleccionada['premios'],
        sinopsis=pelicula_seleccionada['sinopsis'],
        portada=pelicula_seleccionada['portada_url'],
        afinidad=afinidad,
        peliculas_similares=peliculas_similares,
        coincidencias=coincidencias
    )


# ------------------------------------------------------
# ---------   VISTA DE COINCIDENCIAS Σ  ----------------
# ------------------------------------------------------
@app.route('/coincidencias')
def coincidencias_view():
    data_json = request.args.get("data")
    if not data_json:
        return "Error: No se recibieron datos."

    try:
        coincidencias = json.loads(data_json)
    except Exception as e:
        return f"Error al procesar datos: {e}"

    coincidencias = sorted(coincidencias, key=lambda x: x["afinidad"], reverse=True)

    return render_template("coincidencias.html", coincidencias=coincidencias)


if __name__ == '__main__':
    app.run(debug=True)
