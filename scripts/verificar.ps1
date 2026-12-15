param()
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")

# Los comandos externos no frenan con Stop; se revisa el código de salida de cada uno.
$pasos = @(
    @("-m", "pytest"),
    @("-m", "ruff", "check", "."),
    @("-m", "mypy", "app"),
    @("-m", "bandit", "-r", "app", "-ll"),
    @("-m", "scripts.exportar_contrato", "--verificar")
)
foreach ($argumentos in $pasos) {
    python @argumentos
    if ($LASTEXITCODE -ne 0) {
        Write-Error "Falló: python $($argumentos -join ' ')"
        exit 1
    }
}
