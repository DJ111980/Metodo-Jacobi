import json
import os
from datetime import datetime
import pandas as pd
import numpy as np

ARCH_HISTORIAL = "historial_jacobi.json"

class GestorHistorial:
    def __init__(self):
        self._garantizar_archivo()

    def _garantizar_archivo(self):
        if not os.path.exists(ARCH_HISTORIAL):
            with open(ARCH_HISTORIAL, 'w') as f:
                json.dump([], f)

    def guardar(self, inputs, resultados):
        try:
            df_obj = resultados.get('dataframe')
            df_dict = df_obj.to_dict(orient='records') if df_obj is not None else []
            
            matriz_final = resultados.get('matriz_final')
            vector_final = resultados.get('vector_final')
            
            if isinstance(matriz_final, np.ndarray): matriz_final = matriz_final.tolist()
            if isinstance(vector_final, np.ndarray): vector_final = vector_final.tolist()

            nuevo_registro = {
                "id": datetime.now().strftime("%Y%m%d%H%M%S%f"), # ID único con microsegundos
                "fecha": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "inputs": inputs, 
                "resultados": {
                    "df": df_dict,
                    "matriz_final": matriz_final,
                    "vector_final": vector_final,
                    "mensaje": resultados.get('mensaje_texto', "")
                }
            }

            historial = self.obtener_todos()
            historial.insert(0, nuevo_registro)
            
            with open(ARCH_HISTORIAL, 'w') as f:
                json.dump(historial[:50], f, indent=4)
                
        except Exception as e:
            print(f"Error guardando: {e}")

    def obtener_todos(self):
        try:
            if not os.path.exists(ARCH_HISTORIAL): return []
            with open(ARCH_HISTORIAL, 'r') as f:
                return json.load(f)
        except: return []

    def eliminar_uno(self, id_registro):
        """Elimina un registro específico por ID"""
        historial = self.obtener_todos()
        # Filtramos para dejar todos MENOS el que tiene ese ID
        nuevo_historial = [h for h in historial if h['id'] != id_registro]
        
        with open(ARCH_HISTORIAL, 'w') as f:
            json.dump(nuevo_historial, f, indent=4)

    def eliminar_todo(self):
        with open(ARCH_HISTORIAL, 'w') as f:
            json.dump([], f)