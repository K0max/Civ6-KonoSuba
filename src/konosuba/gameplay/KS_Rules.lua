-- Pure rules shared by gameplay, targeting UI and the offline harness.
KS = {}
function KS.turns(n)
  local speed=GameInfo.GameSpeeds[GameConfiguration.GetGameSpeedType()]
  return math.max(1,math.floor(n*(speed and speed.CostMultiplier or 100)/100+0.5))
end
function KS.debt(balance,debt,full)
  if balance<0 then return 0,debt-balance end
  local cap=full and balance or math.floor(balance/2)
  local paid=math.min(cap,debt)
  return balance-paid,debt-paid
end
function KS.damage(distance) return ({[0]=100,80,50,30})[distance] or 0 end
function KS.radius(city) return city:GetProperty('MEGUMIN_OVERCHARGE')==true and 3 or 2 end
function KS.range(p,city)
  local lens=string.find(p:GetProperty('AXEL_OWNED_RELICS') or '','RELIC_MEGUMIN_EYEPATCH',1,true)
  return 12+(lens and 6 or 0)+(KS.radius(city)==3 and 6 or 0)
end
function KS.prop(o,k) return o:GetProperty(k) or 0 end
function KS.dec(o,k,n)
  local v=math.max(0,KS.prop(o,k)-(n or 1))
  o:SetProperty(k,v)
  return v
end
function KS.role(id)
  local cfg=PlayerConfigurations[id]
  return cfg and cfg:GetCivilizationTypeName()=='CIVILIZATION_AXEL' and cfg:GetLeaderTypeName():match('^LEADER_(.+)$')
end
function KS.distance(a,b) return Map.GetPlotDistance(a:GetX(),a:GetY(),b:GetX(),b:GetY()) end
function KS.chomusuke(p)
  for _,u in p:GetUnits():Members() do
    if u:GetType()==GameInfo.Units.UNIT_CHOMUSUKE.Index then return u end
  end
end
local function promoted(cat,name)
  local row=GameInfo.UnitPromotions[name]
  return row and cat:GetExperience():HasPromotion(row.Index)
end
function KS.catSight(p,cat)
  local base=GameInfo.Units.UNIT_CHOMUSUKE.BaseSightRange
  return base+(KS.prop(p,'CHOMUSUKE_STAGE')>=2 and 1 or 0)+(promoted(cat,'PROMOTION_SPYGLASS') and 1 or 0)
end

-- Player visibility combines all sources. Trace the cat's own sight line
-- using the two hex directions toward the target, including across map seams.
local function step(tile,dir)
  return Map.GetAdjacentPlot(tile:GetX(),tile:GetY(),dir)
end
local function clearSight(cat,target,n)
  if n<=1 then return true end
  local origin=Map.GetPlot(cat:GetX(),cat:GetY())
  local height=GameInfo.Terrains[origin:GetTerrainType()].SightModifier
  local sentry=promoted(cat,'PROMOTION_SENTRY')
  local first,second
  for dir=0,5 do
    local tile=step(origin,dir)
    if tile and KS.distance(tile,target)==n-1 then
      if first then second=dir; break end
      first=dir
    end
  end
  if not first then return false end
  local count,pos=0,origin
  while count<n do
    local nextTile=step(pos,first)
    if not nextTile or KS.distance(nextTile,target)~=n-count-1 then break end
    count,pos=count+1,nextTile
  end
  -- A ray on a hex edge may pass on either side of the obstruction.
  local function trace(bias)
    local tile,taken=origin,0
    for i=1,n-1 do
      local useFirst=math.floor(i*count/n+bias)>taken
      if useFirst then taken=taken+1 end
      tile=step(tile,useFirst and first or second)
      if not tile then return false end
      local terrain=GameInfo.Terrains[tile:GetTerrainType()]
      local featureID=tile:GetFeatureType()
      local feature=featureID>=0 and GameInfo.Features[featureID]
      local cover=feature and not sentry and feature.SightThroughModifier or 0
      if terrain.SightThroughModifier+cover>height then return false end
    end
    return true
  end
  return trace(0.5) or (second~=nil and trace(0.4999))
end
function KS.aim(p,city,target,cat)
  if KS.distance(city,target)<=KS.range(p,city) then return true end
  if not cat then return false end
  local distance=KS.distance(cat,target)
  return distance<=KS.catSight(p,cat)
    and PlayersVisibility[p:GetID()]:IsVisible(target:GetX(),target:GetY())
    and clearSight(cat,target,distance)
end
function KS.each(x,y,r,fn)
  local seen={}
  for dx=-r,r do for dy=-r,r do
    local q=Map.GetPlotXYWithRangeCheck(x,y,dx,dy,r)
    if q and not seen[q:GetIndex()] then
      seen[q:GetIndex()]=true
      fn(q,Map.GetPlotDistance(x,y,q:GetX(),q:GetY()))
    end
  end end
end

function KS.manaAmount(p)
  return p:GetResources():GetResourceAmount(GameInfo.Resources.RESOURCE_KS_MANA.Index)
end

-- Use the same sorted list for the preview and the authoritative impact check.
function KS.blastWars(p,q,radius)
  local dip=p:GetDiplomacy()
  -- Gameplay player objects do not expose the same classification methods as UI.
  local eligible,targets={},{}
  for _,other in ipairs(PlayerManager.GetAliveMajors()) do eligible[other:GetID()]=other end
  for _,other in ipairs(PlayerManager.GetAliveMinors()) do eligible[other:GetID()]=other end
  local function consider(id)
    local other=eligible[id]
    if not other or id==p:GetID() then return end
    eligible[id]=nil
    if dip:IsAtWarWith(id) then return end
    if p.GetTeam and other.GetTeam and p:GetTeam()==other:GetTeam() then return end
    table.insert(targets,id)
  end
  -- Snapshot before any kills or declarations mutate a stack. The game can
  -- expose units through the player collection even when a plot query is empty.
  local hits,seen={},{}
  local function collect(unit,d)
    local owner=unit:GetOwner()
    local key=owner..':'..unit:GetID()
    if seen[key] then return end
    seen[key]=true
    consider(owner)
    hits[#hits+1]={owner=owner,id=unit:GetID(),unit=unit,distance=d}
  end
  for _,player in ipairs(PlayerManager.GetAlive()) do
    for _,unit in player:GetUnits():Members() do
      local d=KS.distance(q,unit)
      if d>=0 and d<=radius then collect(unit,d) end
    end
  end
  KS.each(q:GetX(),q:GetY(),radius,function(tile,d)
    consider(tile:GetOwner())
    for _,unit in pairs(Units.GetUnitsInPlot(tile)) do collect(unit,d) end
  end)
  table.sort(hits,function(a,b)
    if a.owner==b.owner then return a.id<b.id end
    return a.owner<b.owner
  end)
  table.sort(targets)
  for _,id in ipairs(targets) do
    if not dip:HasMet(id) or not dip:CanDeclareWarOn(id,WarTypes.SURPRISE_WAR) then
      return targets,false
    end
  end
  return targets,true,hits
end
