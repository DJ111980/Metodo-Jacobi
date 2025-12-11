import sys
import os

# Configuración de ruta para ejecución directa
if __name__ == "__main__":
    ruta_raiz = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    sys.path.append(ruta_raiz)

try:
    from Servicios.gestor_calculo import ServicioJacobi
    from Servicios.historial import GestorHistorial
except ImportError:
    pass 

class Controlador:
    def __init__(self):
        self.servicio = ServicioJacobi()
        self.historial = GestorHistorial()

    def procesar_solicitud(self, inputs):
        try:
            # 1. Empaquetar matriz cruda (Strings)
            matriz = [
                [inputs['a11'], inputs['a12'], inputs['a13']],
                [inputs['a21'], inputs['a22'], inputs['a23']],
                [inputs['a31'], inputs['a32'], inputs['a33']]
            ]
            vector = [inputs['b1'], inputs['b2'], inputs['b3']]
            
            # 2. Conversión segura de parámetros de configuración
            # Si esto falla (ej: "ewd" en tolerancia), salta al 'except' de abajo y NO guarda.
            try:
                tolerancia = float(inputs['tol'])
                max_iter = int(inputs['max_iter'])
            except ValueError:
                raise ValueError("La tolerancia y las iteraciones deben ser números válidos.")
            
            # 3. Llamar al servicio (Aquí se validan los textos de la matriz)
            resultado = self.servicio.resolver(matriz, vector, tolerancia, max_iter)

            # --- CORRECCIÓN CLAVE: VERIFICAR ÉXITO DEL SERVICIO ---
            # Si el servicio dice que falló (ej: metiste "ewd" en la matriz),
            # devolvemos el error inmediatamente y NO GUARDAMOS en el historial.
            if not resultado['exito']:
                errores_str = "\n".join(resultado['advertencias'])
                return {
                    "exito": False,
                    "mensaje_texto": f"Error en los datos:\n{errores_str}",
                    "dataframe": None,
                    "matriz_final": None
                }

            # 4. Si llegamos aquí, todo fue CORRECTO. Preparamos el paquete.
            msg = "Cálculo Finalizado."
            if resultado['advertencias']:
                msg = "\n".join(resultado['advertencias'])

            paquete_respuesta = {
                "exito": True,
                "mensaje_texto": msg,
                "dataframe": resultado['df_resultados'],
                "matriz_final": resultado.get('matriz_final'),
                "vector_final": resultado.get('vector_final')
            }

            # 5. GUARDAR EN HISTORIAL (Solo si hubo éxito real)
            self.historial.guardar(inputs, paquete_respuesta)

            return paquete_respuesta

        except Exception as e:
            # Captura cualquier otro error imprevisto o de conversión inicial
            # Retorna fallo y NO guarda en historial.
            return {
                "exito": False,
                "mensaje_texto": f"Error Crítico: {str(e)}",
                "dataframe": None,
                "matriz_final": None
            }

    def obtener_historial(self):
        return self.historial.obtener_todos()
    
    def borrar_historial(self):
        self.historial.eliminar_todo()

    def borrar_item_historial(self, id_item):
        self.historial.eliminar_uno(id_item)