import numpy as np
import skfuzzy as fuzz
import matplotlib.pyplot as plt

# Universo del discurso (0 a 10)
x = np.arange(0, 11, 0.1)

# Conjuntos difusos
banda_suave = fuzz.trimf(x, [0, 0, 5])
banda_media = fuzz.trimf(x, [2, 5, 8])
banda_fuerte = fuzz.trimf(x, [5, 10, 10])

# Graficamos
plt.figure(figsize=(8, 5))
plt.plot(x, banda_suave, 'b', label='Suave')
plt.plot(x, banda_media, 'g', label='Media')
plt.plot(x, banda_fuerte, 'r', label='Fuerte')

plt.title('Conjuntos Difusos - Banda Sonora')
plt.xlabel('Intensidad (0 = baja, 10 = alta)')
plt.ylabel('Grado de pertenencia')
plt.legend()
plt.grid(True)
plt.show()
