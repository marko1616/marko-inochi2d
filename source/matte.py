# Remove baked grey paper from boundary pixels; only the source-body matte.
# Estimate a solid local contour colour from the neighbouring ink, then solve
# observed = coverage*ink + (1-coverage)*paper rather than whitening the alpha.
def decontaminate(body,source):
 rgb=source.astype(np.float32);bg=np.median(rgb[:,:50],axis=1)[:,None,:];v=rgb-bg
 dist=np.sqrt(np.sum(v*v,axis=2))
 region=cv2.dilate((body[:,:,3]<24).astype('uint8'),np.ones((7,7),'uint8')).astype(bool)&(body[:,:,3]>0)
 region[:306]=False
 peak=cv2.dilate(dist,np.ones((5,5),'uint8'))
 t=np.clip(dist/np.maximum(peak,1),0,1)
 cov=np.minimum(body[:,:,3]/255.,t)
 idx=region&(t<.94)
 # This changes only partially covered outer samples. Leave real fabric/ink inside untouched.
 linear=bg+v/np.maximum(t[:,:,None],.04)
 body[:,:,:3][idx]=np.clip(linear[idx],0,255).round().astype('uint8')
 body[:,:,3][idx]=np.round(cov[idx]*255).astype('uint8')
