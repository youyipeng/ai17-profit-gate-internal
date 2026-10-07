"""Hidden Task Scheduler entry point; no PowerShell policy changes needed."""
import json
import os
import subprocess
import sys
from pathlib import Path


root=Path(__file__).resolve().parent
runtime=root/'.runtime'
python=Path(sys.executable).with_name('python.exe') if os.name=='nt' else Path(sys.executable)
with (runtime/'supervisor.stdout.log').open('a',encoding='utf-8') as stdout, (runtime/'supervisor.stderr.log').open('a',encoding='utf-8') as stderr:
    process=subprocess.Popen([str(python),str(root/'worker.py'),'--config',str(runtime/'config.json'),'--no-integrations'],
        cwd=str(root),stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,
        creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
    (runtime/'worker.pid').write_text(str(process.pid),encoding='utf-8')
    code=process.wait()
sys.exit(code)
