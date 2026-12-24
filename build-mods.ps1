<#
.SYNOPSIS
    Builds the Fabric mods in mods/ and copies their JARs to matching folders in libs/.
.DESCRIPTION
    Initialize the Git submodules before running this script. Use JDK 25 via
    JAVA_HOME, PATH, or the optional -JavaHome parameter.
#>
param([string]$JavaHome = $env:JAVA_HOME)

$ErrorActionPreference = 'Stop'

$mods = @(Get-ChildItem -LiteralPath (Join-Path $PSScriptRoot 'mods') -Directory)
if ($mods.Count -eq 0) {
    throw 'No mod projects found in mods/.'
}
foreach ($mod in $mods) {
    if (-not (Test-Path -LiteralPath (Join-Path $mod.FullName 'gradlew.bat') -PathType Leaf)) {
        throw "No Gradle wrapper found in mods/$($mod.Name). Initialize the submodules with git submodule update --init --recursive."
    }
}

$originalJavaHome = $env:JAVA_HOME
if ($JavaHome) {
    $JavaHome = (Resolve-Path -LiteralPath $JavaHome).ProviderPath
    if (-not (Test-Path -LiteralPath (Join-Path $JavaHome 'bin/javac.exe') -PathType Leaf)) {
        throw "JDK not found at '$JavaHome'. Set JAVA_HOME or pass -JavaHome with the JDK 25 directory."
    }
} elseif (-not (Get-Command javac.exe -ErrorAction SilentlyContinue)) {
    throw 'JDK 25 is required. Set JAVA_HOME, add the JDK to PATH, or pass -JavaHome.'
}

$tempPath = Join-Path ([System.IO.Path]::GetTempPath()) "minecraft-mod-build-$([guid]::NewGuid())"
$staging = New-Item -ItemType Directory -Path $tempPath
try {
    $env:JAVA_HOME = $JavaHome
    $initScript = Join-Path $staging.FullName 'collect-fabric-mod.gradle'
    @'
gradle.projectsEvaluated {
    gradle.rootProject.allprojects { project ->
        if (!project.pluginManager.hasPlugin('net.fabricmc.fabric-loom')) {
            return
        }
        def modJar = project.tasks.named('jar', Jar)
        project.tasks.register('collectFabricModJar', Copy) {
            dependsOn(project.tasks.named('build'))
            from(modJar.flatMap { it.archiveFile })
            into(project.providers.gradleProperty('fabricJarDestination'))
        }
    }
}
'@ | Set-Content -LiteralPath $initScript -Encoding ASCII

    $jarsByMod = @{}
    foreach ($mod in $mods) {
        $wrapper = Join-Path $mod.FullName 'gradlew.bat'
        $output = Join-Path $staging.FullName $mod.Name
        Write-Host "Building $($mod.Name)"
        & $wrapper --project-dir $mod.FullName --console=plain --init-script $initScript `
            "-PfabricJarDestination=$output" collectFabricModJar
        if ($LASTEXITCODE -ne 0) {
            throw "Gradle failed for $($mod.Name) (exit code $LASTEXITCODE)."
        }

        $modJars = @(Get-ChildItem -LiteralPath $output -Filter '*.jar' -File)
        if ($modJars.Count -eq 0) {
            throw "No Fabric mod JAR produced by $($mod.Name)."
        }
        $jarsByMod[$mod.Name] = $modJars
    }

    $libs = Join-Path $PSScriptRoot 'libs'
    foreach ($mod in $mods) {
        $destination = Join-Path $libs $mod.Name
        New-Item -ItemType Directory -Path $destination -Force | Out-Null
        foreach ($jar in $jarsByMod[$mod.Name]) {
            Copy-Item -LiteralPath $jar.FullName -Destination $destination -Force
            Write-Host "Copied libs/$($mod.Name)/$($jar.Name)"
        }
    }
} finally {
    $env:JAVA_HOME = $originalJavaHome
    $resolvedStaging = (Resolve-Path -LiteralPath $staging.FullName).ProviderPath
    if ($resolvedStaging -eq [System.IO.Path]::GetFullPath($tempPath)) {
        Remove-Item -LiteralPath $resolvedStaging -Recurse -Force
    }
}
