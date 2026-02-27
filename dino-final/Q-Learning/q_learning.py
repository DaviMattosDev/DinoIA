"""
📘 Q-Learning (tabular):
------------------------
Atualizamos a função Q(s,a) conforme a equação de Bellman:

    Q(s,a) ← Q(s,a) + α [ r + γ * max_a' Q(s',a') - Q(s,a) ]

onde:
- s = estado atual
- a = ação escolhida
- r = recompensa
- s' = próximo estado
- α = taxa de aprendizado
- γ = fator de desconto
- max_a' Q(s', a') = melhor estimativa futura

Exploração ε-greedy:
    com prob. ε → escolhe ação aleatória
    com prob. 1-ε → escolhe argmax Q(s,a)

Se usamos discretização:
    estados contínuos são aproximados por faixas (bins), 
    para reduzir espaço contínuo → discreto.

----------------------------------------------------------
"""
import random
import pickle
import numpy as np
from collections import defaultdict
from typing import Dict, List
from dino_env import DinoEnv

class QLearning:
    def __init__(self, 
                 actions: List[int], 
                 alpha: float, 
                 gamma: float, 
                 eps_start: float, 
                 eps_min: float, 
                 eps_decay: float, 
                 episodes: int):
        self.actions = actions
        self.alpha = alpha
        self.gamma = gamma
        self.eps_start = eps_start
        self.eps_min = eps_min
        self.eps_decay = eps_decay
        self.episodes = episodes
        self.q_table = defaultdict(lambda: np.zeros(len(actions)))

    def choose_action(self, state: tuple, eps: float) -> int:
        """Escolhe uma ação com base no estado atual e na política epsilon-greedy."""
        return random.choice(self.actions) if random.random() < eps else np.argmax(self.q_table[state])

    def update_q(self, s: tuple, a: int, r: float, sn: tuple):
        """Atualiza a tabela Q com base na experiência (s, a, r, sn)."""
        self.q_table[s][a] += self.alpha * (r + self.gamma * np.max(self.q_table[sn]) - self.q_table[s][a])

    def train(self):
        """Treina o agente usando Q-learning."""
        env = DinoEnv(render=False)
        eps = self.eps_start
        scores = []

        for ep in range(self.episodes):
            s = env.reset()
            total = 0
            while True:
                a = self.choose_action(s, eps)
                sn, r, done = env.step(a)
                self.update_q(s, a, r, sn)
                s = sn
                total += r
                if done:
                    break

            scores.append(total)
            eps = max(self.eps_min, eps * self.eps_decay)

            if (ep+1) % 100 == 0:
                print(f"Ep {ep+1}/{self.episodes} | Score médio: {np.mean(scores[-100:]):.2f} | EPS: {eps:.3f}")

            if (ep+1) % 5000 == 0:
                self.save_model(f"q_table_{ep+1}.pkl")

        self.save_model("q_table.pkl")
        print("✅ Modelo final salvo em q_table.pkl")

    def save_model(self, filename: str):
        """Salva a tabela Q em um arquivo."""
        with open(filename, "wb") as f:
            pickle.dump(dict(self.q_table), f)

if __name__ == "__main__":
    params = {
        'actions': [0, 1, 2],
        'alpha': 0.1,
        'gamma': 0.995,
        'eps_start': 1.0,
        'eps_min': 0.05,
        'eps_decay': 0.99995,
        'episodes': 200000
    }
    q_learning = QLearning(**params)
    q_learning.train()