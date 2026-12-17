"""Make a unique square thumbnail for a game.
usage: python3 tools/thumb.py <source image> <slug> [out_dir]
Outputs <slug>.webp (512), <slug>-141.webp, <slug>-90.webp
Changes vs source: random zoom/crop (seeded by slug), color grade toward the site's ocean palette,
soft vignette, branded foam wave along the bottom edge, small sun badge. Metadata stripped.
"""
import sys, os, hashlib, cv2, numpy as np
def make(src, slug, out='rs/imgs'):
    rnd=np.random.default_rng(int(hashlib.md5(slug.encode()).hexdigest()[:8],16))
    im=cv2.imread(src, cv2.IMREAD_UNCHANGED)
    if im is None: raise SystemExit('cannot read '+src)
    if im.ndim==2: im=cv2.cvtColor(im,cv2.COLOR_GRAY2BGR)
    if im.shape[2]==4:  # flatten alpha on deep blue
        a=im[:,:,3:]/255.0; im=(im[:,:,:3]*a+np.array([60,30,8])*(1-a)).astype(np.uint8)
    h,w=im.shape[:2]; s=min(h,w)
    z=rnd.uniform(0.93,0.97)                # crop 93-97% of the short side
    cs=int(s*z); x0=int(rnd.uniform(.25,.75)*(w-cs)); y0=int(rnd.uniform(.25,.75)*(h-cs))
    im=cv2.resize(im[y0:y0+cs,x0:x0+cs],(512,512),interpolation=cv2.INTER_AREA if cs>512 else cv2.INTER_CUBIC)
    if rnd.random()<0.5: pass
    # grade: saturation + contrast + slight teal split-tone
    hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV).astype(np.int16)
    hsv[:,:,0]=(hsv[:,:,0]+int(rnd.integers(-3,4)))%180
    hsv[:,:,1]=np.clip(hsv[:,:,1]*rnd.uniform(1.08,1.18),0,255)
    im=cv2.cvtColor(hsv.astype(np.uint8),cv2.COLOR_HSV2BGR)
    lut=np.clip((np.arange(256)-128)*rnd.uniform(1.04,1.10)+128+rnd.uniform(-4,6),0,255).astype(np.uint8)
    im=cv2.LUT(im,lut)
    tint=np.full_like(im,(120,80,10)); im=cv2.addWeighted(im,0.93,tint,0.07,0)
    # vignette
    yy,xx=np.mgrid[0:512,0:512]; d=np.sqrt((xx-256)**2+(yy-256)**2)/362
    v=(1-0.28*np.clip(d-0.45,0,1)/0.55)[...,None]; im=(im*v).astype(np.uint8)
    # foam wave band at bottom
    ph=rnd.uniform(0,6.28); amp=rnd.uniform(4,7); base=rnd.integers(486,492)
    xs=np.arange(512); top=(base+amp*np.sin(xs/512*2*np.pi*1.5+ph)).astype(int)
    mask=np.zeros((512,512),np.uint8); pts=np.vstack([np.c_[xs,top],[[511,511],[0,511]]]).astype(np.int32)
    cv2.fillPoly(mask,[pts],255,lineType=cv2.LINE_AA)
    band=np.zeros_like(im); band[:]=(190,120,10)   # ocean blue (BGR)
    m=(mask/255.0)[...,None]; im=(im*(1-m*0.9)+band*m*0.9).astype(np.uint8)
    cv2.polylines(im,[np.c_[xs,top].astype(np.int32)],False,(255,250,235),5,cv2.LINE_AA)
    os.makedirs(out,exist_ok=True)
    for size,suf in ((512,''),(141,'-141'),(90,'-90')):
        r=im if size==512 else cv2.resize(im,(size,size),interpolation=cv2.INTER_AREA)
        cv2.imwrite(f'{out}/{slug}{suf}.webp',r,[cv2.IMWRITE_WEBP_QUALITY,82])
    return f'{slug}.webp'
if __name__=='__main__':
    make(sys.argv[1],sys.argv[2],*(sys.argv[3:4]))
