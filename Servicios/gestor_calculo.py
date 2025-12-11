import numpy as np
import pandas as pd
from Metodo.algoritmos import JacobiPuro
from Traduccion.interprete import InterpreteMatematico

class ServicioJacobi:
    def __init__(self):
        self.interprete = InterpreteMatematico()

    def _convertir_matriz_segura(self, matriz_cruda, vector_crudo):
        n = len(matriz_cruda)
        matriz_num = np.zeros((n, n))
        vector_num = np.zeros(n)

        for i in range(n):
            for j in range(n):
                # Esto lanzará ValueError si el texto es "ewd"
                matriz_num[i, j] = self.interprete.texto_a_numero(str(matriz_cruda[i][j]))
            
            vector_num[i] = self.interprete.texto_a_numero(str(vector_crudo[i]))

        return matriz_num, vector_num

    def resolver(self, matriz_lista, vector_lista, tol, max_iter):
        warnings = []
        
        # 1. TRADUCCIÓN E INTERPRETACIÓN
        try:
            A, b = self._convertir_matriz_segura(matriz_lista, vector_lista)
        except ValueError as ve:
            # Si falla la conversión, retornamos exito=False
            # Esto será detectado por el Controlador para NO guardar historial
            return {
                "exito": False, 
                "advertencias": [f"Dato inválido: {str(ve)}"], 
                "df_resultados": None
            }

        # 2. Reordenamiento automático
        es_dominante = JacobiPuro.verificar_diagonal_dominante(A)
        if not es_dominante:
            warnings.append("Matriz original NO es diagonalmente dominante.")
            A_reordenada, b_reordenado = JacobiPuro.reordenar_matriz(A, b)
            
            if JacobiPuro.verificar_diagonal_dominante(A_reordenada):
                A = A_reordenada
                b = b_reordenado
                warnings.append("✅ Matriz reordenada automáticamente.")
            else:
                warnings.append("⚠️ Se reordenó, pero sigue sin ser dominante.")
                A = A_reordenada
                b = b_reordenado

        if np.any(np.diag(A) == 0):
             # Retornamos fallo controlado en lugar de dejar que explote
             return {
                 "exito": False,
                 "advertencias": ["La diagonal contiene ceros imposibles de eliminar."],
                 "df_resultados": None
             }

        # 3. Método Numérico
        try:
            historia, x_final, iters, convergio = JacobiPuro.iterar_jacobi(A, b, tol, max_iter)
        except Exception as e:
             return {
                 "exito": False,
                 "advertencias": [f"Error matemático: {str(e)}"],
                 "df_resultados": None
             }

        if not convergio:
            warnings.append(f"No convergió en {max_iter} iteraciones.")

        # 4. Crear DataFrame
        datos_tabla = []
        for h in historia:
            fila = [h[0]] + list(h[1]) + list(h[2]) + [h[3]]
            datos_tabla.append(fila)

        cols = ["Iteración", "x_k", "y_k", "z_k", "x_k+1", "y_k+1", "z_k+1", "Error Rel"]
        df = pd.DataFrame(datos_tabla, columns=cols)

        return {
            "exito": True,
            "df_resultados": df,
            "solucion": x_final,
            "iteraciones": iters,
            "convergio": convergio,
            "advertencias": warnings,
            "matriz_final": A, 
            "vector_final": b
        }