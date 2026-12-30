-- Retain the stock screen and its event handlers. Both item loops use the same
-- template, but only the second forces the icon to 38 px at a fixed origin.
include("LoadScreen")

local leaderTraits=GetLeaderUniqueTraits
local civTraits=GetCivilizationUniqueTraits
local leaderBuildings

local function appendItem(units,item)
  if item.Type=='DISTRICT_ADVENTURERS_GUILD' or item.Type=='DISTRICT_AXEL_TAVERN'
      or item.Type=='DISTRICT_AXIS_CHURCH' then
    item.Description='LOC_KS_LOADING_'..item.Type
  end
  table.insert(units,item)
end

function GetLeaderUniqueTraits(...)
  local abilities,units,buildings=leaderTraits(...)
  leaderBuildings=buildings
  return abilities,units,buildings
end

function GetCivilizationUniqueTraits(civ,...)
  local abilities,units,buildings=civTraits(civ,...)
  local first=leaderBuildings
  leaderBuildings=nil
  -- Production templates share one identity on the loading screen, including non-Axel mages.
  local seen={}
  local families={
    UNIT_AXEL_THIEF='thief',UNIT_AXEL_THIEF_SKIRMISHER='thief',
    UNIT_AXEL_THIEF_RANGER='thief',UNIT_AXEL_THIEF_SPEC_OPS='thief',
    UNIT_CRIMSON_MAGE_I='mage',UNIT_CRIMSON_MAGE_II='mage',UNIT_CRIMSON_MAGE='mage'
  }
  local unique={}
  for _,item in ipairs(units or {}) do
    local family=families[item.Type]
    if not family or not seen[family] then unique[#unique+1]=item end
    if family then seen[family]=true end
  end
  if units then units=unique end
  if civ~='CIVILIZATION_AXEL' or not units or not buildings then
    return abilities,units,buildings
  end
  -- The stock caller already holds the leader lists. Keep its original order:
  -- leader units, civ units, leader buildings, civ buildings and districts.
  if first then
    for _,item in ipairs(first) do appendItem(units,item) end
    for i=#first,1,-1 do first[i]=nil end
  end
  for _,item in ipairs(buildings) do appendItem(units,item) end
  return abilities,units,{}
end
