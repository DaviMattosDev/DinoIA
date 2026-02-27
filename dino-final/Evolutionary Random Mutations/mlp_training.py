import torch
import torch.nn as nn
import random
import numpy as np
import multiprocessing as mp
from dino_env import DinoEnv   # Ambiente do Dino

# -------------------------------
# Rede Neural MLP
# -------------------------------
class MLP(nn.Module):
    def __init__(self, input_size, hidden_size=6, output_size=3):
        super().__init__()
        self.fc1 = nn.Linear(input_size, hidden_size)
        self.fc2 = nn.Linear(hidden_size, output_size)

    def forward(self, x):
        x = torch.relu(self.fc1(x))
        return self.fc2(x)

# -------------------------------
# Mutação e Crossover
# -------------------------------
def mutate(model, mutation_rate=0.05):
    """Aplica pequenas mutações gaussianas nos pesos"""
    for param in model.parameters():
        noise = torch.randn_like(param) * mutation_rate
        param.data += noise

def crossover(parent1, parent2, input_size, hidden_size=6, output_size=3):
    """Combina pesos de dois pais para criar um filho"""
    child = MLP(input_size, hidden_size, output_size)
    for (name_c, param_c), (_, param1), (_, param2) in zip(
        child.named_parameters(),
        parent1.named_parameters(),
        parent2.named_parameters()
    ):
        mask = torch.rand_like(param1) > 0.5
        param_c.data.copy_(torch.where(mask, param1.data, param2.data))
    return child

# -------------------------------
# Avaliação (fitness de 1 indivíduo)
# -------------------------------
def evaluate_worker(model_state_dict, input_size, episodes=1):
    """Avalia um indivíduo em subprocesso separado"""
    env = DinoEnv(render=False)
    model = MLP(input_size)
    model.load_state_dict(model_state_dict)

    total_reward = 0
    for _ in range(episodes):
        state = env.reset()
        done = False
        while not done:
            state_t = torch.FloatTensor(state).unsqueeze(0)
            with torch.no_grad():
                action = torch.argmax(model(state_t)).item()
            state, reward, done = env.step(action)
            total_reward += reward
    return total_reward / episodes

def evaluate_population(population, input_size, episodes=1, processes=None):
    """Avalia toda a população em paralelo"""
    with mp.Pool(processes=processes) as pool:
        results = pool.starmap(
            evaluate_worker,
            [(ind.state_dict(), input_size, episodes) for ind in population]
        )
    return results

# -------------------------------
# Algoritmo Evolutivo
# -------------------------------
def evolutionary_train(pop_size=200, generations=50, elite_frac=0.1,
                       mutation_rate=0.05, processes=None):
    env = DinoEnv(render=False)

    # Detecta automaticamente quantos sensores o ambiente tem
    state = env.reset()
    input_size = len(state)
    print(f"📏 Estado detectado do ambiente: {input_size} entradas")

    # Inicializa população aleatória
    population = [MLP(input_size) for _ in range(pop_size)]

    for gen in range(generations):
        # Avalia em paralelo
        fitness = evaluate_population(population, input_size, episodes=1, processes=processes)

        # Ordenar pela performance
        sorted_indices = np.argsort(fitness)[::-1]
        elite_count = max(1, int(pop_size * elite_frac))
        elites = [population[i] for i in sorted_indices[:elite_count]]

        print(f"🌱 Geração {gen} | Melhor Score: {fitness[sorted_indices[0]]:.2f}")

        # Nova população com elitistas clonados
        new_population = []
        for elite in elites:
            clone = MLP(input_size)
            clone.load_state_dict(elite.state_dict())
            new_population.append(clone)

        # Completa população com mutação + crossover
        while len(new_population) < pop_size:
            if random.random() < 0.5:  # mutação
                parent = random.choice(elites)
                child = MLP(input_size)
                child.load_state_dict(parent.state_dict())
                mutate(child, mutation_rate)
            else:  # crossover
                p1, p2 = random.sample(elites, 2)
                child = crossover(p1, p2, input_size)
                mutate(child, mutation_rate)
            new_population.append(child)

        population = new_population

    # Melhor modelo final
    best = elites[0]
    return best

# -------------------------------
# Execução Principal
# -------------------------------
if __name__ == "__main__":
    best_model = evolutionary_train(
        pop_size=200,          # pode aumentar até 5000 se quiser
        generations=50,
        elite_frac=0.05,
        mutation_rate=0.02,
        processes=mp.cpu_count()  # usa todos os núcleos disponíveis
    )

    print("✅ Treinamento evolutivo concluído!")
    torch.save(best_model.state_dict(), "dino_evolution_best.pth")