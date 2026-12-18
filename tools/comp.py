from PIL import Image
import json,math,sys
m=json.load(open('meta.json'));R=400/math.sqrt(3)
def comp(lay,sy_lay,dy_fix,out,ox=620,oy=430,W=1600,H=1150,blend=None):
    cv=Image.new('RGBA',(W,H),(240,216,160,255))
    for name,q,r in sorted(lay,key=lambda t:(t[2],t[1])):
        f=(blend or '')+name+'.png'
        im=Image.open(f);x=R*math.sqrt(3)*(q+r/2)+ox;y=R*1.5*sy_lay*r+oy
        cv.alpha_composite(im,(round(x-m[name]['ax']),round(y-m[name]['ay']+dy_fix)))
    cv.convert('RGB').save(out,quality=86)
lay=[('steppe',0,-1),('oase',1,-1),('fels',2,-1),('grasland',-1,0),('fluss',0,0),('wueste',1,0),('steppe',2,0),('oase',-1,1),('wueste',0,1),('grasland',1,1)]
if __name__=='__main__':
    for s in [.62,.68]: comp(lay,s,0,f'test_{s}.jpg')
