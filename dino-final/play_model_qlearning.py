import pickle, numpy as np
from dino_env import DinoEnv

with open("q_table.pkl","rb") as f: Q=pickle.load(f)

env=DinoEnv(render=True)
s=env.reset(); done=False
while not done:
    a=np.argmax(Q.get(s,[0,0,0]))
    s,r,done=env.step(a)