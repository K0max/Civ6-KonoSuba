local F=KS
local function governed(p,k,i)
  local key='KS_GOVERNOR_'..k..'_'..i
  for _,city in p:GetCities():Members() do
    if F.prop(city,key)>0 then return city end
  end
end
-- Resolve all sources together so overlapping auras cannot stack or cancel each other.
function F.irisPressure()
  local majors,sources={},{}
  for _,p in ipairs(PlayerManager.GetAliveMajors()) do
    local id=p:GetID()
    majors[id]=true
    if F.role(id) then sources[id]=governed(p,'IRIS',5) end
  end
  -- Check former targets too, including cities returned to a city-state.
  for _,p in ipairs(PlayerManager.GetAlive()) do
    local id=p:GetID()
    for _,city in p:GetCities():Members() do
      local affected=false
      if majors[id] then
        for owner,source in pairs(sources) do
          if owner~=id and F.distance(source,city)<=6 then affected=true; break end
        end
      end
      F.toggle(city,'IRIS_PRESSURE',affected)
    end
  end
end
F.on(Events.TurnBegin,'iris_pressure',F.irisPressure)
local function grantRandomBoost(p)
  if p.GetTechs then
    local techs=p:GetTechs()
    local cand={}
    for t in GameInfo.Technologies() do
      if not techs:HasTech(t.Index) and techs.HasBoostBeenTriggered and not techs:HasBoostBeenTriggered(t.Index) then
        table.insert(cand,t.Index)
      end
    end
    if #cand>0 and techs.TriggerBoost then
      pcall(function() techs:TriggerBoost(cand[1+Game.GetRandNum(#cand,'KonoSuba vanir boost')],1) end)
      return
    end
  end
  if p.GetCulture then
    local cul=p:GetCulture()
    local cand={}
    for t in GameInfo.Civics() do
      if not cul:HasCivic(t.Index) and cul.HasBoostBeenTriggered and not cul:HasBoostBeenTriggered(t.Index) then
        table.insert(cand,t.Index)
      end
    end
    if #cand>0 and cul.TriggerBoost then
      pcall(function() cul:TriggerBoost(cand[1+Game.GetRandNum(#cand,'KonoSuba vanir civic')],1) end)
    end
  end
end
function F.broker(p,c,wonder)
  local shop=governed(p,'VANIR',5)
  if shop and shop:GetID()==c:GetID() then
    F.give(p,'GOLD',wonder and 200 or 50)
    p:GetGreatPeoplePoints():ChangePointsTotal(GameInfo.GreatPersonClasses.GREAT_PERSON_CLASS_MERCHANT.Index,wonder and 15 or 5)
    if wonder then F.safe('vanir_boost',grantRandomBoost,p) end
  end
end
F.on(Events.CityProductionCompleted,'building',function(id,cid,order,index,canceled)
  if order~=1 or canceled==true or canceled==1 then return end
  local role=F.role(id)
  local b=GameInfo.Buildings[index]
  if not role or not b then return end
  local c=Players[id]:GetCities():FindID(cid)
  if not c then return end
  local wonder=b.IsWonder==true or b.IsWonder==1
  local t=b.BuildingType
  if role=='MEGUMIN' and t=='BUILDING_EXPLOSION_CIRCLE' then F.arrayBuilt(Players[id]) end
  if wonder then F.broker(Players[id],c,true) end
end)
local function setAbility(u,key,on)
  local a=u:GetAbility()
  if not a then return end
  local delta=(on and 1 or 0)-a:GetAbilityCount(key)
  if delta~=0 then a:ChangeAbilityCount(key,delta) end
end
local function cityPlots(c,expand)
  local zone={}
  if not c or not Map.GetCityPlots then return zone end
  for _,idx in ipairs(Map.GetCityPlots():GetPurchasedPlots(c)) do
    local q=Map.GetPlotByIndex(idx)
    if q then
      zone[idx]=true
      if expand then F.each(q:GetX(),q:GetY(),1,function(adj) zone[adj:GetIndex()]=true end) end
    end
  end
  return zone
end
function F.council(p)
  for _,entry in ipairs({{'WIZ','RELIC_WIZ_JUNK'},{'VANIR','RELIC_VANIR_MASK'}}) do
    local key,item=entry[1],entry[2]
    local flag='KS_GRANTED_'..item
    if not p:GetProperty(flag) and governed(p,key,5) then
      F.relic(p,item)
      if (p:GetProperty('AXEL_OWNED_RELICS') or ''):find(item,1,true) or p:GetProperty('KS_PENDING_'..item) then
        p:SetProperty(flag,true)
      end
    end
  end
  -- Wiz base: +1 Culture per non-internal building in Wiz's city
  local wizBase=governed(p,'WIZ',0)
  if wizBase then
    local n=0
    for b in GameInfo.Buildings() do
      if b.InternalOnly~=1 and b.InternalOnly~=true and wizBase:GetBuildings():HasBuilding(b.Index) then n=n+1 end
    end
    if n>0 then F.give(p,'CULTURE',math.min(n,8)) end
  end
  -- Wiz R1 (Ice Barrier: 10 HP + -1 Move) & Luna L2 (Blacklist: -1 Move & -3 Str) & Vanir R2 (-3 Str)
  local frosted,weakened={},{}
  local function sweepHostiles(zone,dmg,frost,weak)
    for idx in pairs(zone) do
      local q=Map.GetPlotByIndex(idx)
      if q then
        for _,u in ipairs(Units.GetUnitsInPlot(q)) do
          local owner=u:GetOwner()
          if owner~=p:GetID() and Players[owner] and (Players[owner]:IsBarbarian() or (p.GetDiplomacy and p:GetDiplomacy():IsAtWarWith(owner))) then
            if dmg>0 then F.hurt(u,dmg) end
            if frost then frosted[u]=true; setAbility(u,'ABILITY_KS_FROST',true) end
            if weak then weakened[u]=true; setAbility(u,'ABILITY_KS_VANIR_DEBUFF',true) end
          end
        end
      end
    end
  end
  local frostCity=governed(p,'WIZ',3)
  if frostCity then sweepHostiles(cityPlots(frostCity,true),10,true,false) end
  local vanirPact=governed(p,'VANIR',4)
  if vanirPact then sweepHostiles(cityPlots(vanirPact,false),0,false,true) end
  local lunaLock=governed(p,'LUNA',2)
  if lunaLock then sweepHostiles(cityPlots(lunaLock,false),0,true,true) end
  if PlayerManager and PlayerManager.GetAlive then
    for _,other in ipairs(PlayerManager.GetAlive()) do
      if other:GetID()~=p:GetID() and other.GetUnits then
        for _,u in other:GetUnits():Members() do
          if not frosted[u] then setAbility(u,'ABILITY_KS_FROST',false) end
          if not weakened[u] then setAbility(u,'ABILITY_KS_VANIR_DEBUFF',false) end
        end
      end
    end
  end
  -- Wiz R2: +10 defense HP to city even under siege, +10 HP to friendly units within 1 tile
  local undying=governed(p,'WIZ',4)
  if undying then
    local d=F.center(undying)
    if d and d.GetDamage and d.SetDamage and DefenseTypes then
      for _,dt in ipairs({DefenseTypes.DISTRICT_OUTER,DefenseTypes.DISTRICT_GARRISON}) do
        if dt then
          local dmg=d:GetDamage(dt) or 0
          if dmg>0 then d:SetDamage(dt,math.max(0,dmg-10)) end
        end
      end
    end
    for _,u in p:GetUnits():Members() do
      if F.distance(u,undying)<=1 and u.GetDamage and u.ChangeDamage and u:GetDamage()>0 then
        u:ChangeDamage(-math.min(10,u:GetDamage()))
      end
    end
  end
  -- Wiz ultimate (+5 def within 3 tiles), Yunyun ultimate (+7 ranged/siege within 2 tiles), Chris R2 (+1 Move in territory)
  local lichCity=governed(p,'WIZ',5)
  local wizDef=lichCity and F.defending and F.defending(p)
  local lightCity=governed(p,'YUNYUN',5)
  local erisBless=governed(p,'CHRIS',4)
  local erisZone=erisBless and cityPlots(erisBless,false) or nil
  for _,u in p:GetUnits():Members() do
    setAbility(u,'ABILITY_KS_WIZ_AURA',wizDef and F.distance(u,lichCity)<=3)
    local info=GameInfo.Units[u:GetType()]
    local cls=info and info.PromotionClass
    setAbility(u,'ABILITY_KS_LIGHT_MAGIC',lightCity and (cls=='PROMOTION_CLASS_RANGED' or cls=='PROMOTION_CLASS_SIEGE') and F.distance(u,lightCity)<=2)
    local q=erisZone and Map.GetPlot(u:GetX(),u:GetY())
    setAbility(u,'ABILITY_KS_ERIS_SPEED',q~=nil and erisZone[q:GetIndex()]==true)
  end
  -- Vanir base (+1 Diplo Vis), Chris L2 (+1 Spy Cap), Iris ultimate (+5% Culture other cities), Luna base/ultimate
  local vanirBase=governed(p,'VANIR',0)
  local chrisCap=governed(p,'CHRIS',2)
  local irisIdol=governed(p,'IRIS',5)
  local lunaBase=governed(p,'LUNA',0)
  local lunaWork=governed(p,'LUNA',4)
  local lunaUlt=governed(p,'LUNA',5)
  local soloCity=governed(p,'YUNYUN',1)
  local erisCity=governed(p,'CHRIS',3)
  local erisRel=GameInfo.Religions and GameInfo.Religions.RELIGION_ERIS_CHURCH and GameInfo.Religions.RELIGION_ERIS_CHURCH.Index
  for _,c in p:GetCities():Members() do
    local cid=c:GetID()
    F.toggle(c,'VANIR_VIS',vanirBase~=nil and cid==vanirBase:GetID())
    F.toggle(c,'CHRIS_SPY_CAP',chrisCap~=nil and cid==chrisCap:GetID())
    F.toggle(c,'IRIS_IDOL',irisIdol~=nil and cid~=irisIdol:GetID())
    F.toggle(c,'LUNA_GUILD',lunaBase~=nil and cid==lunaBase:GetID() and F.district(c,'ADVENTURERS_GUILD'))
    F.toggle(c,'LUNA_EMPIRE',lunaUlt~=nil and F.district(c,'ADVENTURERS_GUILD'))
    local ww=false
    if lunaWork and cid==lunaWork:GetID() and c.GetGrowth then
      ww=(c:GetGrowth():GetAmenitiesLostFromWarWeariness() or 0)<0
    end
    F.toggle(c,'LUNA_NO_WW',ww)
    local neg=false
    if soloCity and cid==soloCity:GetID() and c.GetGrowth then
      local g=c:GetGrowth()
      neg=g:GetAmenities()<g:GetAmenitiesNeeded()
    end
    F.toggle(c,'YUNYUN_SOLO',neg)
    local active=erisCity and cid==erisCity:GetID() and erisRel and c.GetReligion and c:GetReligion():GetMajorityReligion()==erisRel
    F.toggle(c,'ERIS_DEVOTION',active)
  end
  -- Luna ultimate: +1 Diplomatic Favor per turn
  if lunaUlt then F.give(p,'FAVOR',1) end
  -- Luna R1: +2 Gold & +2 Culture per surplus Amenity
  local lunaDesk=governed(p,'LUNA',3)
  if lunaDesk and lunaDesk.GetGrowth then
    local g=lunaDesk:GetGrowth()
    local surplus=math.max(0,g:GetAmenities()-g:GetAmenitiesNeeded())
    if surplus>0 then F.give(p,'GOLD',2*surplus); F.give(p,'CULTURE',2*surplus) end
  end
  -- Yunyun R2: +2 Science & +2 Faith per Campus/Holy Site/Theater Square
  local compCity=governed(p,'YUNYUN',4)
  if compCity then
    local cnt=0
    for _,dk in ipairs({'CAMPUS','HOLY_SITE','AXIS_CHURCH','THEATER'}) do
      if GameInfo.Districts['DISTRICT_'..dk] and F.district(compCity,dk) then cnt=cnt+1 end
    end
    if cnt>0 then F.give(p,'SCIENCE',2*cnt); F.give(p,'FAITH',2*cnt) end
  end
  -- Vanir R1: cap both Amenity deficits and empire-wide war weariness
  local market=governed(p,'VANIR',3)
  if market then
    local g=market:GetGrowth()
    local shortage=math.max(0,g:GetAmenitiesNeeded()-g:GetAmenities())
    local war=0
    for _,c in p:GetCities():Members() do war=war+math.abs(c:GetGrowth():GetAmenitiesLostFromWarWeariness()) end
    shortage=math.min(3,shortage)
    F.give(p,'GOLD',6*shortage+2*math.min(5,war))
    F.give(p,'CULTURE',2*shortage)
  end
  local sage=governed(p,'YUNYUN',3)
  local envoy=governed(p,'IRIS',2)
  local friends,allies=0,0
  if sage or envoy then
    for _,other in ipairs(PlayerManager.GetAliveMajors()) do
      if other:GetID()~=p:GetID() then
        local st=GameInfo.DiplomaticStates[p:GetDiplomaticAI():GetDiplomaticStateIndex(other:GetID())]
        if st and st.StateType=='DIPLO_STATE_ALLIED' then allies=allies+1;friends=friends+1
        elseif st and st.StateType=='DIPLO_STATE_DECLARED_FRIEND' then friends=friends+1 end
      end
    end
  end
  for _,c in p:GetCities():Members() do
    local n=(sage and c:GetID()==sage:GetID()) and math.min(5,friends) or 0
    local old=F.prop(c,'KS_FRIEND')
    if old~=n then
      if old>0 then F.toggle(c,'FRIEND'..old,false) end
      if n>0 then F.toggle(c,'FRIEND'..n,true) end
      c:SetProperty('KS_FRIEND',n)
    end
  end
  if envoy then
    for _,minor in ipairs(PlayerManager.GetAliveMinors()) do if minor:GetInfluence():GetSuzerain()==p:GetID() then allies=allies+1 end end
    local reward=2*math.min(5,allies)
    F.give(p,'SCIENCE',reward);F.give(p,'CULTURE',reward);F.give(p,'GOLD',reward)
  end
  -- Relic Wiz's Magical Junk: -20% building maintenance in the city holding it (refunded as Gold)
  local wizJunk=GameInfo.Buildings.BUILDING_KS_RELIC_WIZ_JUNK and GameInfo.Buildings.BUILDING_KS_RELIC_WIZ_JUNK.Index
  if wizJunk then
    for _,c in p:GetCities():Members() do
      if c:GetBuildings():HasBuilding(wizJunk) then
        local maint=0
        for b in GameInfo.Buildings() do
          if b.Maintenance and b.Maintenance>0 and c:GetBuildings():HasBuilding(b.Index) then
            maint=maint+b.Maintenance
          end
        end
        if maint>0 then F.give(p,'GOLD',math.floor(maint*0.2+0.5)) end
      end
    end
  end
end
F.on(Events.SpyMissionCompleted,'panties',function(id,missionId)
  if not F.role(id) then return end
  local p=Players[id]
  if governed(p,'CHRIS',2) then F.give(p,'GOLD',100); F.give(p,'CULTURE',30) end
  if F.role(id)~='KAZUMA' or p:GetProperty('KS_GRANTED_RELIC_CHRIS_PANTIES') then return end
  local dip=p.GetDiplomacy and p:GetDiplomacy()
  local missions=dip and dip.GetRecentMissions and dip:GetRecentMissions(id,5,0)
  local ok=false
  if type(missions)=='table' then
    for _,m in ipairs(missions) do
      local op=m.Operation and GameInfo.UnitOperations[m.Operation]
      local t=op and op.OperationType
      local won=(m.InitialResult==0 or m.InitialResult==1 or m.Success==true)
      if won and (t=='UNITOPERATION_SPY_GREAT_WORK_HEIST' or t=='UNITOPERATION_SPY_SIPHON_FUNDS') then
        ok=true; break
      end
    end
  else
    ok=true
  end
  if ok then
    p:SetProperty('KS_GRANTED_RELIC_CHRIS_PANTIES',true)
    F.relic(p,'RELIC_CHRIS_PANTIES')
  end
end)
F.on(Events.GoodyHutReward,'village',function(id,x,y)
  local role=F.role(id)
  if not role then return end
  local p=Players[id]
  if role=='KAZUMA' then
    F.give(p,'GOLD',50)
    F.float(Locale.Lookup('LOC_KS_GOODY_GOLD'),x,y)
  end
  local thief=GameInfo.Units.UNIT_AXEL_THIEF and GameInfo.Units.UNIT_AXEL_THIEF.Index
  if thief and x and y then
    for _,u in p:GetUnits():Members() do
      if u:GetType()==thief and Map.GetPlotDistance(u:GetX(),u:GetY(),x,y)<=1 then
        F.give(p,'GOLD',25)
        F.float(Locale.Lookup('LOC_KS_THIEF_GOODY'),x,y)
        break
      end
    end
  end
end)
function F.covert(p,active)
  for _,c in p:GetCities():Members() do F.toggle(c,'COVERT',active and c:IsCapital()) end
end
function F.coin(p)
  F.covert(p,F.dec(p,'KS_COVERT')>0)
  local war=F.dec(p,'KS_WAR')>0
  for _,u in p:GetUnits():Members() do if F.military(u) and u:GetDamage()>0 then u:ChangeDamage(-math.min(5,u:GetDamage())) end end
  local mansion=GameInfo.Buildings.BUILDING_KAZUMA_MANSION and GameInfo.Buildings.BUILDING_KAZUMA_MANSION.Index
  for _,c in p:GetCities():Members() do
    F.toggle(c,'CAP',c:IsCapital())
    F.toggle(c,'WAR',war)
    F.toggle(c,'MANSION_CAP',c:IsCapital() and mansion~=nil and c:GetBuildings():HasBuilding(mansion))
  end
  if Game.GetRandNum(100,'KonoSuba kazuma luck')<5 then
    local cap=p:GetCities():GetCapitalCity()
    local roll=Game.GetRandNum(3,'KonoSuba luck kind')
    if roll==0 then
      local bonus=50+Game.GetRandNum(101,'KonoSuba luck gold')
      F.give(p,'GOLD',bonus)
      if cap then F.float(Locale.Lookup('LOC_KS_LUCK_GOLD',bonus),cap:GetX(),cap:GetY()) end
    else
      F.safe('kazuma_luck_boost',grantRandomBoost,p)
      if cap then F.float(Locale.Lookup('LOC_KS_LUCK_BOOST'),cap:GetX(),cap:GetY()) end
    end
  end
end
