import numpy as np

class JacobiPuro:
    @staticmethod
    def verificar_diagonal_dominante(A):
        """Devuelve True si la matriz es estrictamente diagonalmente dominante."""
        n = len(A)
        for i in range(n):
            suma_fila = sum(abs(A[i, j]) for j in range(n) if i != j)
            if abs(A[i, i]) <= suma_fila:
                return False
        return True

    @staticmethod
    def reordenar_matriz(A, b):
        """
        Intenta hacer la matriz diagonalmente dominante intercambiando filas
        (Pivoteo Parcial Escalonado).
        """
        n = len(A)
        M = A.copy()
        v = b.copy()
        
        for i in range(n):
            fila_mayor = i
            valor_max = abs(M[i, i])
            
            for k in range(i + 1, n):
                if abs(M[k, i]) > valor_max:
                    valor_max = abs(M[k, i])
                    fila_mayor = k
            
            if fila_mayor != i:
                M[[i, fila_mayor]] = M[[fila_mayor, i]]
                v[[i, fila_mayor]] = v[[fila_mayor, i]]
                
        return M, v

    @staticmethod
    def iterar_jacobi(A, b, tolerancia, max_iter):
        """Algoritmo numérico de Jacobi."""
        n = len(b)
        x = np.zeros(n, dtype=np.double)
        historial = []
        convergio = False

        for k in range(max_iter):
            x_anterior = x.copy()
            x_nuevo = np.zeros(n, dtype=np.double)

            for i in range(n):
                if A[i, i] == 0: 
                    # Evitar división por cero
                    return [], x, k, False
                
                sigma = sum(A[i, j] * x_anterior[j] for j in range(n) if j != i)
                x_nuevo[i] = (b[i] - sigma) / A[i, i]

            # Calcular error relativo
            errores = []
            for i in range(n):
                if abs(x_nuevo[i]) > 1e-9:
                    errores.append(abs((x_nuevo[i] - x_anterior[i]) / x_nuevo[i]))
                else:
                    errores.append(abs(x_nuevo[i] - x_anterior[i]))
            
            error_max = max(errores)
            historial.append((k + 1, x_anterior, x_nuevo, error_max))
            x = x_nuevo

            if error_max < tolerancia:
                convergio = True
                break
        
        return historial, x, k + 1, convergio