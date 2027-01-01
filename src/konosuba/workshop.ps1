# Uses the managed SDK shipped in Civilization VI SDK/ModUploader.
param([Parameter(Mandatory=$true)][string]$RequestPath)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)

function Write-WorkshopStatus([string]$Message) {
    [Console]::WriteLine("KSUG $Message")
}

function Wait-WorkshopCall($Call, [Type]$ResultType) {
    if ($Call.m_SteamAPICall -eq 0) { throw "Steam rejected $($ResultType.Name)" }
    $timer = [Diagnostics.Stopwatch]::StartNew()
    $failed = $false
    while (-not [Steamworks.SteamUtils]::IsAPICallCompleted($Call, [ref]$failed)) {
        if ($timer.Elapsed.TotalMinutes -gt 10) {
            throw "Timed out awaiting $($ResultType.Name). Check Workshop before retrying."
        }
        Start-Sleep -Milliseconds 200
    }
    if ($failed) { throw "Steam I/O error: $($ResultType.Name)" }
    $size = [Runtime.InteropServices.Marshal]::SizeOf([type]$ResultType)
    $buffer = [Runtime.InteropServices.Marshal]::AllocHGlobal($size)
    try {
        $callback = $ResultType.GetField('k_iCallback').GetRawConstantValue()
        $ok = [Steamworks.SteamUtils]::GetAPICallResult($Call, $buffer, $size, $callback, [ref]$failed)
        if (-not $ok -or $failed) { throw "No result: $($ResultType.Name)" }
        return [Runtime.InteropServices.Marshal]::PtrToStructure($buffer, [type]$ResultType)
    } finally {
        [Runtime.InteropServices.Marshal]::FreeHGlobal($buffer)
    }
}

function Confirm-WorkshopResult($Result) {
    if ($Result.m_eResult -ne [Steamworks.EResult]::k_EResultOK) {
        throw "Steam result: $($Result.m_eResult)"
    }
}

function Confirm-WorkshopOwner($Item, $Game) {
    $query = [Steamworks.SteamUGC]::CreateQueryUGCDetailsRequest([Steamworks.PublishedFileId_t[]]@($Item), 1)
    try {
        $call = [Steamworks.SteamUGC]::SendQueryUGCRequest($query)
        $result = Wait-WorkshopCall $call ([Steamworks.SteamUGCQueryCompleted_t])
        Confirm-WorkshopResult $result
        $details = [Steamworks.SteamUGCDetails_t]::new()
        if (-not [Steamworks.SteamUGC]::GetQueryUGCResult($query, 0, [ref]$details)) {
            throw 'Workshop item not found'
        }
        Confirm-WorkshopResult $details
        if ($details.m_nPublishedFileId.m_PublishedFileId -ne $Item.m_PublishedFileId -or
            $details.m_nConsumerAppID.m_AppId -ne $Game.m_AppId -or
            $details.m_ulSteamIDOwner -ne [Steamworks.SteamUser]::GetSteamID().m_SteamID) {
            throw 'Expected a Civilization VI item owned by the logged-in Steam account'
        }
        Write-WorkshopStatus 'Verified item owner and game.'
    } finally {
        [void][Steamworks.SteamUGC]::ReleaseQueryUGCRequest($query)
    }
}

function Send-WorkshopUpdate($Plan, $Game, $Item, $Update) {
    $ugc = [Steamworks.SteamUGC]::StartItemUpdate($Game, $Item)
    if ($ugc.m_UGCUpdateHandle -eq [uint64]::MaxValue) { throw 'StartItemUpdate failed' }
    if (-not [Steamworks.SteamUGC]::SetItemUpdateLanguage($ugc, $Update.language)) { throw 'SetItemUpdateLanguage failed' }
    if (-not [Steamworks.SteamUGC]::SetItemTitle($ugc, $Update.title)) { throw 'SetItemTitle failed' }
    if ($Update.description -and -not [Steamworks.SteamUGC]::SetItemDescription($ugc, $Update.description)) {
        throw 'SetItemDescription failed'
    }
    # Shared content is sent once. Subsequent submissions only change localized text.
    if ($Update.language -eq 'english') {
        if ($Plan.tags -and -not [Steamworks.SteamUGC]::SetItemTags($ugc, [string[]]$Plan.tags)) {
            throw 'SetItemTags failed'
        }
        if ($Plan.create -and -not [Steamworks.SteamUGC]::SetItemVisibility($ugc, [Steamworks.ERemoteStoragePublishedFileVisibility]::k_ERemoteStoragePublishedFileVisibilityPrivate)) {
            throw 'Could not make the new item private'
        }
        if ($Plan.content -and -not [Steamworks.SteamUGC]::SetItemContent($ugc, $Plan.content)) { throw 'SetItemContent failed' }
        if ($Plan.preview -and -not [Steamworks.SteamUGC]::SetItemPreview($ugc, $Plan.preview)) { throw 'SetItemPreview failed' }
    }
    $call = [Steamworks.SteamUGC]::SubmitItemUpdate($ugc, '')
    $result = Wait-WorkshopCall $call ([Steamworks.SubmitItemUpdateResult_t])
    Confirm-WorkshopResult $result
    if ($result.m_bUserNeedsToAcceptWorkshopLegalAgreement) { throw 'Accept the Steam Workshop agreement before continuing' }
}

function Invoke-WorkshopPlan($Plan) {
    $game = [Steamworks.AppId_t]::new($Plan.game_app_id)
    $item = $null
    if ($Plan.item) {
        $item = [Steamworks.PublishedFileId_t]::new([uint64]$Plan.item)
        Confirm-WorkshopOwner $item $game
    }
    if ($Plan.submit -ne $true) { return }
    if ($Plan.create) {
        if ($item -or -not $Plan.content -or -not $Plan.preview) { throw 'Invalid new item request' }
        $call = [Steamworks.SteamUGC]::CreateItem($game, [Steamworks.EWorkshopFileType]::k_EWorkshopFileTypeCommunity)
        $created = Wait-WorkshopCall $call ([Steamworks.CreateItemResult_t])
        Confirm-WorkshopResult $created
        $item = $created.m_nPublishedFileId
        Write-WorkshopStatus "Created Workshop item $($item.m_PublishedFileId). Use --item-id $($item.m_PublishedFileId) for retries."
        if ($created.m_bUserNeedsToAcceptWorkshopLegalAgreement) { throw 'Accept the Steam Workshop agreement and retry with --item-id' }
    }
    if (-not $item) { throw 'Missing Workshop item' }
    foreach ($update in $Plan.updates) {
        Write-WorkshopStatus "Submitting $($update.language) to $($item.m_PublishedFileId)"
        Send-WorkshopUpdate $Plan $game $item $update
        Write-WorkshopStatus "Completed $($update.language)"
    }
}

$initialized = $false
try {
    $plan = Get-Content -LiteralPath $RequestPath -Raw -Encoding UTF8 | ConvertFrom-Json
    $sdk = [Environment]::CurrentDirectory
    $env:PATH = "$sdk;$env:PATH"
    [void][Reflection.Assembly]::LoadFrom((Join-Path $sdk 'Steamworks.NET.dll'))
    $initialized = [Steamworks.SteamAPI]::Init()
    if (-not $initialized) { throw 'Steam initialization failed. Start Steam and sign in.' }
    if ([Steamworks.SteamUtils]::GetAppID().m_AppId -ne $plan.sdk_app_id) { throw 'Unexpected SDK AppID' }
    if (-not [Steamworks.SteamUser]::BLoggedOn()) { throw 'Steam account is offline' }
    Write-WorkshopStatus 'Civilization VI SDK and Steam login OK.'
    Invoke-WorkshopPlan $plan
    Write-WorkshopStatus 'OK'
} catch {
    Write-WorkshopStatus "Error at line $($_.InvocationInfo.ScriptLineNumber): $($_.Exception.Message)"
    exit 1
} finally {
    if ($initialized) { [Steamworks.SteamAPI]::Shutdown() }
}
