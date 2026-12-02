"""Self-check for prefs.py: run with `python3 test_prefs.py` (uses temp dirs, touches nothing real)."""
import os, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
tmp = Path(tempfile.mkdtemp())
skills = tmp / "skills"; shutil.copytree(HERE.parent, skills / "image-prefs")
P = skills / "image-prefs" / "scripts" / "prefs.py"
env = {**os.environ, "IMAGE_PREFS_HOME": str(tmp / "home")}

def run(cwd, *args, ok=True):
    r = subprocess.run([sys.executable, str(P), *args], cwd=cwd, env=env, capture_output=True, text=True)
    assert (r.returncode == 0) == ok, (args, r.stdout, r.stderr)
    return r.stdout + r.stderr

projA, projB = tmp / "cafe-site", tmp / "neon-poster"
for d in (projA, projB):
    d.mkdir(); subprocess.run(["git", "init", "-q"], cwd=d)

# defect lesson goes to the skill; taste can't go there
assert "IMG-01" in run(projA, "add", "--scope", "skill", "--skill", "generate-free-image", "--type", "defect", "--title", "Dither gradients",
                       "--when", "large smooth gradient", "--do", "add 4% grain", "--why", "visible banding", "--check", "inspect at 2x")
run(projA, "add", "--scope", "skill", "--skill", "generate-free-image", "--type", "taste", "--title", "x", "--when", "x", "--do", "x", "--why", "x", ok=False)

# taste repeats twice in project A → eligible for project pref, not global
for said in ("blue gradient feels corporate", "again too corporate"):
    run(projA, "log", "--skill", "generate-free-image", "--type", "taste", "--tags", "gradient,blue", "--said", said)
h = run(projA, "history", "--tags", "gradient")
assert "eligible for a PROJECT" in h and "GLOBAL" not in h, h
assert "P-01" in run(projA, "add", "--scope", "project", "--skill", "generate-free-image", "--type", "taste", "--title", "No blue gradients",
                     "--when", "background of minimal pieces", "--do", "flat warm ground", "--why", "\"feels corporate\"",
                     "--applies-to", "generate-free-image,generate-image")

# project pref is invisible from project B (no leakage); lesson is visible everywhere
assert "P-01" in run(projA, "show", "--skill", "generate-image")
assert "P-01" not in run(projB, "show", "--skill", "generate-free-image")
assert "IMG-01" in run(projB, "show", "--skill", "generate-free-image")
assert "IMG-01" not in run(projB, "show", "--skill", "generate-free-3d")

# same taste in a second project → global eligible
run(projB, "log", "--skill", "generate-image", "--type", "taste", "--tags", "gradient", "--said", "hate the gradient")
assert "eligible for a GLOBAL" in run(projB, "history", "--tags", "gradient")
out = run(projA, "move", "P-01", "global")
assert "G-01" in out and "P-01" not in run(projA, "show", "--skill", "generate-free-image")
assert "[G-01]" in run(projB, "show", "--skill", "generate-free-image")

# contradiction in a different look → narrow, not delete; harmful > helpful is flagged
run(projB, "narrow", "G-01", "--not-when", "neon/synthwave styles")
run(projB, "mark", "G-01", "harmful")
r = run(projB, "review")
assert "neon/synthwave" in r and "harmful > helpful" in r, r
run(projB, "status", "G-01", "dormant")
assert "[G-01]" not in run(projB, "show", "--skill", "generate-free-image")
assert "dormant" in run(projB, "review")

assert (tmp / "home" / ".claude" / "image-lessons" / "generate-free-image.md").exists()  # lessons live outside the plugin

# forget deletes; unknown id fails cleanly; hand-written lines survive edits
gfile = tmp / "home" / ".claude" / "image-prefs.md"
gfile.write_text(gfile.read_text() + "- note: added by hand\n")
run(projB, "mark", "G-01", "helpful")
assert "added by hand" in gfile.read_text()
run(projB, "forget", "G-01")
assert "G-01" not in gfile.read_text()
run(projB, "mark", "G-99", "helpful", ok=False)
assert "|" not in run(projA, "log", "--skill", "generate-free-3d", "--type", "intent", "--tags", "a", "--said", "for a | wedding")
print("ALL PREFS CHECKS PASSED")
shutil.rmtree(tmp)
