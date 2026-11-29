    // Four wind-wave components per wavelength band; randomized headings,
    // wavelengths and phases prevent one train of long parallel stripes.
    for(int band=0;band<7;band++){
        if(band>2 && waterQuality==0) break;
        for(int sub=0;sub<4;sub++){
            float f=float(band*4+sub);
            float k=pow(1.91,float(band))*.32*mix(.78,1.25,fract(.31+f*.754877666));
            float angle=.34+mix(-1.05,1.05,fract(.12+f*.618033989));
            vec2 dir=vec2(cos(angle),sin(angle));
            float fade=1.-smoothstep(.24,1.5,k*t*.0012/max(.04,abs(dot(rd,radial))));
            float phase=dot(xy,dir)*k-seconds*sqrt(9.81*k)+6.283185*fract(f*.569840296);
            phase+=2.5*noise(xy*k*.11+vec2(3.7*f,-9.3*f));
            slopes+=dir*cos(phase)*(.038-.003*float(band))*fade;
            crest+=.5*sin(phase)*fade/(2.+float(band));
        }
    }
