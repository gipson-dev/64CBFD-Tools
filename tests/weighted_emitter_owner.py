"""Rebuild the production emitter owner with all three independent literal pools."""
import shlex
import subprocess


def build_owner(root, output):
    game = root / "conker"
    obj = "build/src/game/generated_113D60.c.o"
    owner = output / "generated_113D60.c.o"
    target = str(owner.relative_to(game))
    plan = subprocess.check_output(["make", "-Bn", obj], cwd=game, text=True)
    commands = [cmd for line in plan.splitlines() if obj in line and not line.startswith("rm ")
                for cmd in line.split(" && ") if cmd.strip() != ":"]
    for unit in ("child_emission", "weighted_event", "weighted_emitter"):
        if sum(cmd.strip().endswith("/" + unit + ".c") for cmd in commands) != 1:
            raise ValueError(f"Unexpected compiler recipe for {unit}")
    for cmd in commands:
        args = shlex.split(cmd.replace(obj, target))
        subprocess.run(args, cwd=game, check=True, capture_output=True)
    return owner
