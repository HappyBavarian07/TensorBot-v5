import torch
import numpy as np
import os

base_dir = os.path.dirname(os.path.abspath(__file__))
model_path = os.path.join(base_dir, "src", "models", "blueTorchModel.pt")
jit_path = os.path.join(base_dir, "src", "models", "blueTorchModel_jit.pt")
print(f"Loading original model: {model_path}")
original_model = torch.load(model_path, map_location='cpu', weights_only=False)
original_model.eval()

jit_path = os.path.join(base_dir, "src", "models", "blueTorchModel_jit.pt")
print(f"Loading JIT model: {jit_path}")
jit_model = torch.jit.load(jit_path, map_location='cpu')

dummy = torch.randn(1, 24)

print("\n=== Original Model Output ===")
with torch.no_grad():
    orig_out = original_model(dummy)
    print(f"Type: {type(orig_out)}")
    print(f"Length: {len(orig_out)}")
    for i, tensor in enumerate(orig_out):
        print(f"  Output[{i}]: shape={tensor.shape}, values={tensor[0].tolist()}")

print("\n=== JIT Model Output ===")
with torch.no_grad():
    jit_out = jit_model(dummy)
    print(f"Type: {type(jit_out)}")
    print(f"Length: {len(jit_out)}")
    for i, tensor in enumerate(jit_out):
        print(f"  Output[{i}]: shape={tensor.shape}, values={tensor[0].tolist()}")

print("\n=== Comparison ===")
for i, (orig, jit) in enumerate(zip(orig_out, jit_out)):
    match = torch.allclose(orig, jit, atol=1e-6)
    print(f"  Output[{i}]: {'MATCH' if match else 'DIFFER'}")

print("\n=== Output Interpretation ===")
print("Based on shapes:")
print(f"  Output[0]: {orig_out[0].shape} -> {'STEER (throttle, steer)' if orig_out[0].shape[1] == 2 else 'UNKNOWN'}")
print(f"  Output[1]: {orig_out[1].shape} -> {'EULER (pitch, yaw, roll)' if orig_out[1].shape[1] == 3 else 'UNKNOWN'}")
print(f"  Output[2]: {orig_out[2].shape} -> UNKNOWN (1 value)")
print(f"  Output[3]: {orig_out[3].shape} -> UNKNOWN (1 value)")
print("\nOriginal code unpacking: steerTensor, eulerTensor, jumpTensor, boostTensor")
print("Therefore: Output[2] = JUMP, Output[3] = BOOST")
