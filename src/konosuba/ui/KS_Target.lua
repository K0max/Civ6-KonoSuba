include("KS_Rules")
local F=KS
local layer=UILens.CreateLensLayerHash('Hex_Coloring_Attack')
local selected=nil
local targets={}
local function cancel()
  if selected then UILens.ClearLayerHexes(layer);UILens.ToggleLayerOff(layer) end
  selected=nil;targets={}
end
local function findCircleCity(p)
  local circleIdx=GameInfo.Buildings.BUILDING_EXPLOSION_CIRCLE.Index
  local fallback=nil
  for _,c in p:GetCities():Members() do
    local b=c:GetBuildings()
    if b:HasBuilding(circleIdx) then
      if not b:IsPillaged(circleIdx) and F.prop(c,'CITY_EXHAUSTED_TURNS')==0 then return c end
      fallback=fallback or c
    end
  end
  return fallback
end
local function update()
  cancel()
  Controls.Cast:SetHide(true)
  Controls.ManaBar:SetHide(true)
  local id=Game.GetLocalPlayer()
  -- InGame loads additional UI contexts hidden, independently of child controls.
  local active=id>=0 and F.role(id)=='MEGUMIN'
  ContextPtr:SetHide(not active)
  if not active then return end
  local p=Players[id]
  if not p or not p.GetCities then return end
  local mana=p:GetProperty('KS_MANA')
  if mana==nil then mana=1 end
  local pcd=F.prop(p,'MEGUMIN_EXPLOSION_CD')
  local circleCity=findCircleCity(p)
  Controls.ManaBar:SetText(pcd>0 and Locale.Lookup('LOC_KS_MANA_BAR_CD',mana,pcd) or Locale.Lookup('LOC_KS_MANA_BAR',mana))
  Controls.ManaBar:SetToolTipString(Locale.Lookup(circleCity and 'LOC_KS_MANA_TIP_READY' or 'LOC_KS_MANA_TIP_BUILD'))
  Controls.ManaBar:SetHide(false)

  local c=UI.GetHeadSelectedCity()
  local circleIdx=GameInfo.Buildings.BUILDING_EXPLOSION_CIRCLE.Index
  if not c or c:GetOwner()~=id then return end
  local buildings=c:GetBuildings()
  local blocked
  if not buildings:HasBuilding(circleIdx) then blocked='LOC_KS_CAST_BUILD'
  elseif buildings:IsPillaged(circleIdx) then blocked='LOC_KS_CAST_REPAIR' end
  local cd=math.max(pcd,F.prop(c,'CITY_EXHAUSTED_TURNS'))
  Controls.Cast:SetText(Locale.Lookup('LOC_KS_CAST',mana,cd))
  Controls.Cast:SetDisabled(blocked~=nil or cd>0 or mana<1)
  Controls.Cast:SetToolTipString(Locale.Lookup(blocked or 'LOC_KS_AIM'))
  Controls.Cast:SetHide(false)
end
local function onManaClick()
  local id=Game.GetLocalPlayer()
  if id<0 or F.role(id)~='MEGUMIN' then return end
  local c=findCircleCity(Players[id])
  if c then
    UI.SelectCity(c)
    UI.LookAtPlot(c:GetX(),c:GetY())
    update()
  end
end
local function aim()
  if selected then update();return end
  local c=UI.GetHeadSelectedCity()
  if not c then return end
  local p=Players[Game.GetLocalPlayer()]
  local cat=F.chomusuke(p)
  selected=c:GetID()
  local tiles={}
  F.each(c:GetX(),c:GetY(),36,function(q)
    if F.aim(p,c,q,cat) then targets[q:GetIndex()]=true; table.insert(tiles,q:GetIndex()) end
  end)
  UILens.ToggleLayerOn(layer)
  UILens.SetLayerHexesColoredArea(layer,p:GetID(),tiles,UI.GetColorValue(0.9,0.28,0.1,0.45))
  Controls.Cast:SetText(Locale.Lookup('LOC_KS_CANCEL'))
end
local function input(msg)
  if not selected then return false end
  local event=msg:GetMessageType()
  if event==MouseEvents.RButtonUp or (event==KeyEvents.KeyUp and msg:GetKey()==Keys.VK_ESCAPE) then update();return true end
  if event==MouseEvents.LButtonUp then
    local i=UI.GetCursorPlotID()
    if targets[i] then
      local q=Map.GetPlotByIndex(i)
      local args={OnStart='MeguminCastExplosion',CityID=selected,TargetX=q:GetX(),TargetY=q:GetY()}
      cancel()
      Controls.Cast:SetDisabled(true)
      UI.RequestPlayerOperation(Game.GetLocalPlayer(),PlayerOperations.EXECUTE_SCRIPT,args)
      return true
    end
  end
  return false
end
local function init()
  if ExposedMembers then
    ExposedMembers.KS_Float = function(msg, x, y)
      if Game and Game.AddWorldViewText then
        pcall(Game.AddWorldViewText, 0, msg, x, y, 0)
      end
    end
  end
  Controls.ManaBar:RegisterCallback(Mouse.eLClick, onManaClick)
  Controls.Cast:RegisterCallback(Mouse.eLClick, aim)
  ContextPtr:SetInputHandler(input, true)
  Events.LoadScreenClose.Add(update)
  Events.LocalPlayerChanged.Add(update)
  Events.CitySelectionChanged.Add(update)
  Events.InterfaceModeChanged.Add(function()
    if not selected then update() end
  end)
  Events.CityProductionCompleted.Add(function(pID)
    if pID == Game.GetLocalPlayer() then update() end
  end)
  Events.CityAddedToMap.Add(function(pID)
    if pID == Game.GetLocalPlayer() then update() end
  end)
  Events.LocalPlayerTurnBegin.Add(update)
  Events.LocalPlayerTurnEnd.Add(cancel)
  Events.GameCoreEventPublishComplete.Add(function()
    if not selected then update() end
  end)
  print('[KonoSuba] targeting UI initialized')
  update()
end
init()
