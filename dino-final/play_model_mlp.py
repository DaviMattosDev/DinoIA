import torch
from dino_env import DinoEnv
from deep_learning_torch import MLP   # <-- usa MLP, não DQNetwork

# ===============================
# Carregar modelo salvo (ERM)
# ===============================
checkpoint = torch.load("dino_evolution_best.pth", map_location=torch.device("cpu"))

# Inicializa ambiente
env = DinoEnv(render=True)
state_size = len(env.reset())  # detecta o tamanho de entrada
action_size = 3                # [0=run, 1=jump, 2=duck]

# Cria modelo com a mesma estrutura do treino evolutivo
model = MLP(input_size=state_size, hidden_size=6, output_size=action_size)
model.load_state_dict(checkpoint) 
model.eval()

# ===============================
# Jogar uma partida
# ===============================
state = env.reset()
done = False

while not done:
    state_tensor = torch.FloatTensor(state).unsqueeze(0)
    with torch.no_grad():
        q_vals = model(state_tensor)
        action = torch.argmax(q_vals).item()
    state, reward, done = env.step(action)

print("✅ Partida encerrada (colisão)!")