local F=KS
local function nearby(p,x,y)
  for _,c in p:GetCities():Members() do
    if Map.GetPlotDistance(c:GetX(),c:GetY(),x,y)<=5 and F.district(c,'ADVENTURERS_GUILD') then return true end
  end
end
local function bountyMult(p,x,y)
  for _,c in p:GetCities():Members() do
    if F.prop(c,'KS_GOVERNOR_LUNA_1')>0 and Map.GetPlotDistance(c:GetX(),c:GetY(),x,y)<=6 then return 2 end
  end
  return 1
end
function F.defending(p)
  if not PlayerManager or not PlayerManager.GetAliveMajors then return false end
  for _,other in ipairs(PlayerManager.GetAliveMajors()) do
    local id=other:GetID()
    if p:GetProperty('KS_DEFEND_'..id) then
      if p:GetDiplomacy():IsAtWarWith(id) then return true else p:SetProperty('KS_DEFEND_'..id,false) end
    end
  end
  return false
end
local function refreshDarkness(p)
  local defending=F.defending(p)
  for _,c in p:GetCities():Members() do
    F.toggle(c,'DEFEND',defending)
    F.toggle(c,'RESOLVE',defending and c:IsCapital())
  end
end
F.on(Events.DiplomacyDeclareWar,'war',function(a,b)
  if F.role(a)=='KAZUMA' and Players[b]:IsMajor() then
    Players[a]:SetProperty('KS_WAR',F.turns(8))
    for _,c in Players[a]:GetCities():Members() do F.toggle(c,'WAR',true) end
  end
  if F.role(b) then
    Players[b]:SetProperty('KS_DEFEND_'..a,true)
    if F.role(b)=='DARKNESS' then refreshDarkness(Players[b]) end
  end
end)
F.on(Events.DiplomacyMakePeace,'peace',function(a,b)
  for _,pair in ipairs({{a,b},{b,a}}) do
    if F.role(pair[1]) then
      Players[pair[1]]:SetProperty('KS_DEFEND_'..pair[2],false)
      if F.role(pair[1])=='DARKNESS' then refreshDarkness(Players[pair[1]]) end
    end
  end
end)
local darknessUnits={}
local function isDarknessClass(cls)
  return cls=='PROMOTION_CLASS_MELEE' or cls=='PROMOTION_CLASS_HEAVY_CAVALRY'
end
local function trackDarknessUnits(p)
  local pid=p:GetID()
  darknessUnits[pid]=darknessUnits[pid] or {}
  for _,u in p:GetUnits():Members() do
    local info=GameInfo.Units[u:GetType()]
    if info and isDarknessClass(info.PromotionClass) then darknessUnits[pid][u:GetID()]=true end
  end
end
F.on(Events.UnitAddedToMap,'darkness_track',function(id,uid)
  if F.role(id)~='DARKNESS' then return end
  local u=Players[id]:GetUnits():FindID(uid)
  if u then
    local info=GameInfo.Units[u:GetType()]
    if info and isDarknessClass(info.PromotionClass) then
      darknessUnits[id]=darknessUnits[id] or {}
      darknessUnits[id][uid]=true
    end
  end
end)
function F.shield(p)
  trackDarknessUnits(p)
  refreshDarkness(p)
  for _,c in p:GetCities():Members() do
    if F.district(c,'GOVERNMENT') or F.district(c,'ENCAMPMENT') or F.district(c,'ADVENTURERS_GUILD') then F.give(p,'FAVOR',2) end
  end
end
local mageTypes={}
for _,name in ipairs({'UNIT_CRIMSON_MAGE_I','UNIT_CRIMSON_MAGE_II','UNIT_CRIMSON_MAGE'}) do
  mageTypes[GameInfo.Units[name].Index]=true
end
-- The Mage is available outside Axel. Only Megumin gets the mana roll.
F.on(GameEvents.OnCombatOccurred,'mage_kill',function(a,aid,d,did)
  if a<0 or d<0 or a==d or aid<0 or did<0 then return end
  local owner,enemy=Players[a],Players[d]
  if not owner or not enemy then return end
  local mage=owner:GetUnits():FindID(aid)
  if not mage or not mageTypes[mage:GetType()] then return end
  local victim=enemy:GetUnits():FindID(did)
  if not victim or not (victim:IsDead() or victim:IsDelayedDeath()) then return end
  F.give(owner,'CULTURE',15)
  if F.role(a)=='MEGUMIN' and not enemy:IsBarbarian() and Game.GetRandNum(100,'KonoSuba mage cd')<20 then
    F.dec(owner,'MEGUMIN_EXPLOSION_CD'); F.mana(owner)
  end
end)
F.on(Events.Combat,'combat',function(result)
  local k=CombatResultParameters
  local a,d=result[k.ATTACKER],result[k.DEFENDER]
  if not a or not d then return end
  local attacker,defender=a[k.ID],d[k.ID]
  if not attacker or not defender then return end
  local p=Players[defender.player]
  if F.role(defender.player)=='DARKNESS' and defender.type==ComponentType.UNIT and d[k.DAMAGE_TO]>0 then
    local u=p:GetUnits():FindID(defender.id)
    local qualifies=false
    if u then
      local info=GameInfo.Units[u:GetType()]
      qualifies=info and isDarknessClass(info.PromotionClass)
    elseif darknessUnits[defender.player] and darknessUnits[defender.player][defender.id] then
      qualifies=true
      darknessUnits[defender.player][defender.id]=nil
    end
    if qualifies then F.give(p,'CULTURE',4); F.give(p,'FAITH',4) end
  end
  if F.role(attacker.player) and attacker.type==ComponentType.UNIT then
    local owner=Players[attacker.player]
    local u=owner and owner:GetUnits():FindID(attacker.id)
    local pos=result[k.LOCATION]
    local thief=GameInfo.Units.UNIT_AXEL_THIEF and GameInfo.Units.UNIT_AXEL_THIEF.Index
    if u and thief and u:GetType()==thief and Game.GetRandNum(100,'KonoSuba thief steal')<40 then
      F.give(owner,'GOLD',20)
      if pos then F.float(Locale.Lookup('LOC_KS_STEAL_GOLD'),pos.x,pos.y) end
    elseif u and u:GetAbility() and u:GetAbility():GetAbilityCount('ABILITY_KS_IRIS_PILLAGE')>0 and Game.GetRandNum(100,'KonoSuba iris steal')<20 then
      F.give(owner,'GOLD',15)
      if pos then F.float(Locale.Lookup('LOC_KS_STEAL_GOLD'),pos.x,pos.y) end
    end
  end
  if F.role(attacker.player) and p and p:IsBarbarian() and defender.type==ComponentType.UNIT and d[k.FINAL_DAMAGE_TO]>=d[k.MAX_HIT_POINTS] then
    local owner=Players[attacker.player]
    local u=owner:GetUnits():FindID(attacker.id)
    local pos=result[k.LOCATION]
    if u and nearby(owner,pos.x,pos.y) then
      local mult=bountyMult(owner,pos.x,pos.y)
      F.give(owner,'GOLD',15*mult)
      u:ChangeDamage(-math.min(15,u:GetDamage()))
    end
  end
end)
-- Remember camp locations from the last turn to distinguish camp removals from farms.
local function snapshot(p)
  local camps={}
  for _,c in p:GetCities():Members() do
    if F.district(c,'ADVENTURERS_GUILD') then
      F.each(c:GetX(),c:GetY(),5,function(q)
        if q:GetImprovementType()==GameInfo.Improvements.IMPROVEMENT_BARBARIAN_CAMP.Index then camps[q:GetIndex()]=true end
      end)
    end
  end
  p:SetProperty('KS_CAMPS',camps)
end
F.on(Events.TurnBegin,'camps',function()
  for _,p in ipairs(PlayerManager.GetAliveMajors()) do if F.role(p:GetID()) then snapshot(p) end end
end)
F.on(Events.ImprovementAddedToMap,'camp_spawn',function(x,y,imp)
  if not GameInfo.Improvements or not GameInfo.Improvements.IMPROVEMENT_BARBARIAN_CAMP then return end
  if imp~=GameInfo.Improvements.IMPROVEMENT_BARBARIAN_CAMP.Index then return end
  local q=Map.GetPlot(x,y)
  if not q then return end
  for _,p in ipairs(PlayerManager.GetAliveMajors()) do
    if F.role(p:GetID()) and nearby(p,x,y) then
      local camps=p:GetProperty('KS_CAMPS') or {}
      camps[q:GetIndex()]=true
      p:SetProperty('KS_CAMPS',camps)
    end
  end
end)
F.on(Events.ImprovementRemovedFromMap,'camp',function(x,y)
  local q=Map.GetPlot(x,y)
  for _,u in ipairs(Units.GetUnitsInPlot(q)) do
    if F.role(u:GetOwner()) then
      local p=Players[u:GetOwner()]
      local camps=p:GetProperty('KS_CAMPS') or {}
      if camps[q:GetIndex()] and nearby(p,x,y) then
        camps[q:GetIndex()]=nil;p:SetProperty('KS_CAMPS',camps)
        local mult=bountyMult(p,x,y)
        F.give(p,'GOLD',50*mult); F.give(p,'CULTURE',15*mult); F.give(p,'SCIENCE',15*mult)
        return
      end
    end
  end
end)
