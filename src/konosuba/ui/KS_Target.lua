include("KS_Rules")
include("KS_Explosion")
include("PopupDialog.lua")
local F=KS
local pending,confirmation
local layer=UILens.CreateLensLayerHash('Hex_Coloring_Attack')
local selected=nil
local targets={}
local function cancel()
  if selected then UILens.ClearLayerHexes(layer);UILens.ToggleLayerOff(layer) end
  selected=nil;targets={};confirmation=nil
end
local actions
local function showCast(show)
  if show and not actions then
    actions=ContextPtr:LookUpControl('/InGame/CityPanel/ActionStack')
    if not actions then return end
    Controls.Cast:ChangeParent(actions)
    Controls.CastIcon:SetIcon('ICON_BUILDING_EXPLOSION_CIRCLE')
  end
  if not actions or Controls.Cast:IsHidden()==(not show) then return end
  Controls.Cast:SetHide(not show)
  actions:CalculateSize()
  actions:GetParent():ReprocessAnchoring()
  actions:GetParent():GetParent():CalculateSize()
  actions:GetParent():GetParent():ReprocessAnchoring()
end
local function update()
  cancel()
  local id=Game.GetLocalPlayer()
  local active=id>=0 and F.role(id)=='MEGUMIN'
  ContextPtr:SetHide(not active)
  local c=active and UI.GetHeadSelectedCity()
  if not c or c:GetOwner()~=id then showCast(false); return end
  showCast(true)
  local p=Players[id]
  local mana=F.manaAmount(p)
  local pcd=F.prop(p,'MEGUMIN_EXPLOSION_CD')
  local circleIdx=GameInfo.Buildings.BUILDING_EXPLOSION_CIRCLE.Index
  local buildings=c:GetBuildings()
  local blocked
  if not buildings:HasBuilding(circleIdx) then blocked='LOC_KS_CAST_BUILD'
  elseif buildings:IsPillaged(circleIdx) then blocked='LOC_KS_CAST_REPAIR' end
  local cd=math.max(pcd,F.prop(c,'CITY_EXHAUSTED_TURNS'))
  Controls.Cast:SetDisabled(pending~=nil or blocked~=nil or cd>0 or mana<1)
  Controls.Cast:SetToolTipString(Locale.Lookup('LOC_KS_CAST',mana,cd)..'[NEWLINE]'..Locale.Lookup(blocked or 'LOC_KS_AIM',F.range(p,c),F.radius(c)))
end
local function aim()
  if pending then return end
  if selected then update();return end
  local c=UI.GetHeadSelectedCity()
  if not c then return end
  local p=Players[Game.GetLocalPlayer()]
  local cat=F.chomusuke(p)
  selected=c:GetID()
  local tiles={}
  local function mark(q)
    local index=q:GetIndex()
    if not targets[index] then targets[index]=true; table.insert(tiles,index) end
  end
  F.each(c:GetX(),c:GetY(),F.range(p,c),mark)
  if cat then
    F.each(cat:GetX(),cat:GetY(),F.catSight(p,cat),function(q)
      if F.aim(p,c,q,cat) then mark(q) end
    end)
  end
  UILens.ToggleLayerOn(layer)
  UILens.SetLayerHexesColoredArea(layer,p:GetID(),tiles,UI.GetColorValue(0.9,0.28,0.1,0.45))
  Controls.Cast:SetToolTipString(Locale.Lookup('LOC_KS_CANCEL'))
end
local function stopEffect()
  if pending then
    pending=nil
    ContextPtr:ClearUpdate()
    if Controls.Explosion then Controls.Explosion:SetHide(true) end
  end
end
local function draw(key,x,y,w,h,alpha)
  local sprite=Controls[key]
  local hidden=alpha<=0 or w<1 or h<1
  sprite:SetHide(hidden)
  if hidden then return end
  sprite:SetOffsetVal(math.floor(x),math.floor(y))
  sprite:SetSizeVal(math.floor(w),math.floor(h))
  sprite:SetAlpha(alpha)
  sprite:ReprocessAnchoring()
end
local function impact()
  if not pending or not pending.args then return end
  local args=pending.args
  pending.args=nil
  print('[KonoSuba] Explosion request city='..args.CityID..' target='..args.TargetX..','..args.TargetY..' radius='..args.Radius..' wars='..(args.WarTargets or 'none'))
  UI.RequestPlayerOperation(pending.player,PlayerOperations.EXECUTE_SCRIPT,args)
end
local function advance(dt)
  if not pending then return end
  if Game.GetLocalPlayer()~=pending.player then stopEffect();return end
  pending.time=pending.time+dt
  if pending.time>=F.impactTime then impact() end
  if not pending then return end
  local ok,err=pcall(F.explosionFrame,pending.time,draw)
  if not ok then
    print('[KonoSuba] Spell effect failed: '..tostring(err))
    impact()
  end
  if not ok or pending.time>=F.effectDuration then stopEffect();update() end
end
local function positionEffect(args)
  UI.LookAtPlot(args.TargetX,args.TargetY)
  local x,y,z=UI.GridToWorld(args.TargetX,args.TargetY)
  Controls.Explosion:SetWorldPositionVal(x,y,z)
  Controls.Explosion:SetHide(false)
  ContextPtr:SetUpdate(advance)
end
local function startEffect(args)
  pending={player=Game.GetLocalPlayer(),args=args,time=0}
  Controls.Cast:SetDisabled(true)
  if not Controls.Explosion then impact(); stopEffect(); update(); return end
  local ok,err=pcall(positionEffect,args)
  if not ok then
    print('[KonoSuba] Spell positioning failed: '..tostring(err))
    impact(); stopEffect(); update(); return
  end
  advance(0)
end
local function confirmTarget(q)
  local owner=Game.GetLocalPlayer()
  local args={OnStart='MeguminCastExplosion',CityID=selected,TargetX=q:GetX(),TargetY=q:GetY()}
  local city=UI.GetHeadSelectedCity()
  if not city or city:GetID()~=selected then update(); return end
  args.Radius=F.radius(city)
  confirmation=args
  local dialog=PopupDialogInGame:new('KS_ConfirmExplosion')
  local wars,legal=F.blastWars(Players[owner],q,args.Radius)
  if #wars>0 then args.WarTargets=table.concat(wars,',') end
  local text=Locale.Lookup('LOC_KS_CONFIRM_TARGET',args.Radius)
  if not legal then
    text=Locale.Lookup('LOC_KS_WAR_BLOCKED')
  elseif #wars>0 then
    local names={}
    for _,id in ipairs(wars) do
      table.insert(names,Locale.Lookup(PlayerConfigurations[id]:GetCivilizationDescription()))
    end
    text=text..'[NEWLINE][NEWLINE]'..Locale.Lookup('LOC_KS_WAR_WARNING',table.concat(names,', '))
  end
  dialog:AddText(text)
  dialog:AddCancelButton(Locale.Lookup('LOC_KS_RETARGET'),function()
    if confirmation==args then confirmation=nil end
  end)
  if not legal then dialog:Open();return end
  dialog:AddConfirmButton(Locale.Lookup(#wars>0 and 'LOC_KS_WAR_FIRE' or 'LOC_KS_FIRE'),function()
    if confirmation~=args or owner~=Game.GetLocalPlayer() then return end
    local c=UI.GetHeadSelectedCity()
    if not c or c:GetOwner()~=owner or c:GetID()~=args.CityID then update();return end
    cancel()
    startEffect(args)
  end)
  dialog:Open()
end
local function input(msg)
  if not selected or confirmation then return false end
  local event=msg:GetMessageType()
  -- Do not pass a right-click through to WorldInput (which deselects the city).
  if event==MouseEvents.RButtonDown or event==MouseEvents.RButtonUp then return true end
  if event==KeyEvents.KeyUp and msg:GetKey()==Keys.VK_ESCAPE then update();return true end
  if event==MouseEvents.LButtonUp then
    -- The map cursor can still have a valid plot underneath the city action.
    local mx,my=UIManager:GetMousePos()
    local x,y=Controls.Cast:GetScreenOffset()
    if mx>=x and mx<x+Controls.Cast:GetSizeX() and my>=y and my<y+Controls.Cast:GetSizeY() then
      return false
    end
    local i=UI.GetCursorPlotID()
    if targets[i] then
      confirmTarget(Map.GetPlotByIndex(i))
      return true
    end
  end
  return false
end
-- Gathering Storm adds empire-wide stockpile bonuses to every strategic
-- resource. Only the Mana line has a spell-specific limit, even under [+].
local function refreshManaTooltip()
  local id=Game.GetLocalPlayer()
  if id<0 or F.role(id)~='MEGUMIN' then return end
  local stack=ContextPtr:LookUpControl('/InGame/TopPanel/ResourceStack')
  if not stack then return end
  local name=Locale.Lookup(GameInfo.Resources.RESOURCE_KS_MANA.Name)
  for _,row in pairs(stack:GetChildren()) do
    for _,label in pairs(row:GetChildren()) do
      local tip=label:GetToolTipString()
      local _,last=string.find(tip or '',name,1,true)
      if last then
        local tail=tip:sub(last+1)
        local fixed=tail:gsub('^([^%d]*%d+/)%d+',function(prefix) return prefix..'1' end,1)
        if fixed~=tail then label:SetToolTipString(tip:sub(1,last)..fixed) end
      end
    end
  end
end
-- UnitPanel selects the generic Prophet portrait by unit type. Limit the override to Cecily.
local function refreshCecily()
  local unit=UI.GetHeadSelectedUnit and UI.GetHeadSelectedUnit()
  local info=GameInfo.GreatPersonIndividuals and GameInfo.GreatPersonIndividuals.GREAT_PERSON_INDIVIDUAL_CECILY
  if not unit or not info or not unit.GetGreatPerson then return end
  local person=unit:GetGreatPerson()
  if not person or person:GetIndividual()~=info.Index then return end
  local icon=ContextPtr:LookUpControl('/InGame/UnitPanel/UnitIcon')
  if icon then icon:TrySetIcon('ICON_KS_CECILY_PORTRAIT') end
end
local function init()
  if ExposedMembers then
    ExposedMembers.KS_Float = function(msg, x, y)
      if Game and Game.AddWorldViewText then
        pcall(Game.AddWorldViewText, 0, msg, x, y, 0)
      end
    end
  end
  Controls.Cast:RegisterCallback(Mouse.eLClick, aim)
  ContextPtr:SetInputHandler(input, true)
  Events.LoadScreenClose.Add(function() update(); refreshManaTooltip() end)
  Events.PlayerResourceChanged.Add(refreshManaTooltip)
  Events.LocalPlayerChanged.Add(function() stopEffect();update() end)
  Events.UnitSelectionChanged.Add(function()
    if ContextPtr.QueueCall then ContextPtr:QueueCall(refreshCecily) else refreshCecily() end
  end)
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
  Events.LocalPlayerTurnEnd.Add(function() stopEffect();cancel() end)
  Events.GameCoreEventPublishComplete.Add(function()
    refreshManaTooltip()
    refreshCecily()
    if not selected then update() end
  end)
  print('[KonoSuba] targeting UI initialized')
  update()
end
init()
