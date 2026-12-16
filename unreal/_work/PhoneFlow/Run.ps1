# Isolated Node process pinned to one logical processor. No browser or project build.
$ErrorActionPreference='Stop'
$PSNativeCommandUseErrorActionPreference=$false
$executable=(Get-Command node.exe -CommandType Application | Select-Object -First 1).Source
$hostProcess=Get-Process -Id $PID
$affinity=[long]$hostProcess.ProcessorAffinity
$mask=[long]0
for($index=0;$index -lt 32;$index++){
    if($affinity -band (1L -shl $index)){$mask=1L -shl $index}
}
if ($mask -eq 0) {throw 'No permitted CPU mask.'}
$run=New-Object -TypeName System.Diagnostics.ProcessStartInfo
$run.FileName=$executable
$run.UseShellExecute=$false
$run.CreateNoWindow=$true
$run.RedirectStandardOutput=$true
$run.RedirectStandardError=$true
$run.WorkingDirectory=$PSScriptRoot
$run.EnvironmentVariables['UV_THREADPOOL_SIZE']='1'
$run.ArgumentList.Add('--v8-pool-size=1')
$run.ArgumentList.Add('--single-threaded')
foreach($v in $args){$run.ArgumentList.Add([string]$v)}
$proc=$null
try {
    $hostProcess.ProcessorAffinity=[IntPtr]$mask
    $proc=[System.Diagnostics.Process]::Start($run)
    if(!$proc.HasExited){
        $proc.ProcessorAffinity=[IntPtr]$mask
        $proc.PriorityClass='BelowNormal'
        Write-Output "Node process $($proc.Id), CPU mask $($proc.ProcessorAffinity), priority $($proc.PriorityClass)"
    }
    $stdout=$proc.StandardOutput.ReadToEndAsync()
    $stderr=$proc.StandardError.ReadToEndAsync()
    $proc.WaitForExit()
    Write-Output $stdout.Result
    if($stderr.Result){Write-Output $stderr.Result}
    if($proc.ExitCode -ne 0){throw "Test exit $($proc.ExitCode)"}
}
finally {
    $hostProcess.ProcessorAffinity=[IntPtr]$affinity
    if($proc){$proc.Dispose()}
}
