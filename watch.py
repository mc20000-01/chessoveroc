import glob
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
CMD = [sys.executable, os.path.join(ROOT, "main.py")]


def targets():
  return sorted(glob.glob(os.path.join(ROOT, "*.py")))


def snapshot():
  out = {}
  for path in targets():
    try:
      out[path] = os.path.getmtime(path)
    except OSError:
      out[path] = None
  return out


def main():
  last = snapshot()
  proc = None
  while True:
    if proc is None:
      print("[watch] starting:", " ".join(CMD), flush=True)
      proc = subprocess.Popen(CMD, cwd=ROOT)
    try:
      proc.wait(timeout=0.5)
      print("[watch] server exited with code", proc.returncode, flush=True)
      proc = None
      time.sleep(0.5)
    except subprocess.TimeoutExpired:
      cur = snapshot()
      if cur != last:
        print("[watch] file change detected, restarting", flush=True)
        last = cur
        proc.terminate()
        try:
          proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
          proc.kill()
          proc.wait()
        proc = None


if __name__ == "__main__":
  main()
