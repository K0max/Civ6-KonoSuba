local F=KS
local function settle(p,full)
  local gold=p:GetTreasury():GetGoldBalance()
  local left,debt=F.debt(gold,F.prop(p,'AQUA_DEBT_BALANCE'),full)
  if left~=gold then F.give(p,'GOLD',left-gold) end
  p:SetProperty('AQUA_DEBT_BALANCE',debt)
  for _,c in p:GetCities():Members() do F.toggle(c,'DEBT',debt>0) end
  for _,u in p:GetUnits():Members() do
    if F.military(u) then
      local a=u:GetAbility()
      local delta=(debt>0 and 1 or 0)-a:GetAbilityCount('ABILITY_KS_DEBT')
      if delta~=0 then a:ChangeAbilityCount('ABILITY_KS_DEBT',delta) end
    end
  end
end
local function grantCecily(p)
  if p:GetProperty('KS_CECILY_GRANTED') then return end
  local cap=p:GetCities():GetCapitalCity()
  if not cap then return end
  local ok=false
  if Game.GetGreatPeople and GameInfo.GreatPersonIndividuals and GameInfo.GreatPersonIndividuals.GREAT_PERSON_INDIVIDUAL_CECILY then
    local gp=Game.GetGreatPeople()
    local ind=GameInfo.GreatPersonIndividuals.GREAT_PERSON_INDIVIDUAL_CECILY.Index
    local cls=GameInfo.GreatPersonClasses.GREAT_PERSON_CLASS_PROPHET.Index
    local era=GameInfo.Eras and GameInfo.Eras.ERA_ANCIENT and GameInfo.Eras.ERA_ANCIENT.Index or 0
    if gp and gp.CreatePerson then
      ok=pcall(function() gp:CreatePerson(p:GetID(),ind,cls,era,cap:GetX(),cap:GetY()) end)
    end
  end
  if not ok then F.spawn(p,'UNIT_GREAT_PROPHET') end
  p:SetProperty('KS_CECILY_GRANTED',true)
end
function F.tide(p)
  local turn=Game.GetCurrentGameTurn and Game.GetCurrentGameTurn() or -1
  if turn>=0 and p:GetProperty('KS_TIDE_TURN')==turn then return end
  if turn>=0 then p:SetProperty('KS_TIDE_TURN',turn) end
  grantCecily(p)
  local cost=0
  for _,u in p:GetUnits():Members() do
    if F.military(u) and GameInfo.Units[u:GetType()].Domain~='DOMAIN_AIR' then cost=cost+1 end
  end
  F.give(p,'GOLD',-cost)
  settle(p,false)
  local hq=0
  for _,c in p:GetCities():Members() do if F.district(c,'AXIS_CHURCH') then hq=hq+1 end end
  local cap=p:GetCities():GetCapitalCity()
  if cap then
    for i=1,5 do F.toggle(cap,'AXIS_HQ_'..i,i<=hq) end
  end
end
F.on(Events.PlayerTurnActivated,'aqua_turn',function(id)
  if F.role(id)=='AQUA' then F.tide(Players[id]) end
end)
local function clean(c)
  local hit,seen=false,{}
  local function sweep(q)
    if not q or seen[q:GetIndex()] then return end
    seen[q:GetIndex()]=true
    local r=GameInfo.Resources[q:GetResourceType()]
    if r and (r.ResourceType=='RESOURCE_TEA' or r.ResourceType=='RESOURCE_WINE' or r.ResourceType=='RESOURCE_COFFEE') and q:GetOwner()==c:GetOwner() then hit=true end
    if q:GetImprovementType()==GameInfo.Improvements.IMPROVEMENT_BARBARIAN_CAMP.Index then ImprovementBuilder.SetImprovementType(q,-1,-1) end
    if GameInfo.Features.FEATURE_FALLOUT and q:GetFeatureType()==GameInfo.Features.FEATURE_FALLOUT.Index then TerrainBuilder.SetFeatureType(q,-1) end
    for _,u in ipairs(Units.GetUnitsInPlot(q)) do if Players[u:GetOwner()]:IsBarbarian() then F.hurt(u,45) end end
  end
  for _,i in ipairs(Map.GetCityPlots():GetPurchasedPlots(c)) do sweep(Map.GetPlotByIndex(i)) end
  F.each(c:GetX(),c:GetY(),2,sweep)
  if hit then F.buff(c,'PURIFY',5) end
end
function F.tideProject(p,c,k)
  if k=='AXIS_BANQUET' then
    F.give(p,'GOLD',-50); settle(p,false); F.buff(c,'BANQUET',5)
  elseif k=='AXIS_PURIFICATION' then clean(c)
  elseif k=='AXIS_PROSELYTIZE' then
    F.give(p,'GOLD',100); settle(p,true); F.safe('soap',F.relic,p,'RELIC_AXIS_SOAP')
    local cap=p:GetCities():GetCapitalCity()
    if cap then F.buff(cap,'AXIS_NUISANCE',20) end
    local religion=GameInfo.Religions.RELIGION_AXIS_CHURCH.Index
    local hasAxis=(p.GetReligion and p:GetReligion():GetReligionTypeCreated()==religion)
      or (c.GetReligion and c:GetReligion():GetMajorityReligion()==religion)
    if hasAxis then
      F.each(c:GetX(),c:GetY(),8,function(q)
        local other=CityManager.GetCityAt(q:GetX(),q:GetY())
        if other then other:GetReligion():AddReligiousPressure(p:GetID(),religion,400) end
      end)
    end
  end
end
