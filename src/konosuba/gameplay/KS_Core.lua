include("KS_Rules")
local F=KS
function F.safe(tag,fn,...)
  local ok,msg=pcall(fn,...)
  if not ok then print("[KonoSuba] "..tag.." "..tostring(msg)) end
  return ok
end
function F.on(evt,tag,fn)
  if evt then evt.Add(function(...) F.safe(tag,fn,...) end) else print("[KonoSuba] missing "..tag) end
end
function F.district(c,k)
  return c:GetDistricts():HasDistrict(GameInfo.Districts['DISTRICT_'..k].Index)
end
function F.center(c) return CityManager.GetDistrictAt(c:GetX(),c:GetY()) end
function F.give(p,k,n)
  if k=='GOLD' then p:GetTreasury():ChangeGoldBalance(n)
  elseif k=='FAITH' then p:GetReligion():ChangeFaithBalance(n)
  elseif k=='FAVOR' then p:ChangeFavor(n)
  elseif k=='CULTURE' and p.GetCulture and p:GetCulture().ChangeCurrentCulturalProgress then
    p:GetCulture():ChangeCurrentCulturalProgress(n)
  elseif k=='SCIENCE' and p.GetTechs and p:GetTechs().ChangeCurrentResearchProgress then
    p:GetTechs():ChangeCurrentResearchProgress(n)
  elseif p.GrantYield then
    p:GrantYield(GameInfo.Yields['YIELD_'..k].Index,n)
  end
end
function F.float(msg,x,y)
  if not x or not y then return end
  if ExposedMembers and ExposedMembers.KS_Float then
    pcall(ExposedMembers.KS_Float,msg,x,y)
  elseif Game and Game.AddWorldViewText then
    pcall(function() Game.AddWorldViewText(0,msg,x,y,0) end)
  end
end
function F.notice(p,msg,logMessage)
  print('[KonoSuba] '..logMessage)
  if NotificationManager and NotificationTypes and NotificationTypes.USER_DEFINED_1 then
    pcall(function() NotificationManager.SendNotification(p:GetID(),NotificationTypes.USER_DEFINED_1,msg,'KonoSuba') end)
  end
end
function F.toggle(c,key,on)
  local id=GameInfo.Buildings['BUILDING_KS_'..key].Index
  local bs=c:GetBuildings()
  if on and not bs:HasBuilding(id) then c:GetBuildQueue():CreateBuilding(id)
  elseif not on and bs:HasBuilding(id) then bs:RemoveBuilding(id) end
end
local timers={{'CITY_EXHAUSTED_TURNS','EXHAUST'},{'CITY_PURIFICATION_DEBUFF','PURIFY'},{'CITY_BANQUET_BUFF','BANQUET'},{'KS_CHARITY','CHARITY'},{'KS_AXIS_NUISANCE','AXIS_NUISANCE'}}
function F.buff(c,key,n)
  for _,v in ipairs(timers) do if v[2]==key then c:SetProperty(v[1],F.turns(n)); F.toggle(c,key,true); return end end
end
local pool={'RELIC_AXIS_SOAP','RELIC_CHUNCHUNMARU','RELIC_MEGUMIN_EYEPATCH','RELIC_CHRIS_PANTIES','RELIC_WIZ_JUNK','RELIC_VANIR_MASK'}
-- City buildings follow the city. Rebuild derived ownership after conquest or trade.
function F.syncRelics(p)
  local owned={}
  for _,c in p:GetCities():Members() do
    local items={}
    for _,key in ipairs(pool) do
      if c:GetBuildings():HasBuilding(GameInfo.Buildings['BUILDING_KS_'..key].Index) then
        table.insert(items,key..',')
        owned[key]=true
      end
    end
    c:SetProperty('KS_SLOTS',#items)
    c:SetProperty('KS_RELICS',table.concat(items))
  end
  local keys={}
  for _,key in ipairs(pool) do
    if owned[key] then
      table.insert(keys,key..',')
      p:SetProperty('KS_PENDING_'..key,false)
    end
  end
  local names=table.concat(keys)
  p:SetProperty('AXEL_OWNED_RELICS',names)
  return owned,names
end
-- A single reservation per relic. Directed rewards (true) precede dig bonuses.
local function placeRelic(p,key)
  local owned,names=F.syncRelics(p)
  if owned[key] then return false end
  for _,c in p:GetCities():Members() do
    local slots=(F.district(c,'ADVENTURERS_GUILD') and 1 or 0)+(F.district(c,'AXIS_CHURCH') and 1 or 0)
    if F.prop(c,'KS_SLOTS')<slots then
      F.toggle(c,key,true)
      c:SetProperty('KS_SLOTS',F.prop(c,'KS_SLOTS')+1)
      local items=c:GetProperty('KS_RELICS')
      c:SetProperty('KS_RELICS',(type(items)=='string' and items or '')..key..',')
      p:SetProperty('AXEL_OWNED_RELICS',names..key..',')
      local dig=p:GetProperty('KS_PENDING_'..key)=='dig'
      p:SetProperty('KS_PENDING_'..key,false)
      local name=Locale.Lookup('LOC_KS_'..key)
      F.notice(p,dig and Locale.Lookup('LOC_KS_DIG_FOUND',name) or name,
        (dig and 'Archaeology relic collected: ' or 'Relic collected: ')..key)
      return true
    end
  end
  return false
end

function F.relic(p,key)
  p:SetProperty('KS_PENDING_'..key,true)
  return placeRelic(p,key)
end

function F.flushRelics(p)
  for _,priority in ipairs({true,'dig'}) do
    for _,key in ipairs(pool) do
      if p:GetProperty('KS_PENDING_'..key)==priority then F.safe('pending',placeRelic,p,key) end
    end
  end
end

-- The event carries a work instance, not a GameInfo.GreatWorks type index.
local function artifactCreated(id,creator,x,y,building,work)
  if not F.role(id) or type(work)~='number' or work<0 then return end
  local p=Players[id]
  local stamp='KS_DIG_WORK_'..work
  if not p or p:GetProperty(stamp) then return end
  local city=CityManager.GetCityAt(x,y)
  if not city or city:GetOwner()~=id then return end
  local buildings=city:GetBuildings()
  local info
  if buildings.GetGreatWorkTypeFromIndex then
    local kind=buildings:GetGreatWorkTypeFromIndex(work)
    info=kind and GameInfo.GreatWorks[kind]
  end
  if info then
    if info.GreatWorkObjectType~='GREATWORKOBJECT_ARTIFACT' then return end
  else
    -- Some gameplay contexts only expose the destination. The stock archaeology
    -- museum accepts artifacts exclusively.
    local museum=GameInfo.Buildings.BUILDING_MUSEUM_ARTIFACT
    if not museum or building~=museum.Index then return end
  end
  p:SetProperty(stamp,true)
  local owned=F.syncRelics(p)
  local candidates={}
  for _,key in ipairs(pool) do
    if not owned[key] and not p:GetProperty('KS_PENDING_'..key) then
      table.insert(candidates,key)
    end
  end
  if #candidates==0 or Game.GetRandNum(100,'KS archaeology chance')>=30 then return end
  local key=candidates[1+Game.GetRandNum(#candidates,'KS archaeology relic')]
  p:SetProperty('KS_PENDING_'..key,'dig')
  F.flushRelics(p)
  if p:GetProperty('KS_PENDING_'..key) then
    F.notice(p,Locale.Lookup('LOC_KS_DIG_PENDING',Locale.Lookup('LOC_KS_'..key)),
      'Archaeology relic pending: '..key)
  end
end
F.on(Events.GreatWorkCreated,'archaeology',artifactCreated)

F.on(Events.DistrictBuildProgressChanged,'first guild',function(id,_,_,_,_,district,_,_,percent,_,pillaged)
  if district~=GameInfo.Districts.DISTRICT_ADVENTURERS_GUILD.Index or percent<100 or pillaged then return end
  local p=Players[id]
  if not p or not F.role(id) or p:GetProperty('KS_GRANTED_RELIC_CHUNCHUNMARU') then return end
  -- Mark before creating the hidden building. Full collections use the normal pending queue.
  p:SetProperty('KS_GRANTED_RELIC_CHUNCHUNMARU',true)
  F.relic(p,'RELIC_CHUNCHUNMARU')
end)
function F.spawn(p,t)
  local c=p:GetCities():GetCapitalCity()
  if c then return UnitManager.InitUnit(p:GetID(),GameInfo.Units[t].Index,c:GetX(),c:GetY()) end
end
function F.military(u)
  local info=GameInfo.Units[u:GetType()]
  return info and ((info.Combat or 0)>0 or (info.RangedCombat or 0)>0 or (info.Bombard or 0)>0)
end
include("KS_Thief")
include("KS_Aqua")
include("KS_Blast")
include("KS_Council")
include("KS_Battles")
local function project(id,cid,index,building,x,y,canceled)
  local role=F.role(id)
  if not role or canceled==true then return end
  local p=Players[id]
  local c=p:GetCities():FindID(cid)
  local def=GameInfo.Projects[index]
  if not c or not def then return end
  local k=def.ProjectType:sub(9)
  if k=='ENHANCE_DISTRICT_COMMERCIAL_HUB' then F.broker(p,c,false)
  elseif role=='AQUA' then F.tideProject(p,c,k)
  elseif role=='MEGUMIN' then
    if k=='MEGUMIN_CHANT' then p:SetProperty('MEGUMIN_EXPLOSION_CD',0); c:SetProperty('MEGUMIN_OVERCHARGE',true); F.mana(p)
    end
  elseif role=='DARKNESS' then
    if k=='DARKNESS_CHARITY' and p:GetTreasury():GetGoldBalance()>=80 then F.give(p,'GOLD',-80); F.buff(c,'CHARITY',10); F.give(p,'FAVOR',40) end
  elseif role=='KAZUMA' then
    if k=='KAZUMA_STEAL_TRAINING' then
      p:SetProperty('KS_COVERT',F.turns(10))
      F.covert(p,true)
      F.spawn(p,'UNIT_SPY')
    end
  end
end
F.on(Events.CityProjectCompleted,'project',project)
local function tick(p,role)
  if p:GetProperty('KS_LAST')==Game.GetCurrentGameTurn() then return end
  p:SetProperty('KS_LAST',Game.GetCurrentGameTurn())
  for _,c in p:GetCities():Members() do
    for _,v in ipairs(timers) do
      if F.prop(c,v[1])>0 and F.dec(c,v[1])==0 then F.toggle(c,v[2],false) end
    end
  end
  F.safe('collections',F.syncRelics,p)
  F.flushRelics(p)
  F.safe(role,({AQUA=F.tide,MEGUMIN=F.flare,DARKNESS=F.shield,KAZUMA=F.coin})[role],p)
  F.safe('council',F.council,p)
end
F.on(Events.TurnBegin,'turn',function()
  for _,p in ipairs(PlayerManager.GetAliveMajors()) do
    local role=F.role(p:GetID())
    if role then F.safe('player',tick,p,role) end
  end
end)
print('[KonoSuba] loaded')
