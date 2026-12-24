from kit import *
c=seamless('#F6EEE3','#E9DCC9',horizon=0.74,soft=0.12); c=pool(c,0.62,0.40,0.55,1.10); c=paper(c,0.010); c=vignette(c,0.10)
c=floating(c,'aura_cap',820,960,1150,-16,floor_y=1720,shadow=0.30)
save(c,'../test/t1.jpg')
c=seamless('#E3ECEE','#C9D8DD',horizon=0.74,soft=0.12); c=pool(c,0.62,0.40,0.55,1.10); c=paper(c,0.010); c=vignette(c,0.10)
c=standing(c,'bloom_open',1050,1640,1100,0,shadow=0.40,blur=7)
c=standing(c,'bloom_cap',640,1760,1250,0,shadow=0.45)
save(c,'../test/t2.jpg')
