-- Exercise the shipped event handlers, using a small substitute for the game engine.
local state={}
local function obj(t)
  function t:GetProperty(k) return self[k] end
  function t:SetProperty(k,v) self[k]=v end
  function t:GetID() return 0 end
  function t:GetX() return self.x or 0 end
  function t:GetY() return self.y or 0 end
  return t
end
local function list(items)
  function items:Members() return ipairs(self) end
  function items:FindID(i) return self[i+1] end
  function items:GetCapitalCity() return self[1] end
  return items
end
local p=obj{balance=0}
local c=obj{}
local cities=list{c}
local units=list{}
function p:GetUnits() return units end
function p:GetCities() return cities end
function p:GetTreasury() return self end
function p:GetGoldBalance() return self.balance end
function p:ChangeGoldBalance(n) self.balance=self.balance+n end
function p:GrantYield(k,n) self[k]=(self[k] or 0)+n end
function p:ChangeFavor(n) self.favor=(self.favor or 0)+n end
function c:GetBuildings() return self end
function c:GetBuildQueue() return self end
function c:HasBuilding(k) return state[k] end
function c:IsPillaged() return false end
function c:CreateBuilding(k) state[k]=true end
function c:RemoveBuilding(k) state[k]=nil end
function c:GetDistricts() return self end
function c:HasDistrict(k) return state[k] end
function c:GetOwner() return 0 end
local function registry()
  return setmetatable({},{__index=function(_,k) return {Index=k} end,__call=function() return ipairs({}) end})
end
GameInfo={Resources=registry(),GameSpeeds={{CostMultiplier=100}},Units=registry(),Buildings=registry(),Districts=registry(),Technologies=registry(),Civics=registry(),Yields=registry(),Projects={}}
local promotions={{Index=1,Level=2,UnitPromotionType='B'},{Index=2,Level=1,UnitPromotionType='A'}}
GameInfo.UnitPromotions=setmetatable({A=promotions[2],B=promotions[1]},{__call=function() local i=0; return function() i=i+1; return promotions[i] end end})
GameInfo.Units.UNIT_CHOMUSUKE={Index='UNIT_CHOMUSUKE',BaseSightRange=3}
GameInfo.Terrains={[0]={SightModifier=0,SightThroughModifier=0},[1]={SightModifier=2,SightThroughModifier=2}}
GameInfo.Features={}
GameConfiguration={GetGameSpeedType=function() return 1 end}
Game={GetRandNum=function() return 0 end}
Players={[0]=p}
PlayerManager={GetAlive=function() return {} end,GetAliveMajors=function() return {p} end,GetAliveMinors=function() return {} end}
local role='AQUA'
PlayerConfigurations={[0]={GetCivilizationTypeName=function() return 'CIVILIZATION_AXEL' end,GetLeaderTypeName=function() return 'LEADER_'..role end}}
PlayersVisibility={[0]={IsVisible=function() return true end}}
local stock=0
function p:GetResources() return self end
function p:GetResourceAmount(i) assert(i=='RESOURCE_KS_MANA'); return stock end
function p:ChangeResourceAmount(i,n) stock=self:GetResourceAmount(i)+n end
local callbacks={}
Events=setmetatable({},{__index=function(_,k) return {Add=function(fn) local prev=callbacks[k]; callbacks[k]=function(...) if prev then prev(...) end; fn(...) end end} end})
GameEvents=Events
Locale={Lookup=function(k) return k end}
local mountain
local function plot(x,y) return obj{GetResourceType=function() return -1 end,GetTerrainType=function() return x==mountain and y==0 and 1 or 0 end,GetFeatureType=function() return -1 end,x=x,y=y,GetOwner=function() return -1 end,GetIndex=function()return x*100+y end,GetImprovementType=function() return -1 end} end
Map={GetPlot=plot,GetPlotDistance=function(x,y,a,b) return math.max(math.abs(x-a),math.abs(y-b),math.abs(x-a+y-b)) end}
function Map.GetAdjacentPlot(x,y,dir)
  local d=({{1,0},{1,-1},{0,-1},{-1,0},{-1,1},{0,1}})[dir+1]
  return plot(x+d[1],y+d[2])
end
function Map.GetPlotXYWithRangeCheck(x,y,i,j,r) if Map.GetPlotDistance(0,0,i,j)<=r then return plot(x+i,y+j) end end
Units={GetUnitsInPlot=function() return {} end}
CityManager={GetCityAt=function() return nil end,GetDistrictAt=function() return nil end}
UnitManager={InitUnit=function(_,_,x,y)
  units[1]=obj{x=x or 0,y=y or 0,damage=0,ab={},GetType=function() return 'UNIT_CHOMUSUKE' end,GetDamage=function(self) return self.damage end,SetDamage=function(self,n) self.damage=n end,ChangeDamage=function(self,n) self.damage=self.damage+n end,GetAbility=function(self) return self end,GetAbilityCount=function(self,k) return self.ab[k] or 0 end,ChangeAbilityCount=function(self,k,d) self.ab[k]=(self.ab[k] or 0)+d end}
  local xp={points=0}
  function xp:HasPromotion(i) return self[i] end
  function xp:SetPromotion(i) assert(not self[i]); self[i]=true end
  function xp:GetExperiencePoints() return self.points end
  function xp:ChangeExperience(n) self.points=self.points+n end
  units[1].GetExperience=function() return xp end
  return units[1]
end}
include('KS_Core')
KS.safe=function(_,fn,...) fn(...);return true end
assert(KS.turns(10)==10)
GameInfo.GameSpeeds[1].CostMultiplier=150
assert(KS.turns(10)==15 and KS.turns(5)==8)
GameInfo.GameSpeeds[1].CostMultiplier=100
local rings={[0]=0,0,0}
KS.each(0,0,2,function(_,d) rings[d]=rings[d]+1 end)
assert(rings[0]==1 and rings[1]==6 and rings[2]==12)
assert(KS.damage(0)==100 and KS.damage(1)==80 and KS.damage(2)==50 and KS.damage(3)==30)
assert(KS.range(p,c)==12 and KS.radius(c)==2)
do
  local oldAlive,oldUnits,oldKill=PlayerManager.GetAlive,Units.GetUnitsInPlot,UnitManager.Kill
  local hq=plot(4,0)
  function hq:GetDistrictType() return 'DISTRICT_AXIS_CHURCH' end
  function c:GetOwnedPlots() return {hq,plot(1,0),plot(6,0)} end
  local function unit(id,owner,x,damage)
    local u=obj{x=x,damage=damage}
    function u:GetID() return id end
    function u:GetOwner() return owner end
    function u:GetDamage() return self.damage end
    function u:ChangeDamage(n) self.damage=self.damage+n end
    return u
  end
  local near,far,outside,friend=unit(1,63,1,0),unit(2,63,5,20),unit(3,63,6,0),unit(4,0,1,0)
  PlayerConfigurations[63]={GetCivilizationTypeName=function() return 'CIVILIZATION_BARBARIAN' end}
  PlayerManager.GetAlive=function() return {p,{GetID=function() return 63 end,GetUnits=function() return list{near,far,outside} end}} end
  Units.GetUnitsInPlot=function(q) return q:GetIndex()==100 and {near,friend} or {} end
  UnitManager.Kill=function(u) u.dead=true end
  GameInfo.Improvements=registry()
  local oldPlot,oldBuilder=Map.GetPlotXYWithRangeCheck,ImprovementBuilder
  local cleared={}
  Map.GetPlotXYWithRangeCheck=function(...)
    local q=oldPlot(...)
    if q and q:GetY()==0 and q:GetX()>=5 then
      function q:GetImprovementType() return 'IMPROVEMENT_BARBARIAN_CAMP' end
    end
    return q
  end
  ImprovementBuilder={SetImprovementType=function(q,i) assert(i==-1);cleared[q:GetX()]=true end}
  KS.tideProject(p,c,'AXIS_PURIFICATION')
  assert(cleared[5] and not cleared[6])
  Map.GetPlotXYWithRangeCheck,ImprovementBuilder=oldPlot,oldBuilder
  assert(near.damage==80 and far.dead and outside.damage==0 and friend.damage==0)
  PlayerConfigurations[63]=nil
  PlayerManager.GetAlive,Units.GetUnitsInPlot,UnitManager.Kill=oldAlive,oldUnits,oldKill
  local buildings=GameInfo.Buildings
  local defs={{Index=1,PrereqDistrict='DISTRICT_HOLY_SITE'},{Index=2,PrereqDistrict='DISTRICT_AXIS_CHURCH'},{Index=3,PrereqDistrict='DISTRICT_CAMPUS'}}
  GameInfo.Buildings=setmetatable({},{__call=function() local i=0;return function() i=i+1;return defs[i] end end})
  local district='DISTRICT_AXIS_CHURCH'
  state[district],state[1],state[2],state[3]=true,true,true,true
  local damage={[2]=true}
  local oldCheck=c.IsPillaged
  function c:IsPillaged(i) return damage[i] end
  function c:SetDistrictPillaged(i,value,idx) assert(i==district and idx==400);damage[i]=value end
  function c:SetPillaged(i,value) damage[i]=value end
  callbacks.RandomEventStarted(1,1,4,0,0,10)
  damage[district],damage[1],damage[3]=true,true,true
  callbacks.RandomEventOccurred(1,1,4,0,0,10)
  assert(not damage[district] and not damage[1] and damage[2] and damage[3])
  damage[district]=true
  callbacks.RandomEventStarted(1,1,4,0,0,11)
  callbacks.RandomEventOccurred(1,1,4,0,0,11)
  assert(damage[district])
  -- Volcano damage can precede both notifications. Do not rely on HasBuilding after damage.
  callbacks.TurnEnd()
  damage[1],state[1]=true,false
  callbacks.RandomEventStarted(1,1,4,0,0,12)
  callbacks.RandomEventOccurred(1,1,4,0,0,12)
  assert(not damage[1] and damage[2] and damage[3] and damage[district])
  state[1]=true
  damage[1]=true
  role='KAZUMA'
  callbacks.PlayerTurnActivated(0)
  assert(not damage[1] and damage[2] and damage[3] and damage[district])
  role='AQUA'
  state[district],state[1],state[2],state[3]=nil,nil,nil,nil
  c.GetOwnedPlots,c.IsPillaged,c.SetDistrictPillaged,c.SetPillaged=nil,oldCheck,nil,nil
  GameInfo.Buildings=buildings
end
local grants=0
GameInfo.GreatPersonIndividuals={GREAT_PERSON_INDIVIDUAL_CECILY={Index=17}}
function Game.GetGreatPeople() return {CreatePerson=function(_,id,ind,x,y,...)
  assert(id==0 and ind==17 and x==c:GetX() and y==c:GetY() and select('#',...)==0)
  grants=grants+1
end} end
role='KAZUMA';callbacks.CityInitialized(0);assert(grants==0)
role='AQUA';callbacks.CityInitialized(0);assert(grants==1)
p.balance=-90
KS.tide(p)
assert(grants==1)
assert(p.balance==0 and p.AQUA_DEBT_BALANCE==90 and state.BUILDING_KS_DEBT and p.KS_CECILY_GRANTED)
p.balance=60; KS.tide(p); assert(p.balance==30 and p.AQUA_DEBT_BALANCE==60)
GameInfo.Religions={RELIGION_AXIS_CHURCH={Index=1},RELIGION_ERIS_CHURCH={Index=7}}
function p:GetReligion() return {GetReligionTypeCreated=function() return 1 end,ChangeFaithBalance=function(_,n) self.faith=(self.faith or 0)+n end} end
KS.tideProject(p,c,'AXIS_PROSELYTIZE')
assert(p.AQUA_DEBT_BALANCE==0 and p.balance==70 and not state.BUILDING_KS_DEBT and state.BUILDING_KS_AXIS_NUISANCE and c.KS_AXIS_NUISANCE==20)
local function guild(percent,pillaged)
  callbacks.DistrictBuildProgressChanged(0,0,0,0,0,'DISTRICT_ADVENTURERS_GUILD',0,0,percent,0,pillaged)
end
guild(99,false);guild(100,true)
assert(not p.KS_GRANTED_RELIC_CHUNCHUNMARU)
state.DISTRICT_ADVENTURERS_GUILD=true
guild(100,false)
assert(p.KS_GRANTED_RELIC_CHUNCHUNMARU and state.BUILDING_KS_RELIC_CHUNCHUNMARU and c.KS_SLOTS==1 and p.balance==70)
state.DISTRICT_AXIS_CHURCH=true
guild(100,false)
assert(c.KS_SLOTS==1 and KS.relic(p,'RELIC_AXIS_SOAP'))
assert(not KS.relic(p,'RELIC_AXIS_SOAP') and c.KS_SLOTS==2)
p.balance=100
role='MEGUMIN'
local unlocked={}
function p:GetTechs() return self end
function p:HasTech(id) return unlocked[id]==true end
function p:SetTech(id,v) unlocked[id]=v end
do
  local oldRole=role
  role='KAZUMA'
  local function thief(unitType,shareBase)
    local a=obj{counts={},ranged=20}
    function a:GetType() return unitType end
    function a:GetAbility() return self end
    function a:GetAbilityCount(k) return self.counts[k] or 0 end
    function a:GetRangedCombat() return self.ranged end
    function a:ChangeAbilityCount(k,n)
      assert(n==1 and not self.counts[k])
      self.counts[k]=n
      if shareBase and (k=='ABILITY_KS_THIEF_SKIRMISHER' or k=='ABILITY_KS_THIEF_RANGER' or k=='ABILITY_KS_THIEF_SPEC_OPS') then
        self.ranged=self.ranged+1
      end
    end
    return a
  end
  local scout=thief('UNIT_AXEL_THIEF',false)
  local function has(u,key) return u.counts['ABILITY_KS_THIEF_'..key] end
  units[1]=scout
  callbacks.UnitAddedToMap(0,0)
  assert(not next(scout.counts))
  unlocked.TECH_MACHINERY=true
  callbacks.ResearchCompleted(0)
  assert(has(scout,'SKIRMISHER') and has(scout,'SKIRMISHER_ATTACK') and not has(scout,'RANGER'))
  local mid=thief('UNIT_AXEL_THIEF_SKIRMISHER',true)
  units[2]=mid
  unlocked.TECH_RIFLING=true
  callbacks.ResearchCompleted(0)
  assert(has(mid,'RANGER_REMAINDER') and not has(mid,'SKIRMISHER') and not has(mid,'PARADROP'))
  unlocked.TECH_PLASTICS=true
  callbacks.ResearchCompleted(0)
  local late=thief('UNIT_AXEL_THIEF_SPEC_OPS',false)
  units[3]=late
  callbacks.UnitAddedToMap(0,2)
  assert(has(late,'PARADROP') and not has(late,'RANGE') and not has(late,'SPEC_OPS'))
  local veteran=thief('UNIT_AXEL_THIEF',false)
  units[4]=veteran
  callbacks.PlayerTurnActivated(0)
  callbacks.ResearchCompleted(0)
  for _,u in ipairs({scout,mid,veteran}) do
    assert(has(u,'RANGE') and has(u,'PARADROP') and has(u,'SPEC_OPS'))
  end
  assert(has(veteran,'SKIRMISHER') and has(veteran,'RANGER') and units[1]==scout)
  units[1],units[2],units[3],units[4]=nil,nil,nil,nil
  unlocked.TECH_MACHINERY,unlocked.TECH_RIFLING,unlocked.TECH_PLASTICS=nil,nil,nil
  local mage=thief('UNIT_CRIMSON_MAGE_I',false)
  units[1]=mage
  unlocked.TECH_BALLISTICS=true
  callbacks.ResearchCompleted(0)
  assert(mage.counts.ABILITY_KS_MAGE_FIELD_CANNON and not mage.counts.ABILITY_KS_MAGE_MACHINE_GUN)
  unlocked.TECH_ADVANCED_BALLISTICS=true
  callbacks.ResearchCompleted(0)
  callbacks.ResearchCompleted(0)
  assert(mage.counts.ABILITY_KS_MAGE_MACHINE_GUN_ATTACK and not has(mage,'PARADROP') and units[1]==mage)
  units[1]=nil
  unlocked.TECH_BALLISTICS,unlocked.TECH_ADVANCED_BALLISTICS=nil,nil
  role=oldRole
end
state.BUILDING_EXPLOSION_CIRCLE=true
GameInfo.Buildings[3]={BuildingType='BUILDING_EXPLOSION_CIRCLE'}
callbacks.CityProductionCompleted(0,0,1,3,false)
assert(units[1] and p.KS_CAT)
function p:GetDiplomacy() return self end
local function cast(x,wars) callbacks.MeguminCastExplosion(0,{CityID=0,WarTargets=wars,TargetX=x,TargetY=0}) end
KS.mana(p); KS.mana(p); assert(stock==1)
PlayersVisibility[0].IsVisible=function() return false end
cast(13);assert(not p.MEGUMIN_HAS_FIRED)
cast(12);assert(p.MEGUMIN_HAS_FIRED and p.MEGUMIN_EXPLOSION_CD==1 and c.CITY_EXHAUSTED_TURNS==2 and stock==0)
PlayersVisibility[0].IsVisible=function() return true end
KS.flare(p); assert(units[1] and p.MEGUMIN_EXPLOSION_CD==0 and stock==1 and p.KS_MEGUMIN_TECHS and unlocked.TECH_ROCKETRY)
assert(unlocked.TECH_BALLISTICS and not unlocked.TECH_ADVANCED_BALLISTICS)
cast(1);assert(p.MEGUMIN_EXPLOSION_CD==0)
units[1]=nil;KS.flare(p);assert(units[1] and units[1].damage==69 and p.CHOMUSUKE_SLEEP_TURNS==2)
KS.flare(p);assert(units[1].damage==39 and p.CHOMUSUKE_SLEEP_TURNS==1)
KS.flare(p);assert(units[1].damage==9 and p.CHOMUSUKE_SLEEP_TURNS==0)
-- No city-distance cap or stage gate. Another scout cannot spot for the cat.
p.CHOMUSUKE_STAGE=1; units[1].x=50; units[1].y=0
assert(KS.aim(p,c,plot(53,0),units[1]))
assert(not KS.aim(p,c,plot(54,0),units[1]))
assert(not KS.aim(p,c,plot(53,0),nil))
mountain=51
assert(not KS.aim(p,c,plot(53,0),units[1]))
assert(KS.aim(p,c,plot(51,2),units[1]))
mountain=nil
p.CHOMUSUKE_STAGE=2
assert(KS.aim(p,c,plot(54,0),units[1]))
PlayersVisibility[0].IsVisible=function() return false end
assert(not KS.aim(p,c,plot(54,0),units[1]))
PlayersVisibility[0].IsVisible=function() return true end
units[1].x=0; units[1].y=0
-- Only the killer earns growth. A combat report and a kill event can overlap.
Players[63]={IsBarbarian=function() return true end}
Players[2]={IsBarbarian=function() return false end}
ComponentType={UNIT=1}
CombatResultParameters={ATTACKER=1,DEFENDER=2,ID=3,LOCATION=4,FINAL_DAMAGE_TO=5,MAX_HIT_POINTS=6,DAMAGE_TO=7}
local function duel(id,killerID,defending,damage)
  local killer={[3]={type=1,player=0,id=killerID},[5]=0,[6]=100,[7]=0}
  local target={[3]={type=1,player=63,id=id},[5]=damage,[6]=100,[7]=damage}
  callbacks.Combat({defending and target or killer,defending and killer or target,[4]={x=12,y=0}})
end
duel(1,9,false,100)
callbacks.UnitKilledInCombat(63,1,0,9)
duel(2,0,false,99)
assert(not p.CHOMUSUKE_KILLS)
local foe={GetType=function() return 'UNIT_WARRIOR' end,IsDead=function() return false end,IsDelayedDeath=function(self) return self.dying end}
Players[63].GetUnits=function() return list{[3]=foe,[4]=foe} end
callbacks.OnCombatOccurred(0,0,63,2,-1,-1)
assert(not p.CHOMUSUKE_KILLS)
foe.dying=true
for _,mageType in ipairs({'UNIT_CRIMSON_MAGE_I','UNIT_CRIMSON_MAGE_II','UNIT_CRIMSON_MAGE'}) do
  local foreign=obj{GetUnits=function() return list{{GetType=function() return mageType end}} end,
    GrantYield=p.GrantYield}
  Players[5]=foreign
  callbacks.OnCombatOccurred(5,0,63,2,-1,-1)
  assert(foreign.YIELD_CULTURE==15 and not foreign.MEGUMIN_EXPLOSION_CD)
  Players[5]=nil
end
callbacks.OnCombatOccurred(0,0,63,2,-1,-1)
assert(p.CHOMUSUKE_KILLS==1)
duel(2,0,false,100)
callbacks.UnitKilledInCombat(63,2,0,0)
local function checkGrowth(kills)
  local strength,moves=0,0
  for key,count in pairs(units[1].ab) do
    strength=strength+(tonumber(key:match('^ABILITY_KS_CHOMUSUKE_STR_(%d+)$')) or 0)*count
    moves=moves+(tonumber(key:match('^ABILITY_KS_CHOMUSUKE_HUNT_(%d+)$')) or 0)*count
  end
  assert(p.CHOMUSUKE_KILLS==kills and strength==3*kills and moves==math.min(kills,15))
end
checkGrowth(1)
-- Reapply a missing movement ability on turn activation, without stacking.
units[1].ab.ABILITY_KS_CHOMUSUKE_HUNT_1=0
callbacks.PlayerTurnActivated(0)
checkGrowth(1)
callbacks.PlayerTurnActivated(0)
checkGrowth(1)
callbacks.OnCombatOccurred(63,3,0,0,-1,-1)
checkGrowth(2)
for i=4,17 do
  callbacks.UnitKilledInCombat(63,i,0,0)
  checkGrowth(i-1)
end
for i=1,20 do callbacks.UnitKilledInCombat(2,i,0,0) end
checkGrowth(36)
local training=units[1]:GetExperience()
training:SetPromotion(2)
training:SetPromotion(1)
training:ChangeExperience(52)
callbacks.PostUnitPromotionEarned(0,0,1)
assert(p.KS_CAT_PROMOTIONS=='A,B')
units[1]=nil
callbacks.PlayerTurnActivated(0)
checkGrowth(36)
local restored=units[1]:GetExperience()
assert(restored~=training and restored:HasPromotion(1) and restored:HasPromotion(2))
assert(restored:GetExperiencePoints()==52)
UnitManager.Kill=function(u) u.dead=true end
local district={}
function CityManager.GetDistrictAt(x,y) if x==0 and y==0 then return district end end
assert(KS.center(c)==district)
p.MEGUMIN_EXPLOSION_CD=1; KS.mana(p); assert(stock==0)
GameInfo.Projects[2]={ProjectType='PROJECT_MEGUMIN_CHANT'}
callbacks.CityProjectCompleted(0,0,2)
assert(stock==1 and p.MEGUMIN_EXPLOSION_CD==0 and c.MEGUMIN_OVERCHARGE==true)
local otherCity=obj{GetBuildings=c.GetBuildings,HasBuilding=c.HasBuilding,IsPillaged=c.IsPillaged,GetBuildQueue=c.GetBuildQueue,CreateBuilding=c.CreateBuilding}
cities[2]=otherCity
assert(KS.radius(c)==3 and KS.radius(otherCity)==2)
callbacks.MeguminCastExplosion(0,{CityID=1,TargetX=7,TargetY=0,Radius=2})
assert(stock==0 and KS.radius(c)==3)
cities[2]=nil
p.MEGUMIN_EXPLOSION_CD=0; KS.mana(p)
assert(KS.range(p,c)==KS.range(p,otherCity)+6)
p.AXEL_OWNED_RELICS='RELIC_MEGUMIN_EYEPATCH,'
assert(KS.range(p,c)==24 and KS.range(p,otherCity)==18)
p.CHOMUSUKE_STAGE=3; units[1].x=34; units[1].y=0
assert(KS.aim(p,c,plot(36,0),units[1]))
units[1].x=0; units[1].y=0
-- A real cast must break both layers, even on adjacent city centers.
DefenseTypes={DISTRICT_OUTER=0,DISTRICT_GARRISON=1}
local function fort(owner,kind,pop)
  local fortification={hp={50,120},population=pop}
  function fortification:GetOwner() return owner end
  function fortification:GetType() return kind end
  function fortification:GetMaxDamage(layer) return layer==0 and 300 or 200 end
  function fortification:GetDamage(layer) return self.hp[layer+1] end
  function fortification:SetDamage(layer,n) self.hp[layer+1]=n end
  function fortification:GetCity() return self end
  function fortification:GetPopulation() return self.population end
  function fortification:ChangePopulation(delta) self.population=self.population+delta end
  return fortification
end
local forts={[12]=fort(2,'DISTRICT_CITY_CENTER',9),[13]=fort(2,'DISTRICT_CITY_CENTER',1),
  [11]=fort(2,'DISTRICT_ENCAMPMENT'),[10]=fort(0,'DISTRICT_CITY_CENTER',8),
  [16]=fort(2,'DISTRICT_CITY_CENTER',7)}
function CityManager.GetDistrictAt(x,y) if y==0 then return forts[x] end end
function p:GetDiplomacy() return self end
local declared={}
WarTypes={SURPRISE_WAR=3}
function p:IsAtWarWith(id) return id==2 or declared[id] end
function p:HasMet() return true end
function p:CanDeclareWarOn(id) return not self.blocked end
function p:DeclareWarOn(id,kind) assert(kind==3);declared[id]=true end
-- Gameplay has no player:IsMajor()/IsMinor(). Barbarian units still take damage.
Players[1]={GetID=function() return 1 end}
Players[2].GetID=function() return 2 end
Players[3]={GetID=function() return 3 end}
PlayerManager.GetAliveMajors=function() return {p,Players[1],Players[2]} end
PlayerManager.GetAliveMinors=function() return {Players[3]} end
function p:IsBarbarian() return false end
local oldUnits=Units.GetUnitsInPlot
local victims={}
for owner=0,2 do
  victims[owner]=obj{x=10+owner,GetOwner=function() return owner end,GetType=function() return 'UNIT_WARRIOR' end,
    GetDamage=function(self) return self.damage or 0 end,ChangeDamage=function(self,n) self.damage=self:GetDamage()+n end}
end
local barbarian=obj{GetOwner=function() return 63 end,GetDamage=function(self) return self.damage or 0 end,
  ChangeDamage=function(self,n) self.damage=n end}
-- Duplicate plot/owner reports, a sparse plot list, and units missing from the plot API.
local third=obj{x=15,damage=5,GetOwner=function() return 2 end,
  GetDamage=function(self) return self.damage end,SetDamage=function(self,n) self.damage=n end}
function third:GetID() return 99 end
local escort=obj{x=12,GetOwner=function() return 2 end,GetDamage=function() return 0 end}
function escort:GetID() return 42 end
local roster=list{victims[1],victims[2],escort,third}
UnitManager.Kill=function(u)
  u.dead=true
  if u==victims[2] then table.remove(roster,2) end
end
PlayerManager.GetAlive=function() return {{GetUnits=function() return roster end}} end
function Units.GetUnitsInPlot(q)
  if q:GetX()==13 and q:GetY()==0 then return {[0]=barbarian} end
  if q:GetX()==12 then return {} end
  if q:GetY()~=0 then return {} end
  local v=victims[q:GetX()-10]
  return v and {v} or {}
end
c.CITY_EXHAUSTED_TURNS=0
local oldPlot=Map.GetPlotXYWithRangeCheck
function Map.GetPlotXYWithRangeCheck(...)
  local tile=oldPlot(...)
  if tile and tile:GetX()==15 then tile.GetOwner=function() return 3 end end
  return tile
end
local normal=KS.blastWars(p,plot(12,0),KS.radius(otherCity))
assert(table.concat(normal,',')=='1')
cast(12)
cast(12,'1')
assert(KS.radius(c)==3)
p.blocked=true
cast(12,'1,3')
assert(stock==1 and not next(declared) and not victims[2].dead)
p.blocked=false
forts[15]=fort(2,'DISTRICT_CITY_CENTER',8)
cast(12,'1,3')
assert(forts[15].population==4)
assert(declared[1] and declared[3] and not declared[2])
Map.GetPlotXYWithRangeCheck=oldPlot
Units.GetUnitsInPlot=oldUnits
PlayerManager.GetAlive=function() return {} end
assert(escort.dead and third.damage==35 and barbarian.damage==80)
assert(victims[0].damage==50 and victims[1].damage==80 and victims[2].dead)
checkGrowth(36)
assert(forts[12].hp[1]==300 and forts[12].hp[2]==200 and forts[12].population==4)
assert(forts[13].hp[1]==300 and forts[13].population==1)
assert(forts[11].hp[1]==300 and forts[11].hp[2]==120)
assert(forts[10].hp[1]==300 and forts[10].population==4 and forts[16].hp[1]==50)
assert(KS.radius(c)==2 and KS.range(p,c)==18)
-- Only the charged shot strikes the third ring.
local outer=fort(2,'DISTRICT_CITY_CENTER',8)
forts[15]=outer
p.MEGUMIN_EXPLOSION_CD=0; KS.mana(p); c.CITY_EXHAUSTED_TURNS=0
cast(12)
assert(stock==0 and outer.hp[1]==50 and outer.population==8)
role='KAZUMA';callbacks.GoodyHutReward(0);assert(p.balance==150)
function c:IsCapital() return true end
GameInfo.Projects[3]={ProjectType='PROJECT_KAZUMA_STEAL_TRAINING'}
callbacks.CityProjectCompleted(0,0,3)
assert(p.KS_COVERT==10 and state.BUILDING_KS_COVERT)
units=list{}
for i=1,9 do KS.coin(p);assert(state.BUILDING_KS_COVERT) end
KS.coin(p);assert(not state.BUILDING_KS_COVERT)
role='DARKNESS'
PlayerManager={GetAliveMajors=function() return {{GetID=function() return 1 end}} end}
function p:GetDiplomacy() return self end
function p:IsAtWarWith(id) return id==1 and self.war end
p.war=true;callbacks.DiplomacyDeclareWar(1,0);KS.shield(p)
assert(state.BUILDING_KS_RESOLVE and state.BUILDING_KS_DEFEND)
p.war=false;KS.shield(p)
assert(not state.BUILDING_KS_RESOLVE and not state.BUILDING_KS_DEFEND)
cities=list{};KS.syncRelics(p);assert(p.AXEL_OWNED_RELICS=='')
cities=list{c};KS.syncRelics(p);assert(c.KS_SLOTS==2 and p.AXEL_OWNED_RELICS=='RELIC_AXIS_SOAP,RELIC_CHUNCHUNMARU,')
GameInfo.Governors=registry()
GameInfo.GovernorPromotions=registry()
KS.council(p)
-- No governor interface is available in the gameplay context.
function p:GetGovernors() error("UI-only API") end
do
  local before=p.balance
  PlayerManager.GetAliveMinors=function() return {} end
  function p:HasAllied(id) return id==1 and self.allied end
  function p:HasDeclaredFriendship(id) return id==1 end
  c.KS_GOVERNOR_YUNYUN_3=1
  KS.council(p)
  assert(c.KS_FRIEND==1)
  c.KS_GOVERNOR_YUNYUN_3=0
  c.KS_GOVERNOR_IRIS_2=1
  p.allied=true
  KS.council(p)
  assert(c.KS_FRIEND==0 and p.balance==before+2)
  c.KS_GOVERNOR_IRIS_2=0
  p.balance=before
end
c.KS_GOVERNOR_WIZ_5=1
KS.council(p)
assert(p.KS_PENDING_RELIC_WIZ_JUNK and p.KS_GRANTED_RELIC_WIZ_JUNK)
p.KS_PENDING_RELIC_WIZ_JUNK=false
KS.council(p)
assert(not p.KS_PENDING_RELIC_WIZ_JUNK)
function c:GetGrowth() return self end
function c:GetAmenitiesNeeded() return 5 end
function c:GetAmenities() return 3 end
function c:GetAmenitiesLostFromWarWeariness() return -1 end
local before=p.balance
c.KS_GOVERNOR_VANIR_3=1
KS.council(p);assert(p.balance==before+14)
c.KS_GOVERNOR_VANIR_3=0
KS.council(p);assert(p.balance==before+14)
do
  local needed,war=c.GetAmenitiesNeeded,c.GetAmenitiesLostFromWarWeariness
  c.GetAmenitiesNeeded=function() return 50 end
  c.GetAmenitiesLostFromWarWeariness=function() return -20 end
  c.KS_GOVERNOR_VANIR_3=1
  KS.council(p);assert(p.balance==before+14+28)
  c.KS_GOVERNOR_VANIR_3=0
  c.GetAmenitiesNeeded,c.GetAmenitiesLostFromWarWeariness=needed,war
  local points,boosts=0,0
  local techs=p.GetTechs
  p.GetTechs=function() boosts=boosts+1; return techs(p) end
  GameInfo.GreatPersonClasses=registry()
  function p:GetGreatPeoplePoints() return self end
  function p:ChangePointsTotal(_,n) points=points+n end
  c.KS_GOVERNOR_VANIR_5=1
  local balance=p.balance
  GameInfo.Projects[9]={ProjectType='PROJECT_ENHANCE_DISTRICT_COMMERCIAL_HUB'}
  callbacks.CityProjectCompleted(0,0,9)
  assert(p.balance==balance+50 and points==5 and boosts==0)
  GameInfo.Buildings[8]={BuildingType='BUILDING_TEST_WONDER',IsWonder=true}
  callbacks.CityProductionCompleted(0,0,1,8,false)
  assert(p.balance==balance+250 and points==20 and boosts==1)
  p.GetTechs=techs
  c.KS_GOVERNOR_VANIR_5=0
end
-- Verify new governor Lua effects: Vanir visibility, Yunyun solo birthday, Chris Eris devotion, Luna Guild doubling
c.KS_GOVERNOR_VANIR_0=1
KS.council(p);assert(state.BUILDING_KS_VANIR_VIS)
c.KS_GOVERNOR_VANIR_0=0
KS.council(p);assert(not state.BUILDING_KS_VANIR_VIS)
c.KS_GOVERNOR_YUNYUN_1=1
KS.council(p);assert(state.BUILDING_KS_YUNYUN_SOLO)
c.KS_GOVERNOR_YUNYUN_1=0
KS.council(p);assert(not state.BUILDING_KS_YUNYUN_SOLO)
function c:GetReligion() return {GetMajorityReligion=function() return 7 end} end
c.KS_GOVERNOR_CHRIS_3=1
KS.council(p);assert(state.BUILDING_KS_ERIS_DEVOTION)
c.KS_GOVERNOR_CHRIS_3=0
KS.council(p);assert(not state.BUILDING_KS_ERIS_DEVOTION)
c.KS_GOVERNOR_LUNA_0=1
KS.council(p);assert(state.BUILDING_KS_LUNA_GUILD)
c.KS_GOVERNOR_LUNA_0=0
KS.council(p);assert(not state.BUILDING_KS_LUNA_GUILD)
-- Verify Kazuma spy mission grants Chris's Panties
role='KAZUMA'
state.DISTRICT_ADVENTURERS_GUILD=true
state.DISTRICT_AXIS_CHURCH=true
state.BUILDING_KS_RELIC_AXIS_SOAP=nil
state.BUILDING_KS_RELIC_CHUNCHUNMARU=nil
callbacks.SpyMissionCompleted(0,1)
assert(p.KS_GRANTED_RELIC_CHRIS_PANTIES and state.BUILDING_KS_RELIC_CHRIS_PANTIES)
-- Verify Darkness instant defensive war toggle on war/peace
role='DARKNESS'
p.war=true;callbacks.DiplomacyDeclareWar(1,0)
assert(state.BUILDING_KS_DEFEND and state.BUILDING_KS_RESOLVE)
p.war=false;callbacks.DiplomacyMakePeace(1,0)
assert(not state.BUILDING_KS_DEFEND and not state.BUILDING_KS_RESOLVE)
-- Isolate the archaeology collection from the earlier leader scenarios.
p=obj{}
Players[0]=p
function p:GetCities() return cities end
state={}
function CityManager.GetCityAt() return c end
GameInfo.GreatWorks={[1]={GreatWorkObjectType='GREATWORKOBJECT_ARTIFACT'},[2]={GreatWorkObjectType='GREATWORKOBJECT_RELIC'}}
function c:GetGreatWorkTypeFromIndex(work) return work==1 and 2 or 1 end
local rolls,roll,size=0,30,0
function Game.GetRandNum(n)
  if n==100 then rolls=rolls+1;return roll end
  size=n;return 0
end
local function dig(work,building)
  callbacks.GreatWorkCreated(0,77,0,0,building or 'BUILDING_MUSEUM_ARTIFACT',work)
end
local axel=PlayerConfigurations[0]
PlayerConfigurations[0]={GetCivilizationTypeName=function() return 'CIVILIZATION_CHINA' end}
dig(0);assert(rolls==0 and not p.KS_DIG_WORK_0)
PlayerConfigurations[0]=axel
dig(1);assert(rolls==0) -- ordinary relic, even if the destination is a museum
dig(2);dig(2);assert(rolls==1 and not p.KS_PENDING_RELIC_AXIS_SOAP)
roll=29
dig(3);dig(3)
assert(rolls==2 and size==6 and p.KS_PENDING_RELIC_AXIS_SOAP=='dig')
dig(4);assert(size==5 and p.KS_PENDING_RELIC_CHUNCHUNMARU=='dig')
-- Directed guild grant and pending dig for the sword share a single slot.
state.DISTRICT_ADVENTURERS_GUILD=true
guild(100,false)
assert(c.KS_SLOTS==1 and not p.KS_PENDING_RELIC_CHUNCHUNMARU and state.BUILDING_KS_RELIC_CHUNCHUNMARU)
assert(not KS.relic(p,'RELIC_MEGUMIN_EYEPATCH'))
dig(5);assert(size==3 and p.KS_PENDING_RELIC_CHRIS_PANTIES=='dig')
state.DISTRICT_AXIS_CHURCH=true
KS.flushRelics(p)
assert(state.BUILDING_KS_RELIC_MEGUMIN_EYEPATCH and p.KS_PENDING_RELIC_AXIS_SOAP=='dig')
-- A free slot collects the earlier find. Later targeted awards cannot duplicate it.
state.BUILDING_KS_RELIC_MEGUMIN_EYEPATCH=nil
KS.flushRelics(p)
assert(state.BUILDING_KS_RELIC_AXIS_SOAP and not KS.relic(p,'RELIC_AXIS_SOAP') and c.KS_SLOTS==2)
c.GetGreatWorkTypeFromIndex=nil
dig(6,'BUILDING_MUSEUM_ART');assert(rolls==4)
dig(7);assert(size==3 and p.KS_PENDING_RELIC_MEGUMIN_EYEPATCH=='dig')
dig(8);dig(9);assert(size==1 and rolls==7)
dig(10);assert(rolls==7) -- all six held or reserved

-- Iris only affects major civilizations in range after her final promotion.
do
  local function governorPlayer(id,x)
    local city=obj{x=x,buildings={}}
    function city:GetBuildings() return self end
    function city:GetBuildQueue() return self end
    function city:HasBuilding(key) return self.buildings[key] end
    function city:CreateBuilding(key) assert(not self.buildings[key]); self.buildings[key]=true end
    function city:RemoveBuilding(key) self.buildings[key]=nil end
    local player={GetID=function() return id end,GetCities=function() return list{city} end}
    return player,city
  end
  local source,capital=governorPlayer(0,0)
  local rival,border=governorPlayer(1,6)
  local minor,stateCity=governorPlayer(2,1)
  local second,other=governorPlayer(3,12)
  PlayerConfigurations[3]=PlayerConfigurations[0]
  PlayerManager.GetAliveMajors=function() return {source,rival,second} end
  PlayerManager.GetAlive=function() return {source,rival,minor,second} end
  local key='BUILDING_KS_IRIS_PRESSURE'
  capital.KS_GOVERNOR_IRIS_0=1
  KS.irisPressure()
  assert(not border:HasBuilding(key))
  capital.KS_GOVERNOR_IRIS_5=1
  stateCity:CreateBuilding(key)
  KS.irisPressure()
  assert(border:HasBuilding(key) and not stateCity:HasBuilding(key) and not capital:HasBuilding(key))
  border.x=7
  KS.irisPressure()
  assert(not border:HasBuilding(key))
  border.x=6
  other.KS_GOVERNOR_IRIS_5=1
  KS.irisPressure()
  capital.KS_GOVERNOR_IRIS_5=0
  KS.irisPressure()
  assert(border:HasBuilding(key))
  other.KS_GOVERNOR_IRIS_5=0
  KS.irisPressure()
  assert(not border:HasBuilding(key))
end
print('Simulation OK')
