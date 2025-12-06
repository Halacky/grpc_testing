from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROTOS_DIR = ROOT / "protos"

def fix_imports():
    grpc_file = PROTOS_DIR / "model_pb2_grpc.py"
    if not grpc_file.exists():
        raise FileNotFoundError(f"{grpc_file} not found")

    text = grpc_file.read_text()

    # already fixed - do nothing
    if "from . import model_pb2 as model__pb2" in text:
        return

    if "import model_pb2 as model__pb2" not in text:
        raise RuntimeError(
            "'import model_pb2 as model__pb2' not found in model_pb2_grpc.py - "
            "script doesn't know what to change."
        )

    text = text.replace(
        "import model_pb2 as model__pb2",
        "from . import model_pb2 as model__pb2",
    )
    grpc_file.write_text(text)

if __name__ == "__main__":
    fix_imports()