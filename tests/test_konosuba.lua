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
GameInfo={GameSpeeds={{CostMultiplier=100}},Units=registry(),Buildings=registry(),Districts=registry(),Technologies=registry(),Civics=registry(),Yields=registry(),Projects={}}
GameConfiguration={GetGameSpeedType=function() return 1 end}
Game={GetRandNum=function() return 0 end}
Players={[0]=p}
local role='AQUA'
PlayerConfigurations={[0]={GetCivilizationTypeName=function() return 'CIVILIZATION_AXEL' end,GetLeaderTypeName=function() return 'LEADER_'..role end}}
PlayersVisibility={[0]={IsVisible=function() return true end}}
local callbacks={}
Events=setmetatable({},{__index=function(_,k) return {Add=function(fn) callbacks[k]=fn end} end})
GameEvents=Events
Locale={Lookup=function(k) return k end}
local function plot(x,y) return obj{x=x,y=y,GetIndex=function()return x*100+y end,GetImprovementType=function() return -1 end} end
Map={GetPlot=plot,GetPlotDistance=function(x,y,a,b) return math.max(math.abs(x-a),math.abs(y-b),math.abs(x-a+y-b)) end}
function Map.GetPlotXYWithRangeCheck(x,y,i,j,r) if Map.GetPlotDistance(0,0,i,j)<=r then return plot(x+i,y+j) end end
Units={GetUnitsInPlot=function() return {} end}
CityManager={GetCityAt=function() return nil end}
UnitManager={InitUnit=function(_,_,x,y)
  units[1]=obj{x=x or 0,y=y or 0,damage=0,ab={},GetType=function() return 'UNIT_CHOMUSUKE' end,GetDamage=function(self) return self.damage end,SetDamage=function(self,n) self.damage=n end,ChangeDamage=function(self,n) self.damage=self.damage+n end,GetAbility=function(self) return self end,GetAbilityCount=function(self,k) return self.ab[k] or 0 end,ChangeAbilityCount=function(self,k,d) self.ab[k]=(self.ab[k] or 0)+d end}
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
assert(KS.range(false,false)==12 and KS.range(true,false)==24 and KS.range(true,true)==30)
p.balance=-90
KS.tide(p)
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
state.BUILDING_EXPLOSION_CIRCLE=true
GameInfo.Buildings[3]={BuildingType='BUILDING_EXPLOSION_CIRCLE'}
callbacks.CityProductionCompleted(0,0,1,3,false)
assert(units[1] and p.KS_CAT)
local function cast(x) callbacks.MeguminCastExplosion(0,{CityID=0,TargetX=x,TargetY=0}) end
cast(13);assert(not p.MEGUMIN_HAS_FIRED)
cast(12);assert(p.MEGUMIN_HAS_FIRED and p.MEGUMIN_EXPLOSION_CD==1 and c.CITY_EXHAUSTED_TURNS==2 and p.KS_MANA==0)
KS.flare(p); assert(units[1] and p.MEGUMIN_EXPLOSION_CD==0 and p.KS_MANA==1 and p.KS_MEGUMIN_TECHS and unlocked.TECH_ROCKETRY)
assert(unlocked.TECH_BALLISTICS and not unlocked.TECH_ADVANCED_BALLISTICS)
cast(1);assert(p.MEGUMIN_EXPLOSION_CD==0)
units[1]=nil;KS.flare(p);assert(units[1] and units[1].damage==69 and p.CHOMUSUKE_SLEEP_TURNS==2)
KS.flare(p);assert(units[1].damage==39 and p.CHOMUSUKE_SLEEP_TURNS==1)
KS.flare(p);assert(units[1].damage==9 and p.CHOMUSUKE_SLEEP_TURNS==0)
-- Verify Stage 3 Chomusuke spotting extends range to 24 tiles
p.CHOMUSUKE_STAGE=3; units[1].x=22; units[1].y=0
assert(KS.aim(p,c,plot(24,0),units[1]))
units[1].x=0; units[1].y=0
-- Verify Soul Devouring (+1 Combat Strength from adjacent unit death)
PlayerManager={GetAliveMajors=function() return {p} end}
local barbUnit=obj{x=1,y=0,GetType=function() return 'UNIT_WARRIOR' end}
Players[63]={IsBarbarian=function() return true end,GetUnits=function() return {FindID=function() return barbUnit end} end}
callbacks.UnitKilledInCombat(63,1,0,0)
callbacks.PlayerTurnActivated(0)
assert(p.CHOMUSUKE_BARB_STR==1 and p.CHOMUSUKE_BONUS_STR==1 and units[1].ab.ABILITY_KS_CHOMUSUKE_STR_1==1)
p.MEGUMIN_EXPLOSION_CD=1; KS.mana(p); assert(p.KS_MANA==0)
GameInfo.Projects[2]={ProjectType='PROJECT_MEGUMIN_CHANT'}
callbacks.CityProjectCompleted(0,0,2)
assert(p.KS_MANA==1 and p.MEGUMIN_EXPLOSION_CD==0 and p.MEGUMIN_OVERCHARGE==true)
assert(KS.range(true,true,true)==36)
p.AXEL_OWNED_RELICS='RELIC_MEGUMIN_EYEPATCH,'
units[1].x=34; units[1].y=0
assert(KS.aim(p,c,plot(36,0),units[1]))
units[1].x=0; units[1].y=0
c.CITY_EXHAUSTED_TURNS=0; cast(12)
assert(p.MEGUMIN_OVERCHARGE==false)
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
KS.council(p);assert(p.balance==before+38)
c.KS_GOVERNOR_VANIR_3=0
KS.council(p);assert(p.balance==before+38)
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
print('Simulation OK')
