# Publica una nueva version de WinSweep: compila, sube el codigo, crea la release y actualiza la web.
# Uso normal: doble clic en publicar.bat. Solo ASCII en este archivo (PowerShell 5.1 lee mal otros).
param([switch]$Prueba)      # -Prueba: sin cuenta atras ni espera de la web (solo para tests)

$ErrorActionPreference = 'Continue'      # los comandos externos se comprueban con $LASTEXITCODE
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
$RAIZ = $PSScriptRoot
Set-Location -LiteralPath $RAIZ
$REPO = 'WinSweep-App/WinSweep'
$URLWEB = 'https://winsweep-app.github.io/WinSweep/'
$script:etapa = 'Inicio'

function Paso($t) { $script:etapa = $t; Write-Host "`n== $t" -ForegroundColor Cyan }
function Run([string]$Exe, [string[]]$Argumentos) {
    & $Exe @Argumentos
    if ($LASTEXITCODE -ne 0) { throw "Ha fallado: $Exe $($Argumentos -join ' ') (codigo $LASTEXITCODE)" }
}
function Salida([string]$Exe, [string[]]$Argumentos) {
    $o = & $Exe @Argumentos
    if ($LASTEXITCODE -ne 0) { throw "Ha fallado: $Exe $($Argumentos -join ' ') (codigo $LASTEXITCODE)" }
    return (($o | Out-String).Trim())
}
function Codigo([string]$Exe, [string[]]$Argumentos) { & $Exe @Argumentos *> $null; return $LASTEXITCODE }
function Ruta([string]$r) { return (Join-Path $RAIZ $r) }
function Reemplazar([string]$Archivo, [string]$Patron, [string]$Nuevo, [switch]$Obligatorio) {
    $ruta = Ruta $Archivo
    $texto = [IO.File]::ReadAllText($ruta)
    if ($Obligatorio -and -not [regex]::IsMatch($texto, $Patron)) { throw "No encuentro lo que hay que actualizar en $Archivo" }
    [IO.File]::WriteAllText($ruta, [regex]::Replace($texto, $Patron, $Nuevo))
}

try {
    Paso 'Comprobando requisitos'
    foreach ($c in 'git', 'gh', 'py') {
        if (-not (Get-Command $c -ErrorAction SilentlyContinue)) {
            throw "Falta '$c'. Para GitHub CLI: winget install GitHub.cli (y vuelve a abrir esta ventana)."
        }
    }
    if ((Codigo gh @('auth', 'status')) -ne 0) { throw 'No has iniciado sesion en GitHub CLI. Ejecuta: gh auth login' }
    foreach ($f in 'build.bat', 'LICENSE', 'winsweep.py', 'README.md', 'web/index.html', 'docs/index.html', 'docs/docs.html', 'docs/script.js') {
        if (-not (Test-Path -LiteralPath (Ruta $f))) { throw "Falta el archivo $f" }
    }
    $rama = Salida git @('rev-parse', '--abbrev-ref', 'HEAD')
    $defecto = Salida gh @('repo', 'view', $REPO, '--json', 'defaultBranchRef', '--jq', '.defaultBranchRef.name')
    if ($rama -ne $defecto) { throw "Estas en la rama '$rama'. Publica desde '$defecto'." }
    Run git @('fetch', '--quiet', '--tags')
    if ([int](Salida git @('rev-list', '--count', 'HEAD..@{u}')) -gt 0) {
        throw 'En GitHub hay cambios que no tienes. Ejecuta primero: git pull'
    }

    # Que dist, build y la cache de Python no acaben en el repositorio
    $ign = Ruta '.gitignore'
    $actualIgn = if (Test-Path -LiteralPath $ign) { [IO.File]::ReadAllText($ign) } else { '' }
    $faltan = @('dist/', 'build/', '__pycache__/', '*.pyc') | Where-Object { $actualIgn -notmatch ('(?m)^' + [regex]::Escape($_) + '\s*$') }
    if ($faltan) {
        $sep = if ($actualIgn -and -not $actualIgn.EndsWith("`n")) { "`r`n" } else { '' }
        [IO.File]::AppendAllText($ign, $sep + (($faltan -join "`r`n") + "`r`n"))
    }
    if (Salida git @('ls-files', 'dist', 'build')) {
        throw 'dist o build estan en el repositorio. Ejecuta: git rm -r --cached dist build  y vuelve a intentarlo.'
    }

    if (Test-Path -LiteralPath (Ruta 'tests')) {
        Paso 'Ejecutando tests'
        Run py @('-m', 'unittest', 'discover', '-s', 'tests', '-v')
    }

    Paso 'Version'
    $buildTxt = [IO.File]::ReadAllText((Ruta 'build.bat'))
    $actual = [regex]::Match($buildTxt, '(?m)^set VERSION=([^\r\n]+)').Groups[1].Value.Trim()
    $previa = Salida git @('tag', '--list', 'v*', '--sort=-v:refname') | ForEach-Object { ($_ -split "`n")[0].Trim() }
    Write-Host "Version actual en el proyecto: $actual   Ultima release: $previa"
    $ver = (Read-Host 'Numero de la NUEVA version (ejemplo 1.0.2)').Trim().TrimStart('v', 'V')
    if ($ver -notmatch '^\d+\.\d+\.\d+$') { throw "La version '$ver' no es valida. Usa tres numeros, por ejemplo 1.0.2" }
    if ($previa -and ([version]$ver -le [version]$previa.TrimStart('v'))) { throw "La version $ver no es mayor que la ultima release ($previa)." }
    $tag = "v$ver"
    if ((Codigo git @('rev-parse', '-q', '--verify', "refs/tags/$tag")) -eq 0 -or (Salida git @('ls-remote', '--tags', 'origin', $tag)) -or
        (Codigo gh @('release', 'view', $tag, '--repo', $REPO)) -eq 0) { throw "La version $tag ya existe." }
    $cambios = if ($previa) { Salida git @('log', "$previa..HEAD", '--no-merges', '--pretty=format:- %s', '-n', '30') } else { '' }
    if (-not $cambios) {
        $notaManual = (Read-Host 'Sin commits previos desde la ultima release. Resumen de cambios (Enter para omitir)').Trim()
        if ($notaManual) { $cambios = "- $notaManual" }
    }

    Paso "Actualizando la version a $ver y compilando"
    Reemplazar 'web/index.html' '<small>v[\d.]+</small>' "<small>v$ver</small>" -Obligatorio
    Reemplazar 'build.bat' '(?m)^set VERSION=[^\r\n]*' "set VERSION=$ver" -Obligatorio
    & cmd.exe /c "build.bat $ver nopause"
    if ($LASTEXITCODE -ne 0) { throw 'La compilacion ha fallado (mira los mensajes de arriba). No se ha publicado nada.' }
    foreach ($f in 'dist/WinSweep/WinSweep.exe', 'dist/WinSweep/LICENSE', 'dist/WinSweep/_internal/web/index.html') {
        if (-not (Test-Path -LiteralPath (Ruta $f))) { throw "Falta '$f' en el compilado." }
    }
    $zip = Ruta "dist/WinSweepv$ver.zip"
    $shaTxt = "$zip.sha256.txt"
    if (-not (Test-Path -LiteralPath $zip) -or -not (Test-Path -LiteralPath $shaTxt)) { throw 'No se ha generado el ZIP o su SHA-256.' }
    $hash = (Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash
    $mb = ([math]::Round((Get-Item -LiteralPath $zip).Length / 1MB, 2)).ToString('0.00', [Globalization.CultureInfo]::InvariantCulture)
    $mbEs = $mb.Replace('.', ',')

    Paso 'Actualizando README y web'
    foreach ($f in 'README.md', 'docs/index.html', 'docs/docs.html', 'docs/script.js') {
        Reemplazar $f 'v\d+\.\d+\.\d+' "v$ver"
    }
    foreach ($f in 'README.md', 'docs/index.html', 'docs/docs.html') { Reemplazar $f '\b[0-9A-Fa-f]{64}\b' $hash -Obligatorio }
    foreach ($f in 'README.md', 'docs/index.html', 'docs/script.js') { Reemplazar $f '\d+,\d{2} MB' "$mbEs MB" -Obligatorio }
    Reemplazar 'docs/script.js' '\d+\.\d{2} MB' "$mb MB" -Obligatorio

    Paso 'Resumen'
    Write-Host "Version:  $tag"
    Write-Host "ZIP:      $(Split-Path $zip -Leaf)  ($mb MB)"
    Write-Host "SHA-256:  $hash"
    Write-Host 'Archivos que se van a subir:'
    Run git @('status', '--short')
    if (-not $Prueba) {
        Write-Host "`nPublicando en 10 segundos. Pulsa Ctrl+C para cancelar (no se habra publicado nada)." -ForegroundColor Yellow
        Start-Sleep -Seconds 10
    }

    Paso 'Subiendo el codigo'
    Run git @('add', '-A', '--', '.', ':!README.md', ':!docs')
    $binarios = (Salida git @('diff', '--cached', '--name-only')) -split '\r?\n' | Where-Object { $_ -match '\.(zip|exe|dll|pyd)$' }
    if ($binarios) { Run git @('reset', '--quiet'); throw "Iba a subir binarios al repositorio: $binarios" }
    if ((Codigo git @('diff', '--cached', '--quiet')) -ne 0) { Run git @('commit', '-m', "WinSweep $tag") }
    Run git @('push')
    $commit = Salida git @('rev-parse', 'HEAD')

    Paso 'Creando la release en GitHub'
    $notas = "Descarga WinSweepv$ver.zip, descomprimelo completo y ejecuta WinSweep.exe.`n`nSHA-256: $hash"
    if ($cambios) { $notas += "`n`nCambios:`n$cambios" }
    Run gh @('release', 'create', $tag, $zip, $shaTxt, '--repo', $REPO, '--target', $commit, '--title', "WinSweep $tag", '--notes', $notas)

    Paso 'Subiendo README y web'
    Run git @('add', 'README.md', 'docs')
    if ((Codigo git @('diff', '--cached', '--quiet')) -ne 0) { Run git @('commit', '-m', "Docs: $tag") }
    Run git @('push')
    Run git @('fetch', '--quiet', '--tags')

    Paso 'Verificando'
    $tmp = Join-Path ([IO.Path]::GetTempPath()) "winsweep-$ver"
    New-Item -ItemType Directory -Force -Path $tmp | Out-Null
    Run gh @('release', 'download', $tag, '--repo', $REPO, '--pattern', "WinSweepv$ver.zip", '--dir', $tmp, '--clobber')
    $descargado = (Get-FileHash -LiteralPath (Join-Path $tmp "WinSweepv$ver.zip") -Algorithm SHA256).Hash
    Remove-Item -LiteralPath $tmp -Recurse -Force -ErrorAction SilentlyContinue
    if ($descargado -ne $hash) { throw 'El ZIP descargado de GitHub NO coincide con el compilado. Revisa la release.' }
    Write-Host 'OK: el ZIP de GitHub coincide con el compilado.' -ForegroundColor Green
    $web = $false
    if (-not $Prueba) {
        Write-Host 'Esperando a GitHub Pages (hasta 5 minutos)...'
        for ($i = 0; $i -lt 20 -and -not $web; $i++) {
            try { $web = (Invoke-WebRequest -UseBasicParsing -Uri "$($URLWEB)?c=$([guid]::NewGuid())").Content -match $hash } catch { }
            if (-not $web) { Start-Sleep -Seconds 15 }
        }
    }
    if ($web) { Write-Host 'OK: la web ya muestra la version nueva.' -ForegroundColor Green }
    else { Write-Host 'La web aun no muestra la version nueva; GitHub Pages puede tardar unos minutos mas.' -ForegroundColor Yellow }

    Write-Host "`nPUBLICADO $tag" -ForegroundColor Green
    Write-Host "Release: https://github.com/$REPO/releases/tag/$tag"
    Write-Host "Web:     $URLWEB"
    exit 0
}
catch {
    Write-Host "`nERROR en la etapa '$script:etapa':" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    Write-Host 'Los archivos modificados siguen en tu carpeta. Lo que ya se subio a GitHub no se deshace solo.'
    exit 1
}