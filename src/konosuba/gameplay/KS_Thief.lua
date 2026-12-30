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

local mageStages={{'FIELD_CANNON','TECH_BALLISTICS'},{'MACHINE_GUN','TECH_ADVANCED_BALLISTICS'}}
local mageBirth={[GameInfo.Units.UNIT_CRIMSON_MAGE_I.Index]=0,
  [GameInfo.Units.UNIT_CRIMSON_MAGE_II.Index]=1,[GameInfo.Units.UNIT_CRIMSON_MAGE.Index]=2}
function F.isMage(u) return mageBirth[u:GetType()]~=nil end

local function level(p,stages)
  local techs=p:GetTechs()
  for n=#stages,1,-1 do
    if techs:HasTech(GameInfo.Technologies[stages[n][2]].Index) then return n end
  end
  return 0
end

local function grant(a,name)
  if a:GetAbilityCount(name)==0 then a:ChangeAbilityCount(name,1) end
end

local function grow(p,u)
  local mage=F.isMage(u)
  local start=(mage and mageBirth or birth)[u:GetType()]
  if not start then return end
  local line=mage and mageStages or stages
  local prefix=mage and 'ABILITY_KS_MAGE_' or 'ABILITY_KS_THIEF_'
  local current=level(p,line)
  local a=u:GetAbility()
  -- Count only transitions after recruitment. This also handles skipped techs and loaded saves.
  for i=start+1,current do
    local key=prefix..line[i][1]
    if a:GetAbilityCount(key)==0 then
      local before=u:GetRangedCombat()
      grant(a,key)
      -- Avoid double counting any base strength already included in the ranged stat.
      grant(a,key..(u:GetRangedCombat()>before and '_REMAINDER' or '_ATTACK'))
    end
  end
  if not mage and (current==#stages or start==#stages) then
    if start<#stages then grant(a,prefix..'RANGE') end
    grant(a,prefix..'PARADROP')
  end
end

local function sync(id)
  local p=Players[id]
  if not p then return end
  for _,u in p:GetUnits():Members() do grow(p,u) end
end
F.on(Events.ResearchCompleted,'unit_growth_research',sync)
F.on(Events.PlayerTurnActivated,'unit_growth_turn',sync)
F.on(Events.UnitAddedToMap,'unit_growth_created',function(id,uid)
  local p=Players[id]
  local u=p and p:GetUnits():FindID(uid)
  if u then grow(p,u) end
end)
