local F=KS
local cd='MEGUMIN_EXPLOSION_CD'
local sleep='CHOMUSUKE_SLEEP_TURNS'
local freeTechs={
  'TECH_ASTROLOGY','TECH_WRITING','TECH_MASONRY','TECH_MILITARY_ENGINEERING',
  'TECH_SIEGE_TACTICS','TECH_GUNPOWDER','TECH_BALLISTICS','TECH_CHEMISTRY',
  'TECH_NUCLEAR_FISSION','TECH_ROCKETRY',
}
function F.mana(p)
  local delta=(F.prop(p,cd)==0 and 1 or 0)-F.manaAmount(p)
  if delta~=0 then p:GetResources():ChangeResourceAmount(GameInfo.Resources.RESOURCE_KS_MANA.Index,delta) end
end
local function setAb(u,key,on)
  local a=u:GetAbility()
  if not a then return end
  local delta=(on and 1 or 0)-a:GetAbilityCount(key)
  if delta~=0 then a:ChangeAbilityCount(key,delta) end
end
local function applyStage(u,stage)
  for i=1,4 do setAb(u,'ABILITY_KS_CHOMUSUKE'..i,i<=stage) end
end
-- Each ability is a switch. Combine powers of two across the positive
-- signed 32-bit modifier range without adding a gameplay strength cap.
local function applyBits(u,prefix,value,count)
  local bit=1
  for i=1,count do
    setAb(u,prefix..bit,value%2==1)
    value=math.floor(value/2)
    bit=bit*2
  end
end
local function applyGrowth(p,u)
  local kills=F.prop(p,'CHOMUSUKE_KILLS')
  applyBits(u,'ABILITY_KS_CHOMUSUKE_STR_',kills*3,31)
  applyBits(u,'ABILITY_KS_CHOMUSUKE_HUNT_',math.min(15,kills),4)
end
-- Evolution depends strictly on Civic era.
local function calcStage(p)
  local era=0
  if p.GetCulture then
    for t in GameInfo.Civics() do if p:GetCulture():HasCivic(t.Index) then era=math.max(era,GameInfo.Eras[t.EraType].Index) end end
  end
  local stage=math.min(4,1+math.floor(era/2))
  p:SetProperty('CHOMUSUKE_STAGE',stage)
  return stage
end
local function lockSleep(u)
  if UnitManager and UnitManager.ChangeMovesRemaining and u.GetMovesRemaining then
    local rem=u:GetMovesRemaining() or 0
    if rem>0 then pcall(function() UnitManager.ChangeMovesRemaining(u,-rem) end) end
  end
end
-- The replacement unit gets a new ID. Keep its training on the player.
local function saveTraining(p,u)
  if not u.GetExperience then return end
  local xp=u:GetExperience()
  local earned={}
  for row in GameInfo.UnitPromotions() do
    if xp:HasPromotion(row.Index) then earned[#earned+1]=row end
  end
  table.sort(earned,function(a,b)
    if a.Level==b.Level then return a.Index<b.Index end
    return a.Level<b.Level
  end)
  local names={}
  for i,row in ipairs(earned) do names[i]=row.UnitPromotionType end
  p:SetProperty('KS_CAT_PROMOTIONS',table.concat(names,','))
  p:SetProperty('KS_CAT_XP',xp:GetExperiencePoints())
end
local function restoreTraining(p,u)
  local names=p:GetProperty('KS_CAT_PROMOTIONS')
  if not names then return end
  local points=F.prop(p,'KS_CAT_XP')
  local xp=u:GetExperience()
  for name in names:gmatch('[^,]+') do
    local row=GameInfo.UnitPromotions[name]
    if row and not xp:HasPromotion(row.Index) then xp:SetPromotion(row.Index) end
  end
  local delta=points-xp:GetExperiencePoints()
  if delta>0 then xp:ChangeExperience(delta) end
end
local function snapshotCat(owner,id)
  if F.role(owner)~='MEGUMIN' then return end
  local p=Players[owner]
  local cat=F.chomusuke(p)
  if cat and cat:GetID()==id then saveTraining(p,cat) end
end
F.on(GameEvents.PostUnitPromotionEarned,'cat_promotion',snapshotCat)
F.on(Events.UnitPromoted,'cat_promoted',snapshotCat)
local function spawn(p,reborn)
  local stage=calcStage(p)
  local u=F.spawn(p,'UNIT_CHOMUSUKE')
  if u then
    p:SetProperty('KS_CAT',true)
    p:SetProperty('KS_CAT_DIED',false)
    applyStage(u,stage)
    applyGrowth(p,u)
    if reborn then
      F.safe('cat_restore',restoreTraining,p,u)
      print('[KonoSuba] chomusuke respawned in capital')
      if u.SetDamage then u:SetDamage(99) elseif u.ChangeDamage then u:ChangeDamage(99) end
      p:SetProperty(sleep,F.turns(stage>=4 and 2 or 3))
      lockSleep(u)
    end
  end
  return u
end
local function first(p)
  if p:GetProperty('KS_CAT') then return end
  if p.GetCities and p:GetCities():GetCapitalCity() then
    spawn(p,false)
  end
end
function F.arrayBuilt(p) first(p) end
F.on(Events.CityInitialized,'cat_start',function(id)
  if F.role(id)=='MEGUMIN' then
    local p=Players[id]
    if not p:GetProperty('KS_CAT') then F.mana(p) end
    first(p)
  end
end)
-- Some rulesets report the same kill through both combat events.
local casualties={}
F.on(Events.TurnBegin,'cat_reset',function() casualties={} end)
-- Read the engine's maximum again after combat, when movement has refreshed.
local checkedGrowth={}
local function logGrowth(p,cat,phase)
  local kills=F.prop(p,'CHOMUSUKE_KILLS')
  local combat=cat.GetCombat and cat:GetCombat() or 'unknown'
  local moves=cat.GetMaxMoves and cat:GetMaxMoves() or 'unknown'
  local bonus=0
  local ability=cat:GetAbility()
  for _,n in ipairs({1,2,4,8}) do
    if ability and ability:GetAbilityCount('ABILITY_KS_CHOMUSUKE_HUNT_'..n)>0 then bonus=bonus+n end
  end
  print('[KonoSuba] Chomusuke '..phase..' kills='..kills..' combat='..combat..' maxMoves='..moves..' movementBonus='..bonus)
end
local function creditKill(owner,id,killer,killerID)
  if type(owner)~='number' or type(id)~='number' then return end
  if killer==nil or killerID==nil or owner==killer or not Players[owner] or F.role(killer)~='MEGUMIN' then return end
  local p=Players[killer]
  local cat=F.chomusuke(p)
  if not cat or cat:GetID()~=killerID then return end
  local key=owner..':'..id
  if casualties[key] then return end
  casualties[key]=true
  p:SetProperty('CHOMUSUKE_KILLS',F.prop(p,'CHOMUSUKE_KILLS')+1)
  applyGrowth(p,cat)
  checkedGrowth[killer]=nil
  logGrowth(p,cat,'kill')
end
-- Gameplay still exposes both combatants during delayed death.
local function combatSide(owner,id,enemy,enemyID)
  if not id or id<0 or not Players[owner] or F.role(enemy)~='MEGUMIN' then return end
  local unit=Players[owner]:GetUnits():FindID(id)
  if unit and (unit:IsDead() or unit:IsDelayedDeath()) then
    creditKill(owner,id,enemy,enemyID)
  end
end
F.on(GameEvents.OnCombatOccurred,'cat_combat',function(a,aid,d,did)
  if a<0 or d<0 then return end
  combatSide(a,aid,d,did)
  combatSide(d,did,a,aid)
  snapshotCat(a,aid)
  snapshotCat(d,did)
end)
local function refreshStage(id)
  if F.role(id)~='MEGUMIN' then return end
  local p=Players[id]
  local stage=calcStage(p)
  local cat=F.chomusuke(p)
  if cat then applyStage(cat,stage); applyGrowth(p,cat) end
end
F.on(Events.CivicCompleted,'cat_civic',refreshStage)
F.on(Events.Combat,'cat_devour_combat',function(result)
  local k=CombatResultParameters
  local a,d=result[k.ATTACKER],result[k.DEFENDER]
  if not a or not d then return end
  local attacker,defender=a[k.ID],d[k.ID]
  if not attacker or not defender or attacker.type~=ComponentType.UNIT or defender.type~=ComponentType.UNIT then return end
  local function defeated(side)
    local hp=side[k.MAX_HIT_POINTS]
    return hp and hp>0 and (side[k.FINAL_DAMAGE_TO] or 0)>=hp
  end
  if defeated(d) then creditKill(defender.player,defender.id,attacker.player,attacker.id) end
  if defeated(a) then creditKill(attacker.player,attacker.id,defender.player,defender.id) end
end)
F.on(Events.UnitKilledInCombat,'cat_death',function(killedPlayer,killedUnit,killerPlayer,killerUnit)
  creditKill(killedPlayer,killedUnit,killerPlayer,killerUnit)
  if type(killedPlayer)~='number' or F.role(killedPlayer)~='MEGUMIN' then return end
  local victim=Players[killedPlayer]
  local cat=F.chomusuke(victim)
  if victim:GetProperty('KS_CAT') and (not cat or cat:GetID()==killedUnit) then
    victim:SetProperty('KS_CAT_DIED',true)
  end
end)
F.on(Events.PlayerTurnActivated,'cat_respawn',function(id)
  if F.role(id)~='MEGUMIN' then return end
  local p=Players[id]
  if p:GetProperty('KS_CAT_DIED') or (p:GetProperty('KS_CAT') and not F.chomusuke(p)) then
    p:SetProperty('KS_CAT_DIED',false)
    if not F.chomusuke(p) then spawn(p,true) end
  else
    local cat=F.chomusuke(p)
    if cat then
      applyGrowth(p,cat)
      saveTraining(p,cat)
      if F.prop(p,'CHOMUSUKE_KILLS')>0 and checkedGrowth[id]~=cat:GetID() then
        logGrowth(p,cat,'turn')
        checkedGrowth[id]=cat:GetID()
      end
    end
  end
end)
local function grantFreeTechs(p)
  if p:GetProperty('KS_MEGUMIN_TECHS') or not p.GetTechs then return end
  local techs=p:GetTechs()
  for _,name in ipairs(freeTechs) do
    local def=GameInfo.Technologies and GameInfo.Technologies[name]
    if def and not techs:HasTech(def.Index) then
      local ok=false
      if techs.SetTech then ok=pcall(function() techs:SetTech(def.Index,true) end) end
      if not ok and techs.SetResearchProgress and techs.GetResearchCost then
        pcall(function() techs:SetResearchProgress(def.Index,techs:GetResearchCost(def.Index)) end)
      end
    end
  end
  p:SetProperty('KS_MEGUMIN_TECHS',true)
end
local function nearFish(cat)
  local hit=false
  local boat=GameInfo.Improvements and GameInfo.Improvements.IMPROVEMENT_FISHING_BOATS and GameInfo.Improvements.IMPROVEMENT_FISHING_BOATS.Index
  F.each(cat:GetX(),cat:GetY(),1,function(q)
    if hit then return end
    if (q.IsRiver and q:IsRiver()) or (q.IsLake and q:IsLake()) or (boat and q:GetImprovementType()==boat) then hit=true end
  end)
  return hit
end
function F.flare(p)
  F.safe('free_techs',grantFreeTechs,p)
  F.dec(p,cd)
  local stage=calcStage(p)
  F.mana(p)
  first(p)
  local cat=F.chomusuke(p)
  if not cat and p:GetProperty('KS_CAT') then cat=spawn(p,true) end
  local debuffed={}
  if cat then
    applyStage(cat,stage)
    applyGrowth(p,cat)
    local sleeping=F.prop(p,sleep)
    if sleeping>0 then
      if cat.ChangeDamage and cat.GetDamage then cat:ChangeDamage(-math.min(30,cat:GetDamage())) end
      if F.dec(p,sleep)>0 then
        lockSleep(cat)
      else
        if stage>=4 then F.give(p,'FAITH',60); F.give(p,'CULTURE',60) end
      end
    else
      if stage==4 then
        F.each(cat:GetX(),cat:GetY(),1,function(q,d)
          if d>0 then
            for _,u in ipairs(Units.GetUnitsInPlot(q)) do
              local owner=u:GetOwner()
              if owner~=p:GetID() and Players[owner] and (Players[owner]:IsBarbarian() or (p.GetDiplomacy and p:GetDiplomacy():IsAtWarWith(owner))) then
                debuffed[u]=true
                setAb(u,'ABILITY_KS_CHOMUSUKE4_DEBUFF',true)
              end
            end
            local city=CityManager.GetCityAt(q:GetX(),q:GetY())
            if city and city:GetOwner()~=p:GetID() and p.GetDiplomacy and p:GetDiplomacy():IsAtWarWith(city:GetOwner()) and city.ChangeLoyalty then
              city:ChangeLoyalty(-4)
            end
          end
        end)
      end
    end
  end
  if PlayerManager and PlayerManager.GetAlive then
    for _,other in ipairs(PlayerManager.GetAlive()) do
      if other:GetID()~=p:GetID() and other.GetUnits then
        for _,u in other:GetUnits():Members() do
          if not debuffed[u] then setAb(u,'ABILITY_KS_CHOMUSUKE4_DEBUFF',false) end
        end
      end
    end
  end
  local fishCity=nil
  if cat and nearFish(cat) then
    local best=999
    for _,c in p:GetCities():Members() do
      local d=F.distance(cat,c)
      if d<best then best=d; fishCity=c end
    end
  end
  for _,c in p:GetCities():Members() do
    F.toggle(c,'HOME',cat and F.distance(cat,c)==0)
    F.toggle(c,'FISH',fishCity~=nil and c:GetID()==fishCity:GetID())
  end
end
function F.hurt(u,n)
  if u:GetDamage()+n>=100 then
    local owner=u:GetOwner()
    local isCat=F.role(owner)=='MEGUMIN' and u:GetType()==GameInfo.Units.UNIT_CHOMUSUKE.Index
    if isCat then F.safe('cat_snapshot',saveTraining,Players[owner],u) end
    UnitManager.Kill(u)
    if isCat then Players[owner]:SetProperty('KS_CAT_DIED',true) end
  else
    u:ChangeDamage(n)
  end
end
local function breakDefense(district,layer)
  local limit=district:GetMaxDamage(layer)
  if limit and limit>0 then
    district:SetDamage(layer,limit)
    if district:GetDamage(layer)<limit then
      print('[KonoSuba] Defense damage capped by engine: '..layer..' '..district:GetDamage(layer)..'/'..limit)
    end
  end
end
local function halvePopulation(city)
  local pop=city:GetPopulation()
  if pop>1 then city:ChangePopulation(math.floor(pop/2)-pop) end
end
local function strikeDistrict(x,y)
  local district=CityManager.GetDistrictAt(x,y)
  if district then
    F.safe('blast walls',breakDefense,district,DefenseTypes.DISTRICT_OUTER)
    if district:GetType()==GameInfo.Districts.DISTRICT_CITY_CENTER.Index then
      F.safe('blast garrison',breakDefense,district,DefenseTypes.DISTRICT_GARRISON)
      F.safe('blast population',halvePopulation,district:GetCity())
    end
  end
end
local function strike(q)
  F.safe('blast district',strikeDistrict,q:GetX(),q:GetY())
  if q:GetImprovementType()>=0 and not q:IsImprovementPillaged() then
    ImprovementBuilder.SetImprovementPillaged(q,true)
  end
end
local function hitUnit(hit)
  local u=hit.unit
  local before=u:GetDamage()
  local amount=F.damage(hit.distance)
  local label='[KonoSuba] Explosion unit='..hit.owner..':'..hit.id..' distance='..hit.distance..' damage='..amount
  if before+amount>=100 then
    F.hurt(u,amount)
    print(label..' lethal')
    return
  end
  if u.SetDamage then u:SetDamage(before+amount) end
  if u:GetDamage()==before then u:ChangeDamage(amount) end
  print(label..' applied='..(u:GetDamage()-before))
end
function F.cast(id,args)
  local function reject(reason)
    print('[KonoSuba] Explosion canceled: '..reason)
  end
  if F.role(id)~='MEGUMIN' or type(args)~='table' then return reject('invalid caster or request') end
  local p=Players[id]
  local c=p:GetCities():FindID(tonumber(args.CityID))
  if not c then return reject('missing city') end
  if F.manaAmount(p)<1 then return reject('no mana') end
  if F.prop(p,cd)>0 or F.prop(c,'CITY_EXHAUSTED_TURNS')>0 then return reject('cooldown') end
  local array=GameInfo.Buildings.BUILDING_EXPLOSION_CIRCLE.Index
  if not c:GetBuildings():HasBuilding(array) or c:GetBuildings():IsPillaged(array) then return reject('circle unavailable') end
  local q=Map.GetPlot(tonumber(args.TargetX),tonumber(args.TargetY))
  if not q or not F.aim(p,c,q,F.chomusuke(p)) then return reject('invalid target') end
  local radius=F.radius(c)
  if args.Radius and tonumber(args.Radius)~=radius then return reject('radius changed') end
  local wars,legal,hits=F.blastWars(p,q,radius)
  local confirmed=tostring(args.WarTargets or '')
  if not legal or table.concat(wars,',')~=confirmed then
    F.float(Locale.Lookup('LOC_KS_WAR_CHANGED'),q:GetX(),q:GetY())
    return reject('war check legal='..tostring(legal)..' required='..table.concat(wars,',')..' confirmed='..confirmed)
  end
  local dip=p:GetDiplomacy()
  for _,target in ipairs(wars) do
    if not dip:IsAtWarWith(target) then dip:DeclareWarOn(target,WarTypes.SURPRISE_WAR,true) end
    if not dip:IsAtWarWith(target) then
      F.float(Locale.Lookup('LOC_KS_WAR_CHANGED'),q:GetX(),q:GetY())
      return reject('war declaration failed')
    end
  end
  local cat=F.chomusuke(p)
  local freeCast=cat and F.prop(p,'CHOMUSUKE_STAGE')>=4 and F.prop(p,sleep)==0 and Game.GetRandNum(100,'KonoSuba recharge')<25
  p:SetProperty(cd,freeCast and 0 or 1); c:SetProperty('MEGUMIN_OVERCHARGE',false); F.mana(p)
  print('[KonoSuba] Explosion impact target='..q:GetX()..','..q:GetY()..' radius='..radius..' units='..#hits)
  for _,hit in ipairs(hits) do F.safe('blast unit',hitUnit,hit) end
  F.each(q:GetX(),q:GetY(),radius,function(tile) F.safe('blast tile',strike,tile) end)
  F.safe('exhaust',F.buff,c,'EXHAUST',2)
  local chants={'Explosion!!','吾名惠惠！爆裂魔法！','黑炎啊，化为灰烬吧！','红魔族最强之术——爆裂！'}
  local line=chants[1+Game.GetRandNum(#chants,'KonoSuba chant')]
  local score=80+Game.GetRandNum(41,'KonoSuba score')
  F.float(line..' ('..score..'分)',q:GetX(),q:GetY())
  if not p:GetProperty('MEGUMIN_HAS_FIRED') then
    p:SetProperty('MEGUMIN_HAS_FIRED',true); F.relic(p,'RELIC_MEGUMIN_EYEPATCH')
  end
end
F.on(GameEvents.MeguminCastExplosion,'cast',F.cast)
