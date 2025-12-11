import numpy as np

class InterpreteMatematico:
    def __init__(self):
        self.contexto_matematico = {
            'sin': np.sin, 'cos': np.cos, 'tan': np.tan,
            'sqrt': np.sqrt, 'abs': np.abs,
            'pi': np.pi, 'e': np.e, 'pow': np.power,
            'log': np.log, 'exp': np.exp
        }

    def _sanitizar_entrada(self, texto):
        if not isinstance(texto, str):
            return str(texto)
        texto = texto.lower().strip()
        texto = texto.replace('^', '**') 
        return texto

    def texto_a_numero(self, texto):
        try:
            expr_limpia = self._sanitizar_entrada(texto)
            valor = eval(expr_limpia, {"__builtins__": None}, self.contexto_matematico)
            return float(valor)
        except Exception as e:
            raise ValueError(f"No se pudo interpretar el valor '{texto}'. {e}")