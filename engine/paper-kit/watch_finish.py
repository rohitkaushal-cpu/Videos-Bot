"""Wait for each reel's words.json (voice done), then build it with finish.py. python watch_finish.py paper-a paper-b ..."""
import pathlib, subprocess, sys, time
R = pathlib.Path(__file__).parent.parent
for n in sys.argv[1:]:
    w = R / n / "words.json"
    while not w.exists(): time.sleep(20)
    time.sleep(10)
    r = subprocess.run([sys.executable, str(R / "paper-kit" / "finish.py"), n], capture_output=True, text=True)
    print(n, "rc", r.returncode, r.stdout[-600:], r.stderr[-600:], flush=True)
