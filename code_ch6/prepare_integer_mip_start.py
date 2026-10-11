"""Extract only binary decisions from an audited Gurobi .sol warm start."""
import argparse
from pathlib import Path

from .common import Progress, sha256, write_json


PREFIXES = ("on[", "start[", "stop[", "arrive_choice_")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not args.source.is_file() or args.source.suffix != ".sol" or args.output.suffix != ".sol":
        parser.error("source and output must be .sol paths; source must exist")
    if args.source.resolve() == args.output.resolve():
        parser.error("source and output must be distinct")
    progress = Progress(3, "仅整数决策的MIP起点")
    lines = args.source.read_text(encoding="utf-8").splitlines()
    progress.step("读取既有已审计整数解")
    selected, names = [], set()
    for line in lines:
        if not line or line.startswith("#"):
            continue
        name, value = line.split()
        if name.startswith(PREFIXES):
            if name in names or float(value) not in (0., 1.):
                raise ValueError(f"Duplicated or nonbinary warm-start entry: {name}")
            names.add(name)
            selected.append(line)
    if len(selected) != 2328:
        raise ValueError(f"Expected 2328 binary decisions for current IEEE14 model, found {len(selected)}")
    progress.step("保留机组开停与通信到达选择2328项")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("# Partial binary MIP start; continuous values intentionally omitted\n"
                           + "\n".join(selected) + "\n", encoding="utf-8")
    provenance = args.output.with_suffix(".json")
    write_json(provenance, dict(source=str(args.source), source_sha256=sha256(args.source),
                                output=str(args.output), output_sha256=sha256(args.output),
                                binary_entries=len(selected),
                                meaning="Candidate integer start only; Gurobi must validate feasibility in each changed case"))
    progress.step("保存部分起点和输入哈希")


if __name__ == "__main__":
    main()
