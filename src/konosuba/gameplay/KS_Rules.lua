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
function KS.range(spotter,lens,overcharge) return (spotter and 24 or 12)+(lens and 6 or 0)+(overcharge and 6 or 0) end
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
function KS.aim(p,city,target,cat)
  local spot=cat and KS.prop(p,'CHOMUSUKE_STAGE')>=3 and KS.distance(cat,target)<=3
  local lens=string.find(p:GetProperty('AXEL_OWNED_RELICS') or '','RELIC_MEGUMIN_EYEPATCH',1,true)
  local over=p:GetProperty('MEGUMIN_OVERCHARGE')==true
  return KS.distance(city,target)<=KS.range(spot,lens,over) and PlayersVisibility[p:GetID()]:IsVisible(target:GetX(),target:GetY())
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
function KS.blastWars(p,q)
  local dip=p:GetDiplomacy()
  local seen,targets={},{}
  local function consider(id)
    if id<0 or id==p:GetID() or seen[id] then return end
    seen[id]=true
    local other=Players[id]
    if not other or not (other:IsMajor() or other:IsMinor()) or dip:IsAtWarWith(id) then return end
    if p.GetTeam and p:GetTeam()==other:GetTeam() then return end
    table.insert(targets,id)
  end
  KS.each(q:GetX(),q:GetY(),3,function(tile)
    consider(tile:GetOwner())
    for _,unit in ipairs(Units.GetUnitsInPlot(tile)) do consider(unit:GetOwner()) end
  end)
  table.sort(targets)
  for _,id in ipairs(targets) do
    if not dip:HasMet(id) or not dip:CanDeclareWarOn(id,WarTypes.SURPRISE_WAR) then
      return targets,false
    end
  end
  return targets,true
end
