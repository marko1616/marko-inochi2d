# Integrate the vector study into the Front silhouette, not the camera render.
# The editable SVG defines the colour planes; masks only locate and protect
# existing outlines. No denoising or colour filtering on the underlying art.
def paint_inseams(plate):
    import resvg_py
    x0,y0=206,605
    svg=Path('trouser_inseams.svg').read_text()
    rgba=np.asarray(Image.open(BytesIO(resvg_py.svg_to_bytes(svg_string=svg, zoom=3))).convert('RGBA').resize((232,282),Image.Resampling.LANCZOS))
    roi=plate[y0:y0+282,x0:x0+232]
    Y,X=np.mgrid[y0:y0+282,x0:x0+232]
    def soft(a,b,v):
        t=np.clip((v-a)/(b-a),0.,1.);return t*t*(3-2*t)
    # irregular outer banks follow the plane of each inside thigh/shin; upper
    # and lower stops avoid the original coat casting and trouser ribbing.
    left=np.interp(Y,[605,635,655,680,720,755,778,795,812,828,846,867],[314,312,295,278,279,277,267,249,250,261,280,290])
    right=np.interp(Y,[605,635,655,680,720,755,778,795,812,828,846,867],[330,331,349,369,363,364,378,395,389,369,350,348])
    side=np.where(X<322,soft(left-4,left+11,X),1-soft(right-11,right+4,X))
    top=647+9*np.clip((abs(X-322)-12)/23,0,1)
    vert=soft(top,top+16,Y)*(1-soft(836,853,Y))
    # Keep the crotch seam where the original dark separation becomes an
    # actual transparent opening, and preserve both antialiased contours.
    inseam=soft(1.6,5.0,abs(X-321.5))
    dist=cv2.distanceTransform((roi[:,:,3]>230).astype('uint8'),cv2.DIST_L2,5)
    alpha=side*vert*inseam*soft(.8,4,dist)*rgba[:,:,3]/255.
    roi[:,:,:3]=np.rint(roi[:,:,:3]*(1-alpha[:,:,None])+rgba[:,:,:3]*alpha[:,:,None]).astype('uint8')
