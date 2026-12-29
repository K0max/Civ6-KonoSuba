-- All offsets are relative to the target hex. Keep visual timing out of gameplay RNG.
KS.impactTime=1.65
KS.effectDuration=2.85
local function ramp(t,start,duration)
  return math.max(0,math.min(1,(t-start)/duration))
end
local function ease(t)
  return 1-(1-t)^3
end
function KS.explosionFrame(t,draw)
  local hit=t-KS.impactTime
  local charge=ramp(t,0,1.45)
  local fade=1-ramp(hit,0,0.32)
  local rise=ease(ramp(t,0.24,1.05))
  local floor=320*ease(ramp(t,0,0.65))
  local sky=240*ease(ramp(t,0.24,0.75))
  local height=180*rise
  local pulse=1+0.05*math.sin(14*t)
  draw('Ground',0,0,floor,floor*0.48,fade)
  draw('Crown',0,-height,sky,sky*0.39,rise*fade)
  local radius=(175-135*charge)*pulse
  local burst=ease(ramp(hit,0,0.85))
  for i=1,18 do
    local angle=i*2.4+t*(1+i%3*0.35)
    local dist=radius*(1+i%4/5)
    local x,y,w,h,a
    if hit<0 then
      x=math.cos(angle)*dist
      y=math.sin(angle)*dist*0.45-height*(i%5)/5
      w=9+i%3*4; h=w; a=ramp(t,0,0.4)
    else
      angle=i*2.4
      dist=burst*(135+i%5*36)
      x=math.cos(angle)*dist
      y=math.sin(angle)*dist*0.55-300*hit+285*hit^2
      w=16+i%4*6; h=w*1.35; a=1-ramp(hit,0.3,0.85)
    end
    draw('Ember'..i,x,y,w,h,a)
  end
  local beam=ease(ramp(hit,-0.22,0.22))*height
  draw('Column',0,beam*0.5-height,45+180*ease(ramp(hit,0,0.1)),beam,fade*ramp(hit,-0.22,0.06))
  draw('Star',0,-height,165*charge*pulse,150*charge*pulse,fade)
  draw('Ray',0,-height,380*charge^3,12,fade*charge)
  local wave=680*burst
  draw('Shock',0,0,wave,wave*0.5,1-ramp(hit,0.1,0.7))
  local fire=ease(ramp(hit,0,0.36))
  for i=1,9 do
    local angle=i*2.4
    local size=(135+45*(i%3))*fire
    draw('Cloud'..i,math.cos(angle)*130*fire,math.sin(angle)*45*fire-(48+i%4*39)*burst,size,size*(1+0.8*burst),1-ramp(hit,0.18+i%3*0.09,0.66))
  end
  draw('Plume',0,-102*burst,330*fire,fire*(250+190*burst),1-ramp(hit,0.34,0.66))
  local core=580*ease(ramp(hit,0,0.18))
  draw('Core',0,-65*burst,core,core,1-ramp(hit,0.12,0.65))
  draw('Flash',0,0,790,68,ramp(hit,-0.03,0.03)*(1-ramp(hit,0,0.23)))
end
