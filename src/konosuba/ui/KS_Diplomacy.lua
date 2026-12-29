-- Static fallback in the stock diplomacy panel. Leave all other leaders alone.
local portrait=Controls.KSLeader
local anchor, fallback, current
local leaders={LEADER_AQUA=true,LEADER_MEGUMIN=true,LEADER_DARKNESS=true,LEADER_KAZUMA=true}

local function findControl(id)
  return ContextPtr:LookUpControl('/InGame/DiplomacyActionView/'..id)
      or ContextPtr:LookUpControl('/InGame/Diplomacy/DiplomacyActionView/'..id)
end

local function clear()
  if not current then return end
  current=nil
  portrait:SetHide(true)
  portrait:UnloadTexture()
  if fallback then fallback:SetAlpha(1) end
  UI.SetLeaderPosition(anchor:GetScreenOffset())
end

local function draw()
  if not current then return end
  local w,h=UIManager:GetScreenSizeVal()
  local side=math.floor(math.min(h*0.96,w*0.66))
  portrait:SetSizeVal(side,side)
  portrait:ReprocessAnchoring()
  -- The engine can still render a stock 3D actor behind its fallback control.
  UI.SetLeaderPosition(w*3,math.floor(h/2))
  if fallback then fallback:SetAlpha(0) end
  portrait:SetHide(false)
end

local function selectLeader(id)
  local cfg=id and PlayerConfigurations[id]
  local leader=cfg and cfg:GetLeaderTypeName()
  if not leaders[leader] or cfg:GetCivilizationTypeName()~='CIVILIZATION_AXEL' then
    clear()
    return
  end
  if not anchor then
    anchor=findControl('LeaderAnchor')
    if not anchor then print('[KonoSuba] missing diplomacy anchor');return end
    fallback=findControl('FallbackLeaderImage')
    portrait:ChangeParent(anchor)
  end
  if current~=leader then
    clear()
    local info=GameInfo.LoadingInfo[leader]
    if not info or not info.ForegroundImage then return end
    portrait:SetTexture(info.ForegroundImage)
    if not portrait:HasTexture() then
      print('[KonoSuba] missing diplomacy texture '..info.ForegroundImage)
      return
    end
    current=leader
    print('[KonoSuba] diplomacy '..leader..' '..info.ForegroundImage)
  end
  draw()
end

LuaEvents.DiploScene_SceneOpened.Add(selectLeader)
LuaEvents.DiploScene_CinemaSequence.Add(selectLeader)
LuaEvents.DiploScene_LeaderSelect.Add(selectLeader)
LuaEvents.DiploScene_SceneClosed.Add(clear)
Events.LeaderScreenFinishedLoading.Add(draw)
