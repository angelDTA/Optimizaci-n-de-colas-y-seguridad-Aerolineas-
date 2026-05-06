# ================= LIBRERÍAS =================
# simpy -> NECESITA INSTALARSE
# Comando: pip install simpy

# random -> VIENE INCLUIDA en Python (no instalar)
# statistics -> VIENE INCLUIDA en Python (no instalar)
# collections -> VIENE INCLUIDA en Python (no instalar)

import simpy
import random
import statistics
from collections import Counter

# PARÁMETROS DEL CASO
LAMBDA = 18
MU_BASE = 0.4
C = 18
SIM_TIME = 180

# Probabilidades
PROB_EQUIPAJE = 0.25
PROB_FRECUENTE = 0.15
PROB_FALLA = 0.05
PROB_SECUNDARIA = 0.08

# Métricas
tiempos_espera = []
tiempos_sistema = []
estados = []  

# FUNCIÓN CLIENTE
def pasajero(env, nombre, servidores):
    llegada = env.now

    with servidores.request() as req:
        yield req

        inicio = env.now
        espera = inicio - llegada
        tiempos_espera.append(espera)

        tipo = random.random()
        tiempo_servicio = random.expovariate(MU_BASE)

        if tipo < PROB_EQUIPAJE:
            tiempo_servicio *= 1.5
        elif tipo > (1 - PROB_FRECUENTE):
            tiempo_servicio *= 0.7

        if random.random() < PROB_FALLA:
            tiempo_servicio *= 2

        if random.random() < PROB_SECUNDARIA:
            tiempo_servicio += random.expovariate(MU_BASE)

        yield env.timeout(tiempo_servicio)

        salida = env.now
        tiempos_sistema.append(salida - llegada)

# GENERADOR DE PASAJEROS
def generador(env, servidores):
    i = 0
    while True:
        tiempo_entre_llegadas = random.expovariate(LAMBDA)
        yield env.timeout(tiempo_entre_llegadas)

        i += 1
        env.process(pasajero(env, f"Pasajero {i}", servidores))

# MONITOREO DEL SISTEMA (para probabilidades)
def monitor(env, servidores):
    while True:
        estados.append(len(servidores.queue) + servidores.count)
        yield env.timeout(1)  

# SIMULACIÓN
env = simpy.Environment()
servidores = simpy.Resource(env, capacity=C)

env.process(generador(env, servidores))
env.process(monitor(env, servidores))  

env.run(until=SIM_TIME)

# RESULTADOS
print("\n--- RESULTADOS ---")

Wq = statistics.mean(tiempos_espera)
W = statistics.mean(tiempos_sistema)

# Ley de Little
Lq = LAMBDA * Wq
L = LAMBDA * W

print(f"Servidores: {C}")
print(f"Wq (espera): {Wq:.2f} min") 
print(f"W (sistema): {W:.2f} min")
print(f"Lq (cola): {Lq:.2f} pasajeros")
print(f"L (sistema): {L:.2f} pasajeros")
print(f"Máximo tiempo de espera: {max(tiempos_espera):.2f} min")

