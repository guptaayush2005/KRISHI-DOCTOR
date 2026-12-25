"""Step 9: Export trained PyTorch checkpoint to ONNX for fast production CPU inference."""

import argparse
import json
from pathlib import Path

import torch
from importlib import import_module

train_mod = import_module("03_train")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--checkpoint", required=True)
    ap.add_argument("--classes", required=True)
    ap.add_argument("--arch", default="efficientnet_v2_s")
    ap.add_argument("--img-size", type=int, default=224)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    classes = json.loads(Path(args.classes).read_text(encoding="utf-8"))
    model = train_mod.build_model(args.arch, len(classes))
    model.load_state_dict(torch.load(args.checkpoint, map_location="cpu", weights_only=True))
    model.eval()

    dummy = torch.randn(1, 3, args.img_size, args.img_size)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    torch.onnx.export(
        model,
        dummy,
        str(out_path),
        input_names=["image"],
        output_names=["logits"],
        dynamic_axes={"image": {0: "batch"}, "logits": {0: "batch"}},
        opset_version=17,
    )
    print(f"ONNX EXPORTED: {out_path} ({out_path.stat().st_size / (1024*1024):.2f} MB)")


if __name__ == "__main__":
    main()
