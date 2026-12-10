* R0 target weight: 1000
* Total bus currents. All times in ps; amplitudes in uA.
* 15: initialize all cells to 0. WL and BL negative. SE silent.
* 65: write R0C0=1; 115: R1C1=1; 165: R2C2=1; 215: R3C3=1.
* 265: read X=1000 (R0 only); 350: stop. Unselected buses remain connected.
I_WL_R0 0 WL_R0 PWL(0 0 15p 0 16p -400u 25p -400u 26p 0 65p 0 66p 400u 75p 400u 76p 0 350p 0)
I_WL_R1 0 WL_R1 PWL(0 0 15p 0 16p -400u 25p -400u 26p 0 115p 0 116p 400u 125p 400u 126p 0 350p 0)
I_WL_R2 0 WL_R2 PWL(0 0 15p 0 16p -400u 25p -400u 26p 0 165p 0 166p 400u 175p 400u 176p 0 350p 0)
I_WL_R3 0 WL_R3 PWL(0 0 15p 0 16p -400u 25p -400u 26p 0 215p 0 216p 400u 225p 400u 226p 0 350p 0)
I_BL_C0 0 BL_C0 PWL(0 0 15p 0 16p -400u 25p -400u 26p 0 65p 0 66p 400u 75p 400u 76p 0 350p 0)
I_BL_C1 0 BL_C1 PWL(0 0 15p 0 16p -400u 25p -400u 26p 0 115p 0 116p 400u 125p 400u 126p 0 350p 0)
I_BL_C2 0 BL_C2 PWL(0 0 15p 0 16p -400u 25p -400u 26p 0 165p 0 166p 400u 175p 400u 176p 0 350p 0)
I_BL_C3 0 BL_C3 PWL(0 0 15p 0 16p -400u 25p -400u 26p 0 215p 0 216p 400u 225p 400u 226p 0 350p 0)
I_SE_R0 0 SE_R0 PWL(0 0 265p 0 266p 480u 271p 480u 272p 0 350p 0)
I_SE_R1 0 SE_R1 PWL(0 0 350p 0)
I_SE_R2 0 SE_R2 PWL(0 0 350p 0)
I_SE_R3 0 SE_R3 PWL(0 0 350p 0)
