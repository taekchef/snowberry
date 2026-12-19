# Portable build-time check only. No user32 calls outside Windows.
$ErrorActionPreference = 'Stop'
$script = (Resolve-Path (Join-Path $PSScriptRoot '../windows/Test-Windows.ps1')).Path
$tokens = $null
$issues = $null
[void][System.Management.Automation.Language.Parser]::ParseFile($script, [ref]$tokens, [ref]$issues)
if ($issues) { throw ($issues | Out-String) }
$compilation = @($tokens | Where-Object { $_.Kind -eq 'HereStringLiteral' })
if ($compilation.Count -ne 1) { throw 'Missing C# definition.' }
Add-Type -TypeDefinition $compilation[0].Value
[Snowberry.WinCursor].GetMethod('Probe').ToString()
Write-Host 'PowerShell script parsed. C# native declarations compiled.'
