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
  local gp=Game.GetGreatPeople()
  local ind=GameInfo.GreatPersonIndividuals.GREAT_PERSON_INDIVIDUAL_CECILY
  if not gp or not ind then return end
  -- Same four arguments as the stock map tuner's great person placement.
  local created=gp:CreatePerson(p:GetID(),ind.Index,cap:GetX(),cap:GetY())
  if created~=false then p:SetProperty('KS_CECILY_GRANTED',true) end
end
F.on(Events.CityInitialized,'cecily_start',function(id)
  if F.role(id)=='AQUA' then grantCecily(Players[id]) end
end)
function F.tide(p)
  local turn=Game.GetCurrentGameTurn and Game.GetCurrentGameTurn() or -1
  if turn>=0 and p:GetProperty('KS_TIDE_TURN')==turn then return end
  if turn>=0 then p:SetProperty('KS_TIDE_TURN',turn) end
  if F.role(p:GetID())=='AQUA' then F.safe('cecily',grantCecily,p) end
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
local function barbarian(id)
  local cfg=PlayerConfigurations[id]
  if cfg and cfg:GetCivilizationTypeName()=='CIVILIZATION_BARBARIAN' then return true end
  local player=Players[id]
  return player and player.IsBarbarian and player:IsBarbarian()
end
local function clean(c)
  local zone,plots,seen,targets={},{},{},{}
  local function add(q)
    if zone[q:GetIndex()] then return end
    zone[q:GetIndex()]=true
    plots[#plots+1]=q
  end
  F.each(c:GetX(),c:GetY(),5,add)
  local function collect(u)
    if not barbarian(u:GetOwner()) then return end
    local key=u:GetOwner()..':'..u:GetID()
    if seen[key] then return end
    seen[key]=true
    targets[#targets+1]=u
  end
  for _,player in ipairs(PlayerManager.GetAlive()) do
    if barbarian(player:GetID()) then
      for _,u in player:GetUnits():Members() do
        local q=Map.GetPlot(u:GetX(),u:GetY())
        if q and zone[q:GetIndex()] then collect(u) end
      end
    end
  end
  for _,q in ipairs(plots) do
    for _,u in pairs(Units.GetUnitsInPlot(q)) do collect(u) end
  end
  table.sort(targets,function(a,b) return a:GetID()<b:GetID() end)
  local count=0
  for _,u in ipairs(targets) do
    if F.safe('purification_damage',F.hurt,u,80) then count=count+1 end
  end
  print('[KonoSuba] Purification targets hit: '..count)
  for _,q in ipairs(plots) do
    if q:GetImprovementType()==GameInfo.Improvements.IMPROVEMENT_BARBARIAN_CAMP.Index then ImprovementBuilder.SetImprovementType(q,-1,-1) end
  end
  -- Fallout and resource effects retain their original coverage.
  local hit=false
  local fallout=Game.GetFalloutManager and Game.GetFalloutManager()
  local function purify(q)
    local r=GameInfo.Resources[q:GetResourceType()]
    if r and (r.ResourceType=='RESOURCE_TEA' or r.ResourceType=='RESOURCE_WINE' or r.ResourceType=='RESOURCE_COFFEE') and q:GetOwner()==c:GetOwner() then hit=true end
    if fallout and fallout:HasFallout(q:GetIndex()) then fallout:RemoveFallout(q:GetIndex()) end
  end
  F.each(c:GetX(),c:GetY(),2,purify)
  for _,q in ipairs(c:GetOwnedPlots()) do
    if F.distance(c,q)>2 then purify(q) end
  end
  if hit then F.buff(c,'PURIFY',5) end
end

-- Keep combat pillage intact. Only undo new structural damage within this event.
local protected={}
local function snapshot(c,records)
  if not F.district(c,'AXIS_CHURCH') then return end
  local hq=GameInfo.Districts.DISTRICT_AXIS_CHURCH.Index
  for _,q in ipairs(c:GetOwnedPlots()) do
    if q:GetDistrictType()==hq then
      local idx=q:GetIndex()
      local intact={}
      local buildings=c:GetBuildings()
      for b in GameInfo.Buildings() do
        if (b.PrereqDistrict=='DISTRICT_HOLY_SITE' or b.PrereqDistrict=='DISTRICT_AXIS_CHURCH')
          and buildings:HasBuilding(b.Index) and not buildings:IsPillaged(b.Index) then
          intact[#intact+1]=b.Index
        end
      end
      records[#records+1]={city=c,plot=idx,buildings=intact,intact=not c:GetDistricts():IsPillaged(hq,idx)}
      return
    end
  end
end
F.on(Events.RandomEventStarted,'axis_before_disaster',function(kind,_,x,y,_,id)
  local records={}
  protected[id or kind]=records
  for _,p in ipairs(PlayerManager.GetAliveMajors()) do
    for _,c in p:GetCities():Members() do snapshot(c,records) end
  end
end)
local function restore(record)
  local c=record.city
  local hq=GameInfo.Districts.DISTRICT_AXIS_CHURCH.Index
  local districts=c:GetDistricts()
  if not districts:HasDistrict(hq) then return end
  if record.intact and districts:IsPillaged(hq,record.plot) then
    districts:SetDistrictPillaged(hq,false,record.plot)
  end
  local buildings=c:GetBuildings()
  for _,idx in ipairs(record.buildings) do
    if buildings:HasBuilding(idx) and buildings:IsPillaged(idx) then buildings:SetPillaged(idx,false) end
  end
end
F.on(Events.RandomEventOccurred,'axis_after_disaster',function(kind,_,x,y,_,id)
  local records=protected[id or kind]
  protected[id or kind]=nil
  for _,record in ipairs(records or {}) do F.safe('axis_restore',restore,record) end
end)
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
