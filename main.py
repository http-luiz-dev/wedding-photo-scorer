# classifica.py
import sys
from transformers import pipeline

import torch

clf = pipeline("zero-shot-image-classification",
               model="google/siglip2-base-patch16-224",
               device=0,
               dtype=torch.float16)

labels = ["bride and groom", "wedding cake", "wedding decoration with flowers",
          "guests dancing at a party", "floor", "screenshot", "car", "lovers"]

for r in clf(sys.argv[1], candidate_labels=labels):
    print(f"{r['score']:.4f}  {r['label']}")