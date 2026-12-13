# Local model manifest

Downloaded 2026-12-12 for local benchmark preparation only. The binaries are ignored by Git. Hashes identify the exact local files; they are not claims of model accuracy.

| File | Source | Size (bytes) | SHA-256 | License / use note |
|---|---|---:|---|---|
| `yolox_nano.pth` | [official YOLOX release](https://github.com/Megvii-BaseDetection/YOLOX/releases/download/0.1.1rc0/yolox_nano.pth) | 7,694,953 | `CD28F55FBBC1829F99D9AC9B38A16D259A22889739C8728EA877610201FEFF7B` | YOLOX code is Apache-2.0; separate weight terms were not stated on the verified page. Evaluation only pending confirmation. |
| `yolox_tiny.pth` | [official YOLOX release](https://github.com/Megvii-BaseDetection/YOLOX/releases/download/0.1.1rc0/yolox_tiny.pth) | 40,755,013 | `9DE513DE589AC98BB92D3BCA53B5AF7B9ACFA9B0BACB831F7999D0F7AFAEE8F0` | Same YOLOX weight-license caution. |
| `yolox_s.pth` | [official YOLOX release](https://github.com/Megvii-BaseDetection/YOLOX/releases/download/0.1.1rc0/yolox_s.pth) | 72,089,125 | `F55DED7181E1B0C13285C56E7790B8F0E8F8DB590FE4EDB37F0B7F345C913A30` | Same YOLOX weight-license caution. |
| `yolox_s.onnx` | [official YOLOX ONNX asset](https://github.com/Megvii-BaseDetection/YOLOX/releases/download/0.1.1rc0/yolox_s.onnx) | 35,858,002 | `C5C2D13E59AE883E6AF3B45DAEA64AF4833A4951C92D116EC270D9DDBE998063` | Same YOLOX weight-license caution; CPU benchmark candidate. |
| `rf-detr-nano-model.safetensors` | [official Roboflow model](https://huggingface.co/Roboflow/rf-detr-nano/resolve/main/model.safetensors) | 121,926,336 | `497B1DBCC8F9D115B806FB82D140D7E22E5B5C3FBA45ABEFEF39DD4F99C1F737` | Model card declares Apache-2.0; verify dependency terms before redistribution. |
| `rf-detr-nano-config.json` | [official config](https://huggingface.co/Roboflow/rf-detr-nano/resolve/main/config.json) | 5,771 | `BEE6F42C3AB26F9C11064A72080D87C6298D7B7FA0B49C0403DDB4DB22020071` | Configuration accompanying the model. |
| `rf-detr-nano-preprocessor_config.json` | [official preprocessor config](https://huggingface.co/Roboflow/rf-detr-nano/resolve/main/preprocessor_config.json) | 442 | `D7A4562CE4EBBBBA4904E82EDCB415F3F7637C0B9E98752D2CBC6A06BDF25740` | Configuration accompanying the model. |
| `python-3.11.9-arm64.exe` | [official Python installer](https://www.python.org/ftp/python/3.11.9/python-3.11.9-arm64.exe) | 25,483,288 | `58F3A4E91B63D5A680ECC77C1DB4565A1E3966E8656D4C8B89200D58C1F5C4F3` | Not executed. Installation requires user approval. |

Not downloaded: datasets, CCTV footage, GPS data, RDD community weights, ByteTrack source, ONNX Runtime packages, or Qualcomm QNN assets. Those require the deferred AI milestone, permission review, or a verified runtime/device path.
