local F=KS
local stages={
  {'SKIRMISHER','TECH_MACHINERY'},
  {'RANGER','TECH_RIFLING'},
  {'SPEC_OPS','TECH_PLASTICS'}
}
local birth={[GameInfo.Units.UNIT_AXEL_THIEF.Index]=0}
for n,stage in ipairs(stages) do
  local unit=GameInfo.Units['UNIT_AXEL_THIEF_'..stage[1]]
  if unit then birth[unit.Index]=n end
end
function F.isThief(u) return birth[u:GetType()]~=nil end

local function level(p)
  local techs=p:GetTechs()
  for n=#stages,1,-1 do
    if techs:HasTech(GameInfo.Technologies[stages[n][2]].Index) then return n end
  end
  return 0
end

local function grant(a,key)
  local name='ABILITY_KS_THIEF_'..key
  if a:GetAbilityCount(name)==0 then a:ChangeAbilityCount(name,1) end
end

local function grow(u,current)
  local start=birth[u:GetType()]
  if not start then return end
  local a=u:GetAbility()
  -- Count only transitions after recruitment. This also handles skipped techs and loaded saves.
  for i=start+1,current do
    local key=stages[i][1]
    if a:GetAbilityCount('ABILITY_KS_THIEF_'..key)==0 then
      local before=u:GetRangedCombat()
      grant(a,key)
      -- Avoid double counting any base strength already included in the ranged stat.
      grant(a,key..(u:GetRangedCombat()>before and '_REMAINDER' or '_ATTACK'))
    end
  end
  if current==#stages or start==#stages then
    if start<#stages then grant(a,'RANGE') end
    grant(a,'PARADROP')
  end
end

local function sync(id)
  if not F.role(id) then return end
  local p=Players[id]
  local current=level(p)
  for _,u in p:GetUnits():Members() do grow(u,current) end
end
F.on(Events.ResearchCompleted,'thief_research',sync)
F.on(Events.PlayerTurnActivated,'thief_turn',sync)
F.on(Events.UnitAddedToMap,'thief_created',function(id,uid)
  if not F.role(id) then return end
  local p=Players[id]
  local u=p:GetUnits():FindID(uid)
  if u and F.isThief(u) then grow(u,level(p)) end
end)
