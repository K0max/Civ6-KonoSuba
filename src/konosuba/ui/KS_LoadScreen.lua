-- Retain the stock screen and its event handlers. Both item loops use the same
-- template, but only the second forces the icon to 38 px at a fixed origin.
include("LoadScreen")

local leaderTraits=GetLeaderUniqueTraits
local civTraits=GetCivilizationUniqueTraits
local leaderBuildings

function GetLeaderUniqueTraits(...)
  local abilities,units,buildings=leaderTraits(...)
  leaderBuildings=buildings
  return abilities,units,buildings
end

function GetCivilizationUniqueTraits(civ,...)
  local abilities,units,buildings=civTraits(civ,...)
  local first=leaderBuildings
  leaderBuildings=nil
  if civ~='CIVILIZATION_AXEL' or not units or not buildings then
    return abilities,units,buildings
  end
  -- The stock caller already holds the leader lists. Keep its original order:
  -- leader units, civ units, leader buildings, civ buildings and districts.
  if first then
    for _,item in ipairs(first) do table.insert(units,item) end
    for i=#first,1,-1 do first[i]=nil end
  end
  for _,item in ipairs(buildings) do table.insert(units,item) end
  return abilities,units,{}
end
