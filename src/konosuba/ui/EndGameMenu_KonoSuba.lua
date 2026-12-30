-- EndGameMenu includes EndGameMenu_* after defining View and Resize.
-- PlayerPortrait is anchored outside the right edge of the 1024-wide panel.
-- Stock X=-420 places the left edge at center+92. With a 512-wide texture the
-- figure is centered at +348, inside both the blurb margin and a 1280-wide UI.
local originalView,originalResize=View,Resize
local portraits={}
for _,code in ipairs({'AQUA','MEGUMIN','DARKNESS','KAZUMA'}) do
  portraits['FALLBACK_NEUTRAL_'..code..'.dds']=code
end
local leader,texture
function View(data)
  leader=portraits[data.PlayerPortrait]
  texture=nil
  return originalView(data)
end

function Resize()
  originalResize()
  if not leader then return end
  local width,height=UIManager:GetScreenSizeVal()
  if width<1280 then return end -- respect the stock visibility threshold
  local tall=height>=1024
  local image=(tall and 'KS_Setup_' or 'KS_Result_')..leader..'.dds'
  local portrait=Controls.PlayerPortrait
  if texture~=image then
    portrait:SetTexture(image)
    texture=image
    print('[KonoSuba] EndGameMenu portrait '..image..' at '..width..'x'..height)
  end
  local inset=math.floor((height-(tall and 1024 or 720))/2)
  portrait:SetOffsetVal(-420,inset)
  portrait:ReprocessAnchoring()
end
