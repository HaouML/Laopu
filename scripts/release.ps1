# 一键发布：创建 GitHub Release、上传 APK、更新 update.json
# 用法：
#   $env:GITHUB_TOKEN = "<token>"
#   .\scripts\release.ps1 -Apk .\Dolphy_build_signed.apk -Version 3.1 -VersionCode 31 -Mandatory:$false -Changelog "修复问题`n新增功能"
param(
    [Parameter(Mandatory = $true)][string]$Apk,
    [Parameter(Mandatory = $true)][string]$Version,
    [Parameter(Mandatory = $true)][int]$VersionCode,
    [switch]$Mandatory,
    [string]$Changelog = "",
    [string]$Owner = "HaouML",
    [string]$Repo = "Laopu",
    [string]$Token = $env:GITHUB_TOKEN
)

$ErrorActionPreference = "Stop"
if (-not (Test-Path $Apk)) { throw "APK 不存在: $Apk" }
if ([string]::IsNullOrWhiteSpace($Token)) { throw "请设置 GITHUB_TOKEN 或 -Token" }

$headers = @{
    Authorization = "token $Token"
    "User-Agent"  = "Laopu-Release"
    Accept        = "application/vnd.github+json"
}
$api = "https://api.github.com/repos/$Owner/$Repo"
$tag = "v$Version"
$assetName = "Laopu-$Version.apk"
$apkFull = (Resolve-Path $Apk).Path

Write-Host "[1/4] 计算 SHA-256 ..."
$sha = (Get-FileHash $apkFull -Algorithm SHA256).Hash.ToLower()
Write-Host "      $sha"

Write-Host "[2/4] 创建 Release $tag ..."
$releaseBody = @{
    tag_name         = $tag
    name             = "老普 $Version"
    body             = $Changelog
    draft            = $false
    prerelease       = $false
} | ConvertTo-Json -Depth 3
$release = Invoke-RestMethod -Uri "$api/releases" -Method Post -Headers $headers -Body ([Text.Encoding]::UTF8.GetBytes($releaseBody)) -ContentType "application/json; charset=utf-8"
$releaseId = $release.id
Write-Host "      release id = $releaseId"

Write-Host "[3/4] 上传资产 $assetName ..."
$up = Invoke-RestMethod -Uri "https://uploads.github.com/repos/$Owner/$Repo/releases/$releaseId/assets?name=$assetName" -Method Post -Headers $headers -ContentType "application/vnd.android.package-archive" -InFile $apkFull
Write-Host "      size = $($up.size)"

Write-Host "[4/4] 更新 update.json ..."
$url = "https://github.com/$Owner/$Repo/releases/download/$tag/$assetName"
$manifest = @{
    versionCode = $VersionCode
    versionName = $Version
    mandatory   = [bool]$Mandatory
    url         = $url
    sha256      = $sha
    changelog   = $Changelog
} | ConvertTo-Json -Depth 3

$cur = Invoke-RestMethod -Uri "$api/contents/update.json" -Headers $headers
$body = @{
    message = "release $tag"
    content = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($manifest))
    sha     = $cur.sha
} | ConvertTo-Json -Depth 3
Invoke-RestMethod -Uri "$api/contents/update.json" -Method Put -Headers $headers -Body ([Text.Encoding]::UTF8.GetBytes($body)) -ContentType "application/json; charset=utf-8" | Out-Null

Write-Host ""
Write-Host "发布完成："
Write-Host "  下载地址: $url"
Write-Host "  更新清单: https://raw.githubusercontent.com/$Owner/$Repo/main/update.json"
Write-Host "  强制更新: $([bool]$Mandatory)"
