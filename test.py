import torch

# Path to your .pt file
checkpoint_path = "ckpt_epoch_30.pt"

# Load the checkpoint
checkpoint = torch.load(checkpoint_path, map_location='cpu')  # use CPU if GPU not available

# See what keys are inside
print(checkpoint.keys())