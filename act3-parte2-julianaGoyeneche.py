import pandas as pd
import numpy as np
#
def generar_dataset(ruta_archivo, num_muestras=1000):

    #definimos los datos posibles de nuestras entradas
    puntos = [
        "Punto A","Punto B","Punto C","Punto D","Punto E",
        "Punto F","Punto G","Punto H","Punto I","Punto J","Punto K"
    ]
    horas = ['mañana', 'tarde', 'noche']
    tipo_dia = ['laboral', 'fin_de_semana']
    climas = ['Soleado', 'Lluvioso', 'Nublado']
    congestion = ['SI', 'NO',]

    def ajustar_clima(hora):
      if horas == 'noche':
          return np.random.choice(['Lluvioso', 'Nublado'])
      else:
          return np.random.choice(['Soleado', 'Lluvioso', 'Nublado'])

    # Generar un número de muestras
    num_muestras = 1000

    np.random.seed(42)
    #Genera viajes ficcticios de acuerdo a nuestros datos de entrada
    data = {
        'origen': np.random.choice(puntos, num_muestras),
        'destino': np.random.choice(puntos, num_muestras),
        'hora': np.random.choice(horas, num_muestras),
        'tipo_dia': np.random.choice(tipo_dia, num_muestras),
        'congestion': np.random.choice(congestion, num_muestras)
    }

    df = pd.DataFrame(data)
    df['clima'] = df['hora'].apply(ajustar_clima)
    df = df[df['origen'] != df['destino']]

    def simular_tiempo_viaje(row):
        base_time = np.random.uniform(5, 15)
        if row['congestion'] == 'SI':
            base_time *= 2.5
        if ('mañana' <= row['hora'] <= 'tarde') or ('tarde' <= row['hora'] <= 'noche'):
            base_time *= 1.5
        if row['clima'] == 'Lluvioso':
            base_time *= 2.0
        return base_time
    df['tiempo_viaje'] = df.apply(simular_tiempo_viaje, axis=1)
    df.reset_index(drop=True, inplace=True)
    #muestra los datos
    print(df.head())

    df.to_csv(ruta_archivo, index=False)

# src/main.py
import networkx as nx

def main():
    # Crear el grafo del sistema de transporte
    G = grafo()


    # Crear el motor de reglas
    engine = SistemaTransporteMasivo(G)
    aplicar_reglas(engine)
    print(f"==================================================")
    # Aca ejecutamos la generacion de datos para que quede en el data set
    ruta_dataset = 'dataset_transporte.csv'

    generar_dataset(ruta_dataset, 1000)
    model, columnas = entrenar_modelo_supervisado(ruta_dataset)

    #-----Solicitud de datos para ruta en transporte---------
    print(f"===Solicitud de datos para ruta en transporte===")
    origen = input("Ingrese la estación de origen: ")
    destino = input("Ingrese la estación de destino: ")
    hora = input("Ingrese la hora (mañana/tarde/noche): ")
    tipo_dia = input("Ingrese el tipo de día(laboral/fin_de_semana): ")
    if hora == 'noche':
      opciones_clima = ['Lluvioso', 'Nublado']
    else:
        opciones_clima = ['Soleado', 'Lluvioso', 'Nublado']

    clima = input(f"Ingrese clima {opciones_clima}: ")
    congestion = input("Ingrese si hay congestión (SI/NO): ")

    # Crea la entrada del ussuario en formato que entiende el modelo
    datos_nuevos = {
        'origen': [origen],
        'destino': [destino],
        'hora': [hora],
        'tipo_dia': [tipo_dia],
        'clima': [clima],
        'congestion': [congestion]
    }

    tiempo_estimado = predecir_tiempo_de_viaje(model, columnas, datos_nuevos)

    #Imprimimos el resultado e indica la mejor ruta y el tiempo que podria tomar
    try:
        print(f"=======================RESULTADOS========================")
        ruta_corta = nx.dijkstra_path(G, source=origen, target=destino, weight='weight')
        print(f"La mejor ruta desde {origen} hasta {destino} es: {ruta_corta}")
        print(f"Tiempo de viaje estimado: {tiempo_estimado:.2f} minutos")
    except nx.NetworkXNoPath:
        print(f"No hay ruta disponible desde {origen} hasta {destino}")

if __name__ == "__main__":
    main()