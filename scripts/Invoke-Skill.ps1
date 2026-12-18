<#
.SYNOPSIS
PowerShell runner for standalone skill repository dat-time-series-seasonality-forecast.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/dat-time-series-seasonality-forecast'
)

$ErrorActionPreference = 'Stop'
$SkillId = '211'
$SkillSlug = 'dat-time-series-seasonality-forecast'
$RepoUrl = 'https://github.com/vbc-official/dat-time-series-seasonality-forecast.git'

$RequiredInputs = @(
    @{ Field = 'Time-Series Table'; Detail = 'Regularly spaced date/timestamp column and numeric target metric.' },
    @{ Field = 'Forecast Horizon'; Detail = 'Number of future periods to predict (e.g., next 12 weeks or 6 months).' },
    @{ Field = 'Known Calendar Events'; Detail = 'Holidays, major promotions, price changes, or outage dates.' },
    @{ Field = 'Evaluation Metric'; Detail = 'Preferred error metric (MAE, RMSE, sMAPE, or WAPE for intermittent/zero-heavy series).' }
)
$Checklist = @(
    'Cleaned, gap-free time series with documented outlier/event annotations.',
    'STL decomposition summary (trend direction, seasonal peak/trough periods, residual diagnostics).',
    'Rolling-origin backtest table comparing Seasonal Naive vs candidate models (WAPE, MAE, Bias).',
    'Forecast table with point estimates and 80%/95% prediction intervals.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Time-Series Decomposition, Seasonality, and Baseline Forecasting'
            Category = 'Data Analytics & Spreadsheets'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
