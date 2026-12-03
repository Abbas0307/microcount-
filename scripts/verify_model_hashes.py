import hashlib, os

checkpoints = {
    "microcount_yolo_trained.pt": "b12d880295ebfe03a83f9829fba6a5ef4f3ca4d16fe0082f5b5f2571217e4f8e",
    "microcount_yolo_real_v1.pt": "9810bb777f98e69888d3e9114d59a7f34be5ef2cf96515be47a61e3895e3474d",
    "microcount_yolo_real_v2_opt.pt": "0ca3aa659341496a7eb4ea2d8f9ba98f39564c76766dd3901b50d53c7a6597c4",
    "microcount_yolo_real_v3_robust.pt": "099083f3e1b7117f73cbeec58ae70ea1ff16e87aeb1ec585c57173e357908b98",
    "microcount_yolo_hard_negative.pt": "9fb1b3d9c735d48d08cb5fc39396ebdd63b5f00e0fe36130eb537b038fcb5e82",
    "microcount_yolo11n_p2_gpu_trained.pt": "4efd5cbca6777085a5363e7c813be8b3ec48ef16377dc76a91d2931a1e459dbd"
}

all_ok = True
print("VERIFYING FROZEN CHECKPOINT SHA-256 HASHES:")
for name, expected in checkpoints.items():
    path = os.path.join("models", name)
    if not os.path.exists(path):
        print(f"[MISSING] {name}")
        all_ok = False
        continue
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    actual = h.hexdigest()
    if actual == expected:
        print(f"[VERIFIED] {name} -> {actual[:16]}... (MATCH)")
    else:
        print(f"[MISMATCH] {name} -> Expected {expected}, got {actual}")
        all_ok = False

if all_ok:
    print("\nALL 6 FROZEN MODEL CHECKPOINTS 100% INTACT AND UNMODIFIED!")
