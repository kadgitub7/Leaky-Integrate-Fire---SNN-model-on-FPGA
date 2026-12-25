# stop my own end-to-end runs only
Get-CimInstance Win32_Process | ? { $_.Name -match 'bash|xargs|python|ngspice' -and $_.CommandLine -match 'rune2e|e2e\.py|clf2/e2e_' } | % { Stop-Process -Id $_.ProcessId -Force -EA 0 }
