import json
import os
import subprocess
import sys
from pathlib import Path


root=Path(__file__).resolve().parents[1]
runtime=root/'.runtime'
if not (runtime/'config.json').exists(): raise RuntimeError('CONFIG_REQUIRED')
pythonw=Path(sys.executable).with_name('pythonw.exe')
if not pythonw.exists(): raise RuntimeError('PYTHONW_REQUIRED')
def literal(value): return "'"+str(value).replace("'","''")+"'"
script=f'''
$ErrorActionPreference = 'Stop'
$identity = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
$action = New-ScheduledTaskAction -Execute {literal(pythonw)} -Argument ('"' + {literal(root/'supervisor.py')} + '"') -WorkingDirectory {literal(root)}
$trigger = New-ScheduledTaskTrigger -AtLogOn -User $identity
$principal = New-ScheduledTaskPrincipal -UserId $identity -LogonType Interactive -RunLevel Limited
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1) -ExecutionTimeLimit ([TimeSpan]::Zero) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable
Register-ScheduledTask -TaskName 'AI17-Continuous-Worker' -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Description 'AI-17 private continuous worker; resumes checkpoint on login; inference stops at explicit gates.' -Force | Select-Object TaskName,State | ConvertTo-Json -Compress
'''
result=subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',script],text=True,capture_output=True,
    creationflags=subprocess.CREATE_NO_WINDOW)
if result.returncode: print('TASK_INSTALL_FAILED'); sys.exit(1)
print(result.stdout.strip())
