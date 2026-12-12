# Build GRIT-AI-Office-<version>-windows-setup.exe
#   pwsh packaging/windows/build.ps1
# Needs: Windows, Inno Setup 6 (ISCC.exe), a Node.js folder in $env:NODE_DIR (copied into the app), GITHUB_TOKEN (optional).
# No code-signing certificate yet: Windows shows "Windows protected your PC" → More info → Run anyway.
$ErrorActionPreference = "Stop"
$Root = (Resolve-Path "$PSScriptRoot\..\..").Path
$Ver = (Get-Content "$Root\packaging\version.json" | ConvertFrom-Json).version
$Out = "$Root\dist"
$Stage = "$Out\stage"
if (Test-Path $Out) { Remove-Item -Recurse -Force $Out }
New-Item -ItemType Directory -Force -Path $Stage | Out-Null

Write-Host "── Python"
$PyUrl = (python "$Root\packaging\pick_python.py" "x86_64-pc-windows-msvc").Trim()
Write-Host $PyUrl
$Tgz = "$Out\python.tar.gz"
Invoke-WebRequest -Uri $PyUrl -OutFile $Tgz
tar -xzf $Tgz -C $Stage           # → $Stage\python
Remove-Item $Tgz
$Py = "$Stage\python\python.exe"
& $Py -m pip install --no-cache-dir --upgrade pip
& $Py -m pip install --no-cache-dir -r "$Root\packaging\requirements.txt"
if ($LASTEXITCODE -ne 0) { throw "pip install failed" }
& $Py -m pip install --no-cache-dir -r "$Root\packaging\requirements-optional.txt"
if ($LASTEXITCODE -ne 0) { Write-Host "(optional packages skipped)"; $global:LASTEXITCODE = 0 }

Write-Host "── Node.js"
if (-not $env:NODE_DIR) { throw "Set NODE_DIR to a Node.js folder (with node.exe)" }
New-Item -ItemType Directory -Force -Path "$Stage\runtime" | Out-Null
Copy-Item -Recurse $env:NODE_DIR "$Stage\runtime\node"
& "$Stage\runtime\node\node.exe" --version

Write-Host "── The office"
$Exclude = @("node_modules", "out", "data", ".venv", "dist", ".git", ".github", "tests", "outputs", "__pycache__")
robocopy $Root "$Stage\app" /E /NFL /NDL /NJH /NJS /XD $Exclude /XF "install.sh" | Out-Null
if ($LASTEXITCODE -ge 8) { throw "copy failed" } else { $global:LASTEXITCODE = 0 }
Write-Host "── Compile the office's code (machine code, not readable text)"
python -m pip install --quiet --no-cache-dir cython setuptools
python "$Root\packaging\compile_app.py" "$Stage\app" windows
if ($LASTEXITCODE -ne 0) { throw "compiling the office's code failed" }
& $Py "$Root\packaging\check_compiled.py" "$Stage\app"
if ($LASTEXITCODE -ne 0) { throw "the compiled office doesn't load in the bundled Python" }
Remove-Item -Force -ErrorAction SilentlyContinue "$Stage\app\packaging\compile_app.py", "$Stage\app\packaging\check_compiled.py", "$Stage\app\packaging\developer_source.py"
Remove-Item -Recurse -Force -ErrorAction SilentlyContinue "$Stage\app\packaging\keys", "$Stage\app\docs", "$Stage\app\CLAUDE.md"
& $Py -m compileall -q "$Stage\app" | Out-Null

Write-Host "── Installer"
$Iscc = @("${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe", "$env:ProgramFiles\Inno Setup 6\ISCC.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $Iscc) { throw "Inno Setup 6 isn't installed (choco install innosetup)" }
& $Iscc "/DAppVer=$Ver" "/DStage=$Stage" "$Root\packaging\windows\installer.iss"
if ($LASTEXITCODE -ne 0) { throw "Inno Setup failed" }
Get-ChildItem "$Out\*.exe" | ForEach-Object { Write-Host ("Built {0} ({1:N0} MB)" -f $_.Name, ($_.Length / 1MB)) }
