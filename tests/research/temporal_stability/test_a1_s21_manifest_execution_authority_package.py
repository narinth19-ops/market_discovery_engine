"""RED contract for the approved narrow A1 S21 authority-package schema."""

from __future__ import annotations

import base64
import copy
import hashlib
import json
import math
import re
import zlib
from pathlib import Path
from typing import Any

import pytest

from src.research.temporal_stability.source_contract_registry import (
    get_contract_version,
    get_future_package_contract_authority,
    get_source_contract,
)


ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results"
PACKAGE_PREFIX = (
    "generation_2_temporal_stability_"
    "a1_s21_manifest_execution_authority_v1_ff5c553_"
)
PACKAGE_SUFFIX = re.compile(r"^[0-9a-f]{8}$")
PACKAGE_NAMESPACE = "MDE_A1_S21_MANIFEST_EXECUTION_AUTHORITY_PACKAGE_V1"
PRODUCTION_REGISTRY = (
    ROOT / "src/research/temporal_stability/source_contract_registry.py"
)
A1_AUTHORITY = (
    RESULTS
    / "generation_2_temporal_stability_a1_authoritative_source_contract_44bd7ded"
    / "authoritative_source_contract.json"
)
R5_BRIDGE = (
    RESULTS
    / "generation_2_temporal_stability_reconciliation_semantics_closure_r5_ff5c553_1b8ed232"
    / "a7_manifest_bridge_closure.json"
)
S13_AUTHORITY = (
    RESULTS
    / "generation_2_temporal_stability_preregistration_r3_complete_ff5c553_cf0b99aa"
    / "preregistration_contract.json"
)

# Exact approved v2 RED projection.  It is compressed only to keep this test source
# reviewable; decoding is deterministic and performs no filesystem lookup.
_APPROVED_V2_B85 = (
    b"c-rlKX?NSmmFQo=(aVSA9m&SV&7R~Oih^vmDUuH)-R;SEFjxu_Vr~PFvXwsm@9$P&2MSyPnUv~F(iVY2)!p~{^Fm**9u}^%deUb4"
    b"+_90j(meA4&Gd_Re_mMY<<v3t71F+;Cr?`<cjl~C$hvrE>r)S1UZ5W<SJ#&A0)ARKi1tYQ<Hfsw{&}IhuKuJsD>RF~Gha`qmlx)A"
    b";UP<V)Te8tEnLl7%yegtck#`c!*UnOAMMWg;_`w#aq&+0d3oVjXuiUGU+VA$(^={(X94eA^ao?Dd!zKn-SHRgT4}4@{s(yVU*2M_"
    b"t)7<f`bD=tRz4^y{B^F+@E`o`XphMC@FMVc00!(Ry-obTx-mu3`4+C_%=Ia3=<>ov|GRcveE5~ShTpu!+BM-c-{;7MFARR~E2?&*"
    b"bh@MNps%UQP*p~-$@Uoj+3xvgb1ZTQ&0XV<0EBgO#reSDe3-oF<_peTAlJnE{CRoGKwawQH~k(R4ps3Sp{gpK!QF5&R&KOmyYs32"
    b"LDAYDKB&rv_E?EPcyT1GN8{j+8Bm97?hk9}1yC@4>qx-%C%s+*tN;yUBF}@5?+;=hiV=k6lY;QYSOw|?B5kYV?k#{(gAb`+w9mrD"
    b"u7KCZN?!|?!Ebk!k=7n{x?OFc-hd=H5*KY%ZGVZ80SmcUlk82}wO<7IuaN?L0w7xWOaIJkn!J>xP}&wk3_$~54AyrrmfDl?$AO9g"
    b"eAn)GZ<W#5N3XY9xEOxOb>LY44pA~0-!`@WK)W8?Y2)7q+6d$qh^+oi2nnrss}aoizG#EKqTO}@IPgb|=-8HU(W8S;awfLK#oY}^"
    b"Xh9o^f))cT6y2)wnb1Vp0y_p5*%dQ5PQi*38Bp^;jo8^-fRurw91h=?U}Gf3MI=>~Ka|ddNXWbd0f}3Yv4{WZ!9URcn2;HzSKzPI"
    b"m<?UA4P8Gi8#?B8Rk>AErQcEZF`#3pV}mBL2qNf!Mtji3TK!#9GLU83sKJYfH+0#oH3THc4VmW+5!H1=Y}PEvG#iatO^`*wmaK+Y"
    b"GkKvVHCvJ`UR-7k4quLaPykrIX(xg;e>WVcV9<@m?dxt2pQ;_3MDWySMH>w!Dx9%1=wrJdAHYLXWP&{zE}MA*XeIejC`3Ve;=>1w"
    b"hOL?4zct%IQ@l=2+YlUVfRWggYPGu15_BH5>b%`Bg{IIjr6ylPx@3cxw56uR+q!Hc(KKpSt7Qptvo6XtOSA<3P#6JyfpgylA?-h;"
    b"N))L4{&CP#V&y;qiBI?uM5GcRq8q3#8+HRVP)n~j8kR2AQ4@Y?h>eCI)%3c_H%+0YH!VS^8Fs713k}(nkp!gHBx;2Uk#-~2eAjCC"
    b"29#W<HyBM+rHqqPXu(3Bb3c#I{k2@j5>|k<w4?`PBlwefh_l%^EeUm_jJhBC;KU6l39#(r<kMCFN55p}K0vWEU#?dnDIetQH%|-x"
    b"qsjFMpx_&aI5eo<>=$Ceet2Syvf+*;$~V{tjvzc~-rDeB;q~eu^QZL!%pbh%BO!b}0EyS`$1uL1E)0FD>4LVNn-BW@9v$NF^Dh9p"
    b"V(HH58rGVj5`0tPB}7y}+=CgaDmSHvs~VbH*SwX!S|1>jg_jUmA%`kkG<c?iSF;^c^CiOpz?B$q>A+pO3u|qXLpihM6wP35|BU8T"
    b"2dQz06qXsV>A*%mkh#WIeQBURskBWlUZ0CKZ;F%BB6gI#&*n(UW;dnSfZk~0(QT6rYBi$?XaZ~(zS~AFg_*1{A+s@)rQUY5W}{it"
    b"e(Q`hoQ}t)^sqM>rP5b^;>rR7!|v#lcJJ!5neLK=RrJTjeEJlUA0Wtfeqf6Z0Rj3O7ByhV<-!FZ0#FQRiZKJ=^h6=9s_{>YACIy3"
    b"C}_4_Gix<TBh=%qrz;O|I)!x~qsW)Hw&9aN4yzS%@zMVKpZrxzzp}sn+5GtzynjN_F)e5Y(5ExM_wX@d?80{NA6SrSTSz6vg%JWD"
    b"w?eOB)on?x^LD*%8=_^l?0QSo4Wri3>kZSEYO+ypNK&gI%B{MAYBJ(wzHYRd0PUL55(<MYeyZViGM=bP9CwM1PK~UT7<<_UqDYKw"
    b"g^*RV>Vnv`4P-a#x-IDqyJfX%f??~Hj4Y8CMHz?dq(-f-3!>C$2_k9;Exp#VnoXk+LIG$Z$_f)N8|bGhz_>Nda2*SzAch4fRU1D5"
    b"%=<tRX@te!ZWA6Lc@}dM{@Z`X10e{IG(8O~t+k6Z_(~`_1fvO%lf<_mmLp>Iw-7%52CHohyKp-`I<QfHe0(qxJKK<7MJ%%2&_1_&"
    b"-J3S9wTd`ntSU+cVaeL|up|(GCrH~M@fzdQv7QEC%+Zum-r=pyoX{1wsw`PI>z2uzl2n&%5FtQgNEUfpG9|;VqgG4gLDKMzI*)9N"
    b"Z#HGSVc9jI(cmSKugNDNbj2M(7y&2}xm)4GBg3l60%#gZ6ivk2f(hE3HwD8mL178JW$HHQD&1_@HZmolDcXiy(;IrLA=wS_SBl)d"
    b"!IClpchE<MC`qO)n@ydtnbd08prqm8yaalvA=|cS$hy!n1imGkNYHIw7U3t+ZUQu0XbbT~R5Mc4E{LiB^x5v&wGuHAvGE8>#&Yg4"
    b"V}%b92u<(t2_9zHVEWj;!m0sW$|p17lg$<uni4;9tf;u;tMgImd>RhA{V^EQy)TrSwX9DW6>%YFrr#$Vu?4pOK@f2HVsxUpIA3&d"
    b"#?y*;GcJNPywG33wto9}tvC2xQ9JFCqJ32U(CTvR894KhU7|e%{t(3v4!lKxcM3v4U`y<|f?{3+P#+O-f^iwz#o+ok1?0h`-~E3R"
    b"C8&M;q<k5{2Esr)C?It}ihpmhW{M(fu?IbB-{La6Ftkb1=U<cVc>pv(GDhOmhV6lacJYpfhvqAEkFe1E;mp>6#1_wk&D0WW*l=&P"
    b"gv2Ax+<)XM|I9a(aDTwZXkY!Oe)VtdYw#c7a%f-w?_UV`{{<8Yz=%L_+Z(hoHTMVo+it%*#@co;0m8V|)OP<v>SRFw{`oPGf<Ht+"
    b"gMZ&lhP`eF!^;2n^_Q`NVL67s<8?<0{!(W$8V~L?ANDB-2fzj3xwc6hKpa2-v|`7Zc$Xwn5(Y>D7b}n(B&2{z?v1scExo^jOj(h7"
    b"#lMg7a~=Yc#>C<M{jWf^GyT$BOc(RNU7|U$%5-proxk4_8q=rK#dq-b=l;L{_6AHO;Gw@x#<y3^zhSWjfc|DJzR!sP2reJyi2uX2"
    b"1r9_9cNZ`Kr-XhZ*ABUZ8~WtTb$s*gzvllnzv6NMhIicm{F(dX&;Ln28%T)clfj>Y=Qe~R;3X`J$a9ns0{o0&OMWhjCE)KC{pN2V"
    b"A-w00@Lh1n@k^9H`_JcM5%4tOaeuW$-~xUKBjv$Siy{`$^CTvA2V{7s06qJ!ML~=WPm#daJ@M(`bXb@Z&)irnrbwRy)o1~KlGXtt"
    b"O#;aPoRQ$2R0(bTY?fo}=|W${KZndYb3D(P-)mt&EiAQ7taR5MjWA~p)xl6viTau2fCVP&^f$9yyI2Er*_w+%o<Gf`pOJ4sweI2`"
    b"pTt|au&Mabh>_u`_59l$^GAN8lm4gv;P-yK(Vq$R6H-JvW|z_^7qnvK@R!iX^43@uKE0XYV3oaI;lD+OX+*BkI^pZvpTs1NNtBRR"
    b"=C$w?Th}jskh*-_-IX$t!nb#PjJk9|m@5cE?e-L9;jif+1CD-qK1UMnF{e7vbNEWaGU<KM+GEfer27WATj?mH(Ljy+Zt^G!48_2T"
    b"B*DFvwiV8Q{o9)jNZ!XYem#MspE>$H6!!bT_r-^uex@SswnNe!o@>6vcCzl84{!59rnf;RC0flz_YR2Tr#H)|i`;r~$Vf&l6Il%;"
    b"+I&MaMai_977$~-A%MHYHziA`i4DWBOw*F!CtIw`q9}m}UKi_z*pi9I22>exJ~>sw+CHqY!-RJnqH}=aL*ps3og&lelb^W>-`i5j"
    b"eckQfU}JJqqO9BR^d>jT%`b2En4|C99H6lHP7KKCgIqG>RFn+!)i4*HlBC1nQQZRr|G>m!jFBP9nILOKNT?g9vm!JEeEJ`CnFFgC"
    b"xh8y=dw{Kh_y@md`VS7yu1~qug2SQF*>a8DMc^F!3jHvrYb&|=jp$PT@X-Y>dG9u<6Lv%1;mwuX>mQO#5$!+X&fq&V6uM}(ctjjd"
    b"Q*o;Y$Kwb~U2>)l)*C2D?AX8$2w;cdjbSC!{D-_tF7Ws-IX|_<1-Q86g6(oXg%AYz&^?kI6ujPW;W^kK?gqAEObo&S+*W!U(Ds6g"
    b"og@dh0c&{ce<gtW8wWT8qxq5}|MWraal$2c?YjtE=yIP2@Q<&=k`I@5!8f-^y<Y?TwlE^6=mY@jrgRa`RhFP>0zf%d70oM=dmp&`"
    b"I9w6Jo;bLi{{k23^PP1L7VbU>j)Zb|He0Xo0VA!iMuuVxZk7n&#j4zw7^8q(uI|-M;2=Ym#XU5|q`JKe$aWY1Mso_CK5e2&=f@QR"
    b"2p0w&xG0{$>2r%C)j;n#1VDNM>8?+8*H@756EX;_?#1*Gd7zR_L~JS2+{`8Vm#Y@!Vi|(Gywck3EfK2!t%2bo_mONgl#+k}a9RM8"
    b"9MQJw1WdNO6iXZ+-^D8Adl{1F^`xYZl`ZKI6{RMw97(gin<UCVa$!7(OYLn>$+IvpJ-&|><818(_IJwriM|>Oo|OL<6|jNO3PbSV"
    b"UM;?@mnWiRUrp-11ZvO5EGwh;)*kfkZz?8xM(D4z2BSRs4nw|`k@pTwR5|(%HuWpW+gW*>f9jaaB8Vhc^uO6Up5STm(`!F0HC($("
    b"SRm=N;y{Ns>32TjJpWB7dP5s+j5`-QK>}vOsElpRq&vF4Vf1Vn?X&z2utd<oSghxk4r0fz0^Htfuv&aWeyf4)BE+r0E5IU)1X@e-"
    b"2m+%vfugOg9tFV7wRhk&fcNC#&BfdqSMgQR5*7eEW(>eA{=bdUg^cZw)9l1`^X-2e9>p7Z&jo4fvV&_CVqm#8ra{6Jd@>i6goo|H"
    b"&bIKj-AJGzr2JO~e{lDw$kn{{ayfNiGv$DPd$7~io#|B|Lo!hYzclDX`2mDvpgF>%Pbc1J!gR7M2X9!PY9yP3Z3^1>x1e;9Uasip"
    b"fnY~|UL#%n5t(Gkn!3o0Nmx`QE9B>ha3M@=U!><IL~G<q5w~WtVgjL<I62B}_j=l>`-gVhReCq0i@17HGZr)IguLMAMDB;y5tUqt"
    b"6sGw_IHWi&`I}#EI7i>7&KyNGhh^A%IW$nry9nr!>$c6f+aAFtirXhjiowPCj}>e36`Ef~p+Vom1I7Uhz?|y1Mm7G;4;04GK^~`j"
    b"9IUD17XawMKzI`&tltwZ2A1$h@-;`hglFd@0qU2a#&%#SoH~k1=eqMp-F5V=hZDzg!!E%H{&CO_*9k09?unG<!u@?-?vdi2m+XVt"
    b"sATqmd_!WO0?G(F#cMlBFl9-1)ahc{z3q0iZvS&z?Y4LEO}0n1!-9?k?fPfrG6hkaJ(LUyhXL&%L`ohD!=r(Apa!wy7EKF*sBog{"
    b"EWb7|EYH*W?YpQl7k*8)G8UE@`@!{`sh?^IE&d9inm+oJjWuUeM%h?%HrAYtWMpH_*;sQn)_nU|^MWArsTmS|*!SHK*N_l89S=S!"
    b"{qv|?JxNvfLHUCaY-Fhho_#cXqb~cyH_C%=mBpne2;&UFrp)*<0Gm!*y$-WsI2d*Py0K)#RT;HF71nYd0!O^fsIq6iSdp;iWg@Qm"
    b"4~{?91nW=kLJN$<6RDMU*@WuXGD<j8N!!;kgFI*o9;g~NRJH3bWp-a=a@^-Ka(uTjWK;!`6@D@MW{E2Un+;R9QW^FV#%|Hq4oSdo"
    b"@*`BUo|DA`$Zy?Uv;uA+C4(SHoNh&!IQXI9TwgQWiU*CcD{Po;$gZ$qSJ<#CY}gex><SweFJ)KQuq$lX6*lY&8+L^ayTXQDVZ*Ml"
    b"VOQ9&D{R;mHtY%;c7+YQ!iHU8!>+JlSJ<#CY@YE7o4|DiEBo%Qt$qm{o%70Doo^tT<*`_i^f?BiCFbi^=j+PM)veOieF<r*3qjyW"
    b"TRr!d6L>DXmZGvMjd(Wt-r%k?m!UG}x50uoRRwLDF9EcfD<w)dfVW(I@j7GZRYN^<bI2LR(y5_^Qi22f`|(uOMia>yF|q^AXAzWf"
    b"<_kUUQvCVCjOWSu^Vur-FwKp}^ZDZ=^d)=^9w?<YKD@*7^)@1v-hmWc?Qk~!IX$!)(?xKe48LxuAt-@gv%@Ciz}08*oMLc049#Rc"
    b"g-5r~XT}VTKDIHzp6R_6XCB%-ohv2IJREdN*F&5>DA|o*rHzhFT@zQ;+}QI9Hy$?vK6ocmR}qk&jVjJ&I((g}M<3qt&5=jy$rCF*"
    b"-Y{eAfCdRl!Nq#+-_=7r89Wv;aAa@@BL43~T<1)YY;^IfwJ_H>-a%ZEv#(87m7d?#F>H@N?u#1wRiW*0WcBBEZ*tHqiVWy!xIOET"
    b"YT0ZNUhN*b?#F{X1a+{B!$|!_lq+vbkncMEIB_@d)YigzyRWoHxh$ZPT^}ovUqoecSrCmTA8X{X2rjR)B$-XuX4ADxo38yb;x25C"
    b"b>(xcYv(sGDd(8c3gEW}ns$jg6nn~r9@-|~Fm2!#8fkPxqgYweBnX{oGI_R*nXoc*ZP5(kb4#^ty|#;G*jR>*W!PATjb+%X%dlBB"
    b"t1gI5+dy`+uG^B{uv=EECK$GE$;c9UQIzr66{%6H>w+jXT7rlgLQAi;tY*^?e&wBvEU|WyiM5@ws+H!}#OKMaReuTXOGv9-6o`T{"
    b"%sY26eXV^4A@RMz@F@e95jDe$4=f$_4C%1&wzOmVkzPWJfgqP*?V%q_a$lon>OOD|@<L85)pZ;lCsT{zjcHn1aFmc@T)K+~$8a!|"
    b"vFPw#X)3I=>s9sXbn#saKp4r0LqRLD><!D_u<XrCOJ}m|P374e`L$+mw)nMy)0OoXsMc(OQARNtHfz0O(=gN|Nhw(vssK8N^vh0q"
    b"tOUQZK$%vMiiuh--*}>+1-Dyk`R@l`Jmo?_nq6|drJgl_D#+3NLLB^Rvwe$+T0tJ??0}s%FiQ|F#l~y}xt{X_w{NVM3FpWYs9;dh"
    b">y;e^E?WiDiOvqjd>OI9jm~NX`GfP56k(L41X+=b!Bmh-I6nYykNT8pYiEK^6{Ho;4+EJ%Sqb3YIZ9VW8sb?HK#fHddUSdJV!Khi"
    b"$%3O<9fhiLi;Sm8rLEku9kH2cLqRmMgfPRFZsju@ud=Q8npJ+X%1>7L`6??v1y=d_Ttl}DpjkX<`w(W&jM}cf&O0C3eTM8l!`<Wb"
    b"0Y{W`hhd!+fUp7(Rsiy%s(-_!0+;+^)cL5~wegmFZIytPpnd_)AQrhpb?~u!-5rx(%*AX;;sR-J)Q3dMfs7YWl>jjmI-sIo2oSrS"
    b"#DW*$2XJ)ZpNlyx2q4nt>zRRE${ywmcNRC7=IMK3{0o_+wKIZG%G2&Ce{?&84{Ce(vD+c-rc2#%DGPmnfPIi5&hak#*d_1wM?iMk"
    b"&7d>EL$OO~GD)}07A0se(hjrF@_sGD`P`zKI>KFhIK*Of(kJ&oi3i$VGsC%G`vwL^5utN`9~8vS^yLx<%OdIO^9V+WHW~sHZV6$8"
    b"j|B(zOT&E!IO!e-u&l)B3)WsPocW4i>TQ}%Lc#bJlh)frm@IfPod~?VSn2LPTH$IO*CFfO1ywvs{A%z_Xy2gRFWKy38Q@oId28)h"
    b"_?KW}=HVZ=ibn-dX$Ai_A$oIoNJ-*CWLz(1!*GENHd2dc@R3-&B&395vp-PpNEtc>D?|*Ci|AbVGY9W*_#F;JEeFqf+-kuk<?nlr"
    b"Xbi4*>;LS5_;o?!OrPGI6f>puV-Az4a|Sw<^HmSG1pAa*%u#gGP00QYKGw;{zB72IYttMFWa=xPNiY%;SU$Mej?I7~qyS%ATrU<="
    b"q|Z65gkBf635<f{=dnw-$+Fn>M?*a`WBXi9W8}0Ubz0~Q=6YnXh><r%KOA#$@9N73$K1r11A^U8=xIQV$Q;gcX68m_%vhbz%bFP^"
    b"X1s;d!ravHRut6v*5g%J7|dlro=0CBTb>1|OFB<EtYv*EX5VD&o7hJrN{P;Dk+)Wepqp?RV6h@=hw6^z`ON>;GpoC(gdKb!eGQtA"
    b"uvg^2a^SxLnVTHB#FxlUvQ6-jz)`!xO5+OOsDn5cVfV)4bdES#oCO@<%;6JhxStlAM(50<K8DQu_z0ZwL=Nt2OaI^qK(vWM`r$YF"
    b"Bot6YBt;>EYUyMbhNcN$S^(kA337QH{K#W?j;$RaS=cQ1+i1||!g*Sou=#tmU=bqo@s=D4>ERb9q0_hvgK<S(=w^qcA4KHxjF$Z&"
    b"vEDP|AjtSeNO&K)7P0g>MXsXPCZ*9M6uA#w_|84eo}sUrMw0N%7z%2fPnu1Vf#e(-0wC<^$rS~sv*-v)#~Dh}DDh+QCE+3$*ry|*"
    b"yoBv)@eR$j0QRqQmIv!heumCu{xx+bCl}dR7eVb2rf1a(_;sg_;vFh+OR4xBwpBn_vb>=G8U8R(pZEULV@ss8fqDaP-DtFRd@)+a"
    b"oi2yh#|WpyOo@YJ$Zj(^ltOXTSwnzMd?e4`-E!eMxV8VvMN|01Bavwf4zPxOd>}W>%>Y&MSKaUy(=|ByWI_Nrk3QAiTq$w#nAAPs"
    b"z1?=|U}9*)0XF^B#P050eKym>EI)qeVz)2RSA=ij3ia!5pH%mpQeAy)_rMOL#4Wj=8Iau$rQ#=F42SPg>+Y35l+J|6t>B>NQF0G1"
    b"4mSrVEWUGa94`7Gm%MJfh#7-GOn6Gdj_|1N0Y(nAfntmdfpeW7$Qlvzxf|=O2n}1SzBo9$KE*L2Y~#$9YaCm|^UJUNy0zry&$W>M"
    b";8rCU%@&V{Tg<0V-0H#cIHJohxkO47!4F|H6~juX`44%QTu=gd$t?+*xBwTIT(I3BJxLJYL-$B>Adblp3rmoZvELp(dM4chJ4p_1"
    b"1J>}?|4IP$Hx6(Hj^HIn{^^6-<Alp7aO0wXkx?<{0sQCaFesFE!8f-^y<Y?TwlE^6=mY@jrgRaUqm--K!>~maV+hvsz*FRWSC(tX"
    b"uqQST=fA)u{EQuS4#~a}5F82R?rgSR;R8lmUrkJCqRnZ}hj^Njfh^NT4PHdNq045iAs|6+$UJX|sID7gvt~)A*=W>if-DNQWHrQ^"
    b"$qO~9*^+GW(4GX4D4`YWn|h<cMD1)G4W4-dbQ+~ppAgqC7!Mu?Jf3~}v+XYajph_OecD8m&W|es5H9pTxM*Y-r_Y1j`g;xmke)c-"
    b"lJ*tk`-BW~5g7N62v@$Ch}crZ2IdlGZq<UkluH6~VWJ9eY*qbl4dOUhC?#<=ZH1!^9MQJw1WdNO6iXZ+-^D8A`>v8_<AC?IUpo^q"
    b"$JUsNP(h7#WmDU?*IRpQ(~om;VIZ7K?QKs!_Dhl8$7*J__5y1*<x50gjoCQm4Oy^dlZXL$CSVM3Ru<pZ%M&G>jkhe7K{EDwwRVwK"
    b"{iy%e9z^4BDyAJqEqhT5br@uc!~z!iH{2Li8LjM)0LT$bu&G}`E6&Q}{8Psy8$l$wqW{g-@zg_$k6rs=hvC{?!U9RB1Us_Yq~H12"
    b"?tj36Y9XbA#{+FN2}l1^+~5#@U8R(nGGTON8SS(DVd@E|(paqLmJU4Zx3O-IWs{r<;eXpjh+Bcxhxwlb(n_-U;)HJaNNI!CY-ftR"
    b"Cl7Bf=FTGquI(^hJpgvh7=T&)e;d8WjBRHCM2Knb+jltpg*WmZ8-3U)E<1QqAqG+@-i3=w!o&7pR$F-6ZY0nUQvNH0Ke%&K<Z9k}"
    b"xtuzw4&!6Mzde{`>(2BlkRcf_l8EP1<p&Uwf#wK<`ki>Ai9ieMPiOt<<y=s(Jwizow@;K5gNySYE7s&IG{1^MKS2|dGv}h-iugA_"
    b"5EMfPd7SQXu%?b*0H6Z{;Z20FeowfVRI}scT8?%J&(2ALYwdbClp0&cWpL^!D&XiQt8U__S#eV3#Yx+vmf=-I3EK6~h&w4f4{t0i"
    b"$=u|jWJov+SOy`mRKH=M9jHOdii?_(sS0|ectZqomw?r75sIB$)4cDo)n4AwoZHRnIQW)_OvOei)iC5LORTb}8uawXEmA191oxC!"
    b"CK~xi1@#?APBNVW++2Nn3e$XlZ83+x%~xE%K^5vL+Vw$1kt3UUzB0k`35TH0N~n+rPF|oKRWSB^;^f&%^ePh!)m7$|$jTv?mCVMW"
    b"<uRP7!@)>72R_bPdZ*9GhlH%3kAY7rg-{)nSC%(8n#n0VSTdJ)+Pxkw6Q2x+y>6<XVW_Bg-7(HSo&o3Y;)$KSG&nAp{LI3kw9tKJ"
    b"eEq9p^G9?2jyzemBnTt9(ab^|hxDmpJx@;4bUf2_W`G9xe3mH+PLx|40|7@pRwN&=*{s>_zr;@jb8bE>>L~gWWgi8<2Njv!+=oB("
    b"2G{K#)_{p}hV&!Z>bAmfq>90)brR_pimQRPy^=2pDSU&fX%Y)|d&=m`Xsp~7Q)B$}aB|)2cEV~mRoUg8orykvg_4BG5(72VE0S9$"
    b"H&eyQE4=(<@^f`scdPq<X7yG|JH_++rB(J&9Iw}?lCe}Jwp~u0I%99iO`MBMyI)}tvt55}dDYRZy^DQNE~D>e6rDV`?~vv^{ruKZ"
    b"CEU-(^;`PJWZkS=CT~hoUA8TeugeCKMc$T7$*}9F)e?E#miR`UN4CW`o3h=o?3&PM@RG>a<ieX<{GeHuUL##dy{6^Ri(JHKY7Q%q"
    b"dxungi!ZA~;CM;8tG8E$INjnfo{2QwR1R`}!gQY&hZB*dJTk1BEbuajM$tsPEtoRT^QK@JX2Yrryk+XPWwvy)VcW=*gr;a4a!qgO"
    b"t%hVb3VUz^Dvi2tLvr2FW6MP7`S;C~B~!PC!%7vY1tG&zm!Y(3zSGZ~9MUm<DuyQ;Sa5y<^~6UM94#>m^Btv%NNNE8)CFX|ocH9#"
    b"<B^>e&nYNb!_n(&I4Y9ddp8-0ue8VLXmMYVNi9{_@0t`ob@{(jZ^+53guVKPS$gKzbX_0K*Si;Dl*;OxN?}f&y$k!+PM)R9ox}Ca"
    b"JTIPfy~QbvI6GPxY%WkMRRH9x@J^lWGfl52&+JDJv1RpCzkVd}(JW1?b}gBa3o0m2pPy+B)+f)_B@7XG#%K+jJFy{panPIz@g<Cz"
    b"*iV8L2$-@3*)CQ0Coj~t4$e5E@`fX3#GXjz&JZQZlx4H2lgnqNR?Du*Mynz5l59#1*|tSP)`gZK@GaRyf^PG&2tSE-Qxe4%+EOyM"
    b"WqfcM#SX&DE_OJdF~rBq(cQX=%9W|fZmE-(ozcXilb4ZYUe)k?&Eh3pf>D`|_Z$~s9M8t-2E;Phwa5%TafU4|36Qt_D_~iFUV!!}"
    b"zbP6+M~@k7NC=#0P9^X2RluvS2b_hjYXuiyy&k9*haW1q(CQTt>$ZSQ1@~6H9_Vg}i0uv6`mcd2)&8L=V44=$APP6}^A1G00kT<3"
    b"tT<>_hAozI()>cMbMT$~TCfs~`>4LGS`#c4CM&oV``0^6Lv`@6d)*xa)XKPF0~Y}<fQFtbHptEcxTy-q62MD-%T-cVYowh8r12q2"
    b"xxryETasz3DfwEhxpsb}to4*Xx}CuXwLSdU?UX^-es~jWoj_w(Yr~xf$b-E4jne70)pF#szqtcJTz`R7t&kK!36M>hP6zA21_N<1"
    b"h(Yby&K&ln&DS#nxd%hJ`SPIL$M$`<KkD8n+RdOdxdR8H448j^fZdT9P6tD~_41(YJ5oo}v){#XfE&WUIFOc7nMZ35s^X5na|3Q^"
    b"!J+xWoyEtk_HMsd3uG59b;qsv#=hr(E;SC92)?9(1x2oHkw-@H7}CaVkwI2yM9@`TD548wOCdw#u$YbU6-41G2=U#uheOgls;X^x"
    b"O1)9kv$zi<fzA@N?Mip=(JH7gVv)ah7vU|wZM@>3WH5(U$FV42C4PJW<pax9US9k!EQS=DQms}OT7u4_R-LySrqC1`rqtwXNSADo"
    b"?Y7jEcw3ikM9L*wElZG_by2Qaq9yQU;3lf^ite&w(ZjdteTK=kw-}CZr;fMsN`(A!fty%a3^DE~yNYH5l%`ID6CWsnUSKFuN!H}S"
    b"#ynDwmlpkR%7A=uX#bon!bnn>IK-%phDrw~&C3LGvPzpp8F7@clr+T5aPHR!LAAvK2gS)te|txT4*1gz9b`PXoTrg7it~0@&OXQ}"
    b"v5aJ;$$%u~QsBMO$uIE3EA;rU2Y1?V(Cc>2;#S>6Jc#-G)%p9^i`lSjC^L7zs){P+>C-)Z-9UBOup6j>T6(?Fuym=8n(#|QY%~O^"
    b"rq@lrX$m#HX$eBjuv;x&Xvn6FB-2LCa+*|`r%&<pqZodCpG0~n;oEZMJahUhmO#wY&wBd!-<l7m_||yl*;i0IRMW22?hPKU-y4i3"
    b"s={1*=GrsYp1Jm?>e{Cr?g~Bo@TK&xXK`gHt)7GV`xPZ5g7Hbr)j#E~6XxTyZ2pVM=9ezmnS)Pj#^SL3z=8e11sXNH31B&0<6Bt}"
    b"M=BP%a!S=%41k*LUp~0_I*kkl!sLH?fFV9N%m1_dKMNADAOQ;!yyhT5q3>Q{yx?XsBzJHq+9&198Px<(yEs_1pt|aSn-Jii&=V^Y"
    b"IE%h$7CvAl0xzsYAQt-sxL7f<P{N6eAr>QGbpotTfQ0~92!MqESO{Qq2%yLvuP_3j^g9D`hx8eE{n3yJ=IK}G=_};}nfdn>jH_kt"
    b"J*y6QG1UQON_OVWS0{9sGtZoPmd<CsJoDw5FVB4WjlO)+v98d6zwP$hJ*}_&-s{4Xox!9(J_lExHaC%Z^%WH)c7YM@*&M$U9#PDk"
    b"d6uhxVY&K>Bs}x(D-l4<v8Our0h}Vw{(V%p50=q`W5AazR=v-1_srjC{yy{fU$wtq;D}e~`u{e9e{|ZwzTM7QHT%;qbzts)bxHl-"
    b"0BD`+0M5bz)m`q%LIW(%&!zydZ~&VEaBegI*G4e*KZTKS3_wy(ypQnV|Lh?^1sHGBCl*|&R7dv*>K&NPpILN)MHg6ffkhWiHo8#g"
    b">sJ_G2xA#%5K#y(WMnaf>S74}(qYWP24&wJ&4LB2j^KsW5rh>4>}r6Mmp&{Iz`6rixd3zMnM2PUdgjn?cIXq%b(Jpspnu!#cgKp>"
    b"pWIz5>KTpr1G~_6=CG1BU(XEWvMGPh;Npic?-P)-L4Rz}AFB{xPXBXO2t;C^dHR(AKdxJU&qa|I&UoVRdVYO?w*r%ZL!fq9P@uXy"
    b"0wO$c=2TyM$j|&o<PZ3m!Ff#1nJ?EXQZPUi#(RROD~zZsA5kvCAM`k#BWL3*$6Gmb_(VF8#wrQeR00-uU||Oqc6ilchvI-hrC|v5"
    b"F8=FKQSZ9rv2t@BVF-5?(^>ps7KUI~6TV`3&teX&(BP#N8YCq>i$0vR_+dc>YNbH{Cst~}N)4FL&wPI7^E01+v-e%0&p)^(fl+*s"
    b"!9cxH)N^q5{Vqvzr=U*-%*(H?*kC|_{Ruq{N(MFa_vzCJw4U-uw=?*lwuc|f$yBf?0INKBF_j1GHo?l^j{DxH=!au2?p=NP;Fzqi"
    b"pt`XG{>%Z|n1QqcU<Cnev;Yeau<!s254`U10L@XaFfO1f!**9auOa{!Ep^9b*?*S(XQG|?{Ve<c0<-_Vh-dykOZ&65KXdF^+MoIL"
    b"Ob9c-{+#`KnxkEzUq9)`w+{rgxt^27ee_z6XS&V|@DDr4`@h@I6MX<98+JcmVK;xL+ZXB2To3M2?GJlTUZlSeLNER6h8O4o82Ynq"
    b"Rc-I^*v(`J=W34?vg-CjZfpyozw-M>czgsWRd!iFIqhQ4`!fzGYT2D3zW&_ne5W3$`u+f`cuU<xY+Oe56)e9;&}Ne|DmDkTZhr*s"
    b"jdnBWOzyzTVbv=vip8Q>xhPgF|5+rf5**C&<r&W01JH8VGK5c>>lrHbZc`TC+E~#-QwOY;g@wFW$cu%%Sjg*Dhr9}65@p1^CfB2J"
    b"cRV4VQ<cs@z0p1krxy?CPwqncC(*GG!f@tC6cSQc_xuJEJqG=zhqOlkn~hJ1he(k(zLp@UT!gznP$dC{!S8)V)ozqdcjTjMs463{"
    b"5(u%hdmC8C2XGaVDT^3S6k;nL{XpiL?8bn{fiptPY<{XT)CAD2Aox%XYN$djL1EFRvQmW3)ul*`vD)r@Qf{=iI_}=$=irp;m$MQY"
    b"PvBlYI$lIv{#t7nWW;(l)7_^xGYnmOy~2Ns=rocX(K_Ml+n=P6bo3gywcqr6w0-^J2dT?P+o5-d?D!aU>67O2sW0#0#fMiSg~7`1"
    b"D<4QzzBX##VmETEd{ERwEbs8u2%yH(3X|M=zB(1biFe959tTF*B|ve-8H>gAlGEoFM_|PL<L?}QBuG^N!XNN;02f$(7+(MVPyVW<"
    b"U)f*(tjj<DQc7He#3ic;(Vn8Eko63e-^+lZ<#@}5=a82w2&SGsAn{uVz_CB+^<pTlm)^=nI_zaflJtSKM?~~l4WzUNNC~j$fN8?X"
    b"0w7~h6&pRJ*i@gv>$}ByZ48>uN2T-WgnhBjpg-<@m<-?~!@;OalunuYCM2rYp}N6TPYv27AxWS#V!W0hA7MA<H%!E5<Mfm}$GANj"
    b"m7=Ow`fBaH7FC^foJJs%?%MFD>n~$v1pj~2{h*96oK@vkQI&p2f&U&3FfU_H4yH%L0pK5>+r0_?nY8DYV&a4I1}gvz$$rmV>tjVx"
    b"Z}EZ_fKQ7~yNlVc+zrP;-4qCo>{6tv>JakxUyP}L?GKOv9fJS=AX}^UBBZnOhtiph+t)osQzyMrQX4KZ7qjJhl{i-gInwh0ZhWm^"
    b"8IZMgXG-ESNT2(uh0=4M&uG@hc2Pp7M|vqM6R9jqCABP+GN$iF+q8V^SLuINdV`^Ik^#kRz1)qWwFPY?3R-(I{y0#(Ad4dxA$hEg"
    b")Z8D8qZSwKT4@JFyfGab1^y0Gfx-*0?Svy?nsYn?s((bTcaVk?8Bp^;O$K>WG3CQxEWI2>SGG(DCBE%U5&6^W2!}l{aE}$dXK4jf"
    b"V&Oqa?d~D*Qeb{~*=(K3W{ScK0DP?CYrG)uW0y$gF|a;f1vbwS+Od5cMU1q8s*x<jk)Zb5%wk9{0Wio!o(KC#X8djBVh1S?aO&nh"
    b"3(@{I<ULxa6-uHX<l=B{2m?#o14%m|Dic(K6<{qIio8my5T6wjTfF9D@j+G`m5dM)RyYLq!mG#>9ALpL9&y3yR68_#AiM;Zk}q48"
    b"uIDcD7Sl)A#DQfg!b_;2*jfd?18nn?XiNvM1|GX+KIrrN1H4E<KBcH>&SA?LyW1iZ6u-LA8{Fu!6q?%`Y{Tuw%w{zj$@H8kqHs|j"
    b"`I}<F$w+MpabTciZ;4FuHeN^+wCK}*5)%G$+f{luiD2ueZa-{|r~Dcbf9454orwdqqj-ct^ee7!P=f$2?f21OqJmx3&3*VoZ*bl2"
    b";fQd;`bs~dPGCcK%Jy%h+5o6#UHXOF$#|kF+FiTfy;VlzJzfEfd}@DCc6s9(ppDxRh7)x-808o2_LR|=(O9`lES8;M5IsGdT=yaa"
    b"X`m{*ywhp-dN@Nm84i10<z|;xA{vN6o+XAZegfNA-Tr3~lI`H+Uo!-mZe2-}CY#m4W_27ss{?BQGbiN34qOkL0K3+rzrzLwh;X7s"
    b"h$TVB{{xNUDmX7LfctuRK~YjsuY6P1&AMgsrX<y6+Y<S@Y#>?WZON1jyN+5dk=JdBZ`65YTYR%A+YQUE35^CXiF{4IxXfzaRJtrH"
    b"t|I1)I2!A&s4bkBELoc(r!8>;hFA#^=z_!h&qsDr_#y$8Wswp<_z3!8PS<!LS`N{2?lIW)={-Ku!wehyAKO=cDIs~&0vSOX%`&Y9"
    b"5p2IwwvYtPNa@{zR>YZY!etaSh81nJM!H2lM%{nZWp29o4px!wA?^Vn0v3cb)2IK4Z8?gykTV}a)@q~fAHJ9z`L+lwbB{D*F{7qg"
    b"gP$Y3(anJ5O7P(Y?gfBHCga<yX7V>1o0HlceV;n>uzr&`6LG^r+K|Fo%|tW9)Yd}8B;qy*TPY!n5L5+?36GiX4`;qyuQX@=2oPSl"
    b"PjR<|`^^G7Rs#cmIn{xuqF)fe)LKjz_rVHajKa%0z&3mY=ile1Gj&qU6nLct7-tx87Pflfv{T*l;^qj`d!#>S>oaHiq|MOG03bX#"
    b"%i>3$knU<>l|c3}pKbn)+=Z6eW9Gr&gCV5ozmiWCJQDud@Auel;9?%#Ag3Bu-InA!Z`bR#AzEh3uD3+pFlr6G-Y{*cCL8sJB()l%"
    b"+^QR>CL><v>qe`|i>PL_gfiq5kQ!L;u>auw-#>y=MSmhuvrQb2h;D=b4q8>;<%QeN*s02jw}0k+8h1VS>qGJse|ZuA_t%^|g!htg"
    b"1AzR=NHQN0_tS*|DAa|(J&1XKVSst`7??&6`V!@ySgws}<YY~CXXfP|NmCwhFfcPnB+7#z3Y=M@4=VdW-jRvC<+K@h0L2-iB$={o"
    b"Hg$5tk<@D0KxD0k#7nX%HDucs4OtgjhQPOE6A8M_%Od<F+D%CmTWAZ#MWmLtA40-=Hgfy9b9)+w*Ax_v7U&jW=c$fq4wv715l%M2"
    b"lt+eDlLcT+0FjA!TQFsw=S{&dOyF>Vw@lpz=GM)IZ6i|>nxbvUHNBw&-0g-~1k-?h!6O+CRIuzqUnc=gsud9(Ark+jn|x29T7ft}"
    b"TKsMk^mGlCQ*8yxF|YCHa{sbO>2A=jfntvo2l}xjZLqkVpG2MrMd9ERGxT1Xp?83oJ_QHnXh|*ZW*9_pA`MUPGQ4uMjb+t91dC1E"
    b"Kz6eZFw+}$%WBmG!`3Ys0cb^0#&-Zpjapq7M5)mdMAQ&kdaY$On}%?Nbbc<=3Ix}KV>qi=YvDFB4+N?Cpyfo5yC4zig8g5-Hlyn2"
    b"j;-dWZdm0_0f8x#7o$w*LNF#nUvRu`cPOO9FiRO^(SrUjoUrS)Rnm4rkm(PHeTUn<K6bCWWAY2`Fu<G0WP*ZW*~xPLcmY)jN_Z%k"
    b"r6N=a(wN(cCU_Bk=-uLfF6OWx2zqV4#zr<}5A%gPi$Rj7*xY5>8*d}N%wMt<E|ec?Ts#vtNT5=)e59#igJ3=S*4_fa`a$U{sxL*w"
    b"SPPEE?dxuj<YZJuRX%h_<KQ7xDnp}7J8AUI5IK4hECnL%hV~iM%1s+b^&@37Ruv^XY_J3%)bc<GhpdGl_!<#SdcGQ=mS`qfFrkk+"
    b"nk=N#{8Y1dVTWf_pOl@27GB}vSH#3Oxa5bdl}V<Vacx^JMvjC{W~^H*doly#;tAPG{Ay~(+`9{u`z5_7A<d(~pPyiPJp4;wiah+c"
    b"kM>Pyk{ljVilq=4*NfROTp)vu)Z!U@Bo;3TDfugM^H}jGzpjm7_$$1_;deNEl{D>c<M$j<fL!m^|Jeg=;(`L5KD{|9W=gC3941re"
    b"3`_*h*QDGM3}_C|9}Z8t3E98F$2wW9pTj%dILMJe%2p_c2zC&RganokE;h6?pa?0zFLnwpjpVTH^t!N}x-&C}UAl>x#V&^0vorSY"
    b"mz19pI!PWWhsFHu_8a(eK(PA>Jq?IWoWohpYTn3<86*06Su=ygjPr9^n43D@ih?@djlBx<7+ePAdGxihzgK{|q%WAmTGlmW_D#mV"
    b"iCtczl<2G$IiH0Hx(Sy77AvxLsNQv+&-`yav$~4{tQ?T!8Z;kaugD$ez#RuNH#w47BC?Zg^F4<>pDV01u5jrp;#`DFe?3m;NR2RO"
    b"0S7p9_(U4+r^TkxIrFHGA@e>y0%tstgZtXjKR5yqZK9BV_>De^Y!nemQ3Rw~I@yJxcfS<j^te26K}in7#dm9Lz-I0arW_*k;iDW1"
    b"3!+I(LZ@&S#ukgb(9I4>KL{}987=!mV!da^LC``IA>n=GTEx=l6uF8P`^}<9C~_aV@SS^_JwsnLjU?fjF_gRN_ypM`85hr?AppXj"
    b"o?KC^J&TSYUBOU7z1+PVT;%c;bR^&be!GnS-jeN=_`2QHB}11@Np1>~Vb$wa-8SsHWE;HRGNhJSGmN?{NfH3owi|WH<gI4S6zif`"
    b"ukV`e^#``$^h40Sf|FOl0P^M9T`oM*2Z#HJCjHLGcK-wJEAbZzyLH9`Z8Yh0l+kFQ(pC-w_gyj@5fC;-xBzPj)_5vwnkP_d${9DB"
    b"c~2hh5Zv@`wk3cS$!sj~$W${P0IgqGrTAPxic{LV(~x8!3#3?s7ZH!yxz-SnAU6OshKTCAAvSB4WSWgettQB#U`tj*teLz}lbS8b"
    b"77xuXw&S5|!QgwpFK+|XGEabHrvMJOhF$DmLB#4rUP_%vvNB`gqKz^*S9+0TI96KEO6%#uBC;a`af3_fR<orRLf=A5G{-gNPq8rv"
    b"YkbRAq_YccPW?ig?05lxa%+G?GLiJp!+?#;IHEbQ?=HrJq1IDAE4{F}JscL1o(uaf9_5`K`}!_u;pcp@#aRv*F|K!!of?{(ARFZ4"
    b"T*L))3^*L)zVvermmHon;gP#peC-gdPojGUh~4lHsd=`+I2P&{TcCS9MLc!<(RhHz;*jy=aicWl_~8Ka!qbyBSq`5D)J&vnF0x}j"
    b"DNu-_?^pVF{62sLG$cMa)};$;ZK5EroBEV9$Lbx&JaL$i#F`ES0!63enL~HOiC;jGg+(;PJr9hC^0-h+)967efP{-?i$?_KnLcrO"
    b"d4I_T!#z+q%_IH>8S8P$C3L(G!Ppww4K{CS7E%UW`N;r9JQGf^&%-I&dC0RgFv(lk2K+^Ch31@Z-(kL>3@s3LKYQL3%^p3NIx#xn"
    b"#DNy0owK&(oG7e)AwnV$GZ?!O@Pfs?-Orlqe0-bJx7ouFK~gAzGv6MAI2Z@>ObTF;yy74ak3?B94JP#hm=J;f#QAao|G@c^TGq2m"
    b"P7h`Q5ZK_6n?!6r3S4sR%Z~8b*7}hXq$$&A*oK3TH%pN%;33m#Xpm_X3J?E}Se=A`NGWoTBAk3G3bc^(BVeUH$Y`tSngvvtPQk-1"
    b"4&kFP2Sk)*0H2HOl*g^i6twqpHW-v#m|EWL$OYZR*>lDd0R6G%hnzKRIQF+oBZk&C5gAazRm2YA$&-!EJDxn>6P?qf(F}KdrbAI2"
    b"9oxT@jyP{rvx?sd*MVh%4JP6)?TK&NSdcvThe3kTCW%;l<j{uY@c4zRDCR*uwNNMk2w_rc;C4T3!5E0_c_T|P%8nkx$+6W!H<tu)"
    b"?-O&u9XvZ9oHqaDGMP$9k5b7I0Bso3UeJi+16&kk;KCq6ZUo<UYaw1P4wwX`g!@<tw6M!pTqA#oC(3*;=6f;Ui}_y6_hP<RiN049"
    b"pFS10E3)P)@VGXnt+S9(aTtDoe!+eEG#E6u*kKzQ`*-xM@PL2~=pBDN#<s>23iffL!eeE}LhOqvGF>9)2M2}U*j@yp9jIRp5#?c0"
    b";~@8_*g1@oB|D#%GWsX)HK;duP$X6o`=2#2uI320$nlHYI6>aWH=s<+$xG<4D~{0VA!>@yr;BhUuP<Kr@rBX~D<MK->}J>Z_7TaM"
    b"IUk_3HVv=JLZ?3<nZ)Zhndcu%;4E<byG}P-cjl8h#pet<IJSF6@W(Z%)kg%Tor{Pf_j{;dOI(nH;_wE5{(X78k3IYKki;4DgqSD9"
    b"JR#-@F;8e;PbjEGi<HRdKp)62C5hdWeH@`QNJfI>%ZVCixQ=z7SacsyY#3CsIoae_f@y+O2#M6S;uKJ%vP6WA_wj(z&;Vfg)z5o}"
    b"V5uW@3eX>1)J;yUDx*Q~GtHWaFIJ}*TYkMbR`~%b_}PZN+#Yfd1c!iD!7UCJ)bDYd9ax&P89Z-*sS>Oo4HDmrAksrf^1e|p9)0lp"
    b"F%%Fie@KSO$9h5lE^Hzafezfo_p;BMo*duq-$aAqlM^p?mxrl73QP-rF+Ydq7<1N6?i4)>LCVic;eofs%^vjUa}5c<Fk2y<Mz&(_"
    b"0yJizGXtF&=*&Q82Kv4RdT5T;50Q~!G^SWc)_1_RQ0M%qZdZ?Th;|GJpZ>kWML<M2LtN?7=?;B6M5rBVctr#re|W#-gKv5ihypGu"
    b";5hii@!edcu`jye>M*Cv@7CbjaoBASb2~^s#ddXKwW!1=aLGi03p);WCw5vBS1zLxv^IwKkBR#wR{TB%ZUdLM_6lQ*d*oJ%T5fX6"
    b"K5E%aIN3+!)Z)C@MrV72eH~`lh$Me-QEUnYl<oxB4}}13+Hui}WZ15JhxQ<!d~0<h2*h35N#n;hwNX-n<_Y!-v9edxJZ6y?3qU)*"
    b"xn%8?Ke6C{0OIR;VCE;-?|>ZdF1+@PZi;vcZpzP0(+iqEqUmBu+P_jGifFBn=m&7M7Tn_r{6K9541e^8nU;11aH3Z%Hj?97(8T4J"
    b"WnUDWyGV53J6B)8eYQf`_XOvRzCD2|GN9&xy6v{yJz;#77ctW>XD?eOQ0^Vx6Sy)1?l#~aD|l<?2x1jj`VVq-H0V_qL-4<Y4(xyO"
    b"S1tX@{`zNK{`r^cVV<}gdr!F6nQW#gyrK)n_XKX^<;ab2^w~vKus&V|HqQ~-wA;eL)9z1ty<<V`Uqu~5dRrN74&c<yeHNnqC6N)`"
    b"3!8{qoD41s4svlgH^kk1YWvHvi1HVS@kDBl>6!oi9UA_$Fp+frw9ZF`)c<t=oaNwytT-weA%0c+0kD4w-lQMADA|HpfRNXxQ!R*)"
    b"><`(O;8OBstJ3v6s6erzVVwKIReAw%4aX=Q1KVI`Wikem9oMu!aDSB>`85jlMK^8zGao6-8N1se6coR@&>P(7vJ{%z8*Ibv#>{3l"
    b"8p-sWD57vt9{KTw-(i9`)@n-sv(g(3l`x5nix0B5xTP;?z^N3h#fH5}kR$GW(eTJ=JmL7~{|7H}py2"
)
APPROVED = json.loads(zlib.decompress(base64.b85decode(_APPROVED_V2_B85)))

# Recovered approved RED provenance.  The original design and approval bytes were
# independently recovered from the local authoring session and verified against
# their recorded SHA-256 identities.  Keep these values embedded: generated
# packages must not depend on ephemeral authoring files at validation time.
DESIGN_INPUT_IDENTITIES = (
    {
        "artifact": "design_v4",
        "sha256": "66b06c208cf051d5ce5e5ea13416bf002ce1d431e2cfe8779805e963d00f58da",
    },
    {
        "artifact": "final_approval",
        "sha256": "44722ee7e7ef490e1356b7b37dc996c3972e1f05ee5c99cefc3fe241730fa99c",
    },
)
TRACKED_ENTRY_SUBSTITUTION = (
    {
        "rejected": "authoritative_source_contract.json",
        "required": "s21_manifest_execution_binding.json",
    },
    {
        "rejected": "authoritative_source_contract_verification.json",
        "required": "s21_manifest_execution_binding_verification.json",
    },
)
R5_BRIDGE_REFERENCE = {
    "authority_kind": "A7_VALIDATED_MANIFEST_TREE_BRIDGE_CLOSURE",
    "authority_identity": "sha256:abe64bf7e7e9a677da36e82567277135a6c08c15a8d115bf990174c4e3cfe8ce",
    "version_field": "design_version",
    "version": 5,
    "selector_kind": "WHOLE_AUTHORITY",
    "selector_value": None,
}


def _close_recovered_revision_authority() -> None:
    stale_r5 = {
        "authority_kind": "MDE_A7_MANIFEST_BRIDGE_CLOSURE",
        "authority_identity": R5_BRIDGE_REFERENCE["authority_identity"],
        "version_field": "design_version",
        "version": 1,
        "selector_kind": "WHOLE_AUTHORITY",
        "selector_value": None,
    }
    replacements = 0

    def replace_stale_r5(value: Any) -> None:
        nonlocal replacements
        if type(value) is dict:
            if value == stale_r5:
                value.clear()
                value.update(R5_BRIDGE_REFERENCE)
                replacements += 1
                return
            for child in value.values():
                replace_stale_r5(child)
        elif type(value) is list:
            for child in value:
                replace_stale_r5(child)

    replace_stale_r5(APPROVED)
    assert replacements == 3
    revision_schema = APPROVED["schema_definitions"]["AUTHORITY_REVISION_V1"]
    assert APPROVED["authority_revision_schema"] == revision_schema
    properties = {item["name"]: item for item in revision_schema["properties"]}
    design_domain = properties["design_input_identities"]["closed_value_or_domain"]
    substitution_domain = properties["tracked_entry_substitution"]["closed_value_or_domain"]
    assert design_domain == {"kind": "EXACT_DESIGN_INPUT_IDENTITIES"}
    assert substitution_domain == {"kind": "EXACT_TWO_SUBSTITUTIONS"}
    design_domain["value"] = [dict(item) for item in DESIGN_INPUT_IDENTITIES]
    substitution_domain["value"] = [dict(item) for item in TRACKED_ENTRY_SUBSTITUTION]

    parents = properties["parent_authority_references"]["closed_value_or_domain"]
    assert parents["value"][2] == R5_BRIDGE_REFERENCE
    APPROVED["authority_revision_schema"] = copy.deepcopy(revision_schema)


_close_recovered_revision_authority()
SCHEMAS = APPROVED["schema_definitions"]
FILES = tuple(APPROVED["package_inventory"])
TRACKED = tuple(APPROVED["tracked_inventory"])
EXPECTED_AUTHORITIES = APPROVED["successor_authority_documents"]
VERIFICATION_INVENTORIES = APPROVED["verification_check_inventories"]

AUTHORITY_TO_SCHEMA = {
    "manifest_serialization_contract.json": "MANIFEST_SERIALIZATION_CONTRACT_V2",
    "future_manifest_contract_authority.json": "FUTURE_MANIFEST_AUTHORITY_V2",
    "future_package_contract_authority.json": "FUTURE_PACKAGE_AUTHORITY_V2",
    "s21_manifest_execution_binding.json": "S21_BINDING_V2",
}
VERIFICATION_TO_SUBJECT = {
    "manifest_serialization_contract_verification.json": "manifest_serialization_contract.json",
    "future_manifest_contract_authority_verification.json": "future_manifest_contract_authority.json",
    "future_package_contract_authority_verification.json": "future_package_contract_authority.json",
    "s21_manifest_execution_binding_verification.json": "s21_manifest_execution_binding.json",
}


def _reject_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _json(path: Path) -> dict[str, Any]:
    raw = path.read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf")
    assert raw.endswith(b"\n") and not raw.endswith(b"\n\n")
    value = json.loads(
        raw.decode("utf-8"),
        object_pairs_hook=_reject_duplicates,
        parse_constant=lambda token: (_ for _ in ()).throw(
            ValueError(f"non-finite JSON token: {token}")
        ),
    )
    assert type(value) is dict
    return value


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _validate_jcs_domain(value: object, path: str = "$") -> None:
    if value is None or type(value) is bool:
        return
    if type(value) is int:
        assert -(2**53 - 1) <= value <= 2**53 - 1, path
        return
    if type(value) is str:
        assert not any(0xD800 <= ord(character) <= 0xDFFF for character in value), path
        return
    if type(value) is list:
        for index, item in enumerate(value):
            _validate_jcs_domain(item, f"{path}[{index}]")
        return
    if type(value) is dict:
        for key, item in value.items():
            assert type(key) is str and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key), path
            _validate_jcs_domain(item, f"{path}.{key}")
        return
    raise AssertionError(f"value outside closed RFC-8785-equivalent domain at {path}")


def _jcs(value: object) -> bytes:
    _validate_jcs_domain(value)
    return json.dumps(
        value,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def _authority_identity(document: dict[str, Any]) -> str:
    assert "authority_identity" in document
    preimage = {
        key: value for key, value in document.items() if key != "authority_identity"
    }
    return "sha256:" + hashlib.sha256(_jcs(preimage)).hexdigest()


def _json_type(value: object) -> str:
    if value is None:
        return "NULL"
    if type(value) is bool:
        return "BOOLEAN"
    if type(value) is int:
        return "INTEGER"
    if type(value) is str:
        return "STRING"
    if type(value) is list:
        return "ARRAY"
    if type(value) is dict:
        return "OBJECT"
    return "INVALID"


def _assert_schema_shape(value: object, schema_id: str) -> None:
    schema = SCHEMAS[schema_id]
    assert type(value) is dict
    assert tuple(value) == tuple(schema["property_order"])
    properties = schema["properties"]
    assert tuple(item["ordinal"] for item in properties) == tuple(
        range(1, len(properties) + 1)
    )
    assert tuple(item["name"] for item in properties) == tuple(value)
    for item in properties:
        child = value[item["name"]]
        if child is None:
            assert item["nullable"] is True
            continue
        assert _json_type(child) == item["json_type"]
        if item["nested_schema"]:
            _assert_schema_shape(child, item["nested_schema"])
        if item["array_item_schema"]:
            for member in child:
                _assert_schema_shape(member, item["array_item_schema"])


def _assert_exact_schema_document(
    value: dict[str, Any], expected: dict[str, Any], schema_id: str,
) -> None:
    _assert_schema_shape(value, schema_id)
    assert value == expected


def _package_identity(manifest: dict[str, Any]) -> str:
    preimage = {
        "identity_contract": PACKAGE_NAMESPACE,
        "package_version": 1,
        "predecessor_package_identity": None,
        "tracked_entries": manifest["entries"],
    }
    return "sha256:" + hashlib.sha256(_jcs(preimage)).hexdigest()


@pytest.fixture(scope="module")
def package() -> Path:
    candidates = tuple(
        sorted(
            path
            for path in RESULTS.iterdir()
            if path.is_dir()
            and path.name.startswith(PACKAGE_PREFIX)
            and PACKAGE_SUFFIX.fullmatch(path.name[len(PACKAGE_PREFIX):])
        )
    )
    assert len(candidates) == 1, (
        "No matching successor A1 S21 manifest execution authority package exists"
        if not candidates
        else "Multiple matching successor A1 S21 manifest execution authority packages exist"
    )
    return candidates[0]


@pytest.fixture(scope="module")
def documents(package: Path) -> dict[str, dict[str, Any]]:
    schema_by_name = {
        **AUTHORITY_TO_SCHEMA,
        **{
            name: "VERIFICATION_ENVELOPE_V1"
            for name in VERIFICATION_TO_SUBJECT
        },
        "authority_revision.json": "AUTHORITY_REVISION_V1",
        "authority_manifest.json": "AUTHORITY_MANIFEST_V1",
    }
    return {
        name: _materialize_schema_order(
            _json(package / name),
            schema_by_name[name],
        )
        for name in FILES
        if name.endswith(".json")
    }


def test_approved_v2_transcription_is_complete_and_mechanical() -> None:
    assert len(SCHEMAS) == 52
    assert len(APPROVED["specialized_serialization_schema_ids"]) == 13
    assert len(APPROVED["specialized_s21_schema_ids"]) == 16
    assert len(APPROVED["s21_binding_field_contract"]) == 16
    assert sum(len(items) for items in VERIFICATION_INVENTORIES.values()) == 49
    assert APPROVED["tmp_runtime_dependency"] is False
    assert APPROVED["external_digest_contract"] == {
        "model": "EXTERNAL_CHECKPOINT_ONLY",
        "algorithm": "SHA-256",
        "preimage": "exact completed authority_manifest.json stored bytes",
        "representation": "RAW_LOWERCASE_HEX_64",
        "stored_in_package": False,
        "tracked": False,
        "package_identity_participation": False,
        "cycle": False,
    }


def test_schema_inventory_and_specializations_are_closed() -> None:
    required = set(APPROVED["specialized_serialization_schema_ids"]) | set(
        APPROVED["specialized_s21_schema_ids"]
    )
    assert required < set(SCHEMAS)
    assert len(required) == 29
    assert {item["schema_id"] for item in SCHEMAS.values()} == set(SCHEMAS)
    assert SCHEMAS["S21_BINDING_V2"]["property_order"] == [
        item["name"] for item in APPROVED["s21_binding_field_contract"]
    ]
    assert all(
        item["nested_schema"] is None or item["nested_schema"] in SCHEMAS
        for schema in SCHEMAS.values()
        for item in schema.get("properties", ())
    )
    assert all(
        item["array_item_schema"] is None or item["array_item_schema"] in SCHEMAS
        for schema in SCHEMAS.values()
        for item in schema.get("properties", ())
    )


def test_s21_field_contract_has_no_generated_sentinels() -> None:
    serialized = json.dumps(APPROVED["s21_binding_field_contract"], sort_keys=True)
    assert "GENERATED_" not in serialized
    assert tuple(item["ordinal"] for item in APPROVED["s21_binding_field_contract"]) == tuple(range(1, 17))
    assert sum(item["identity_participation"] == "INCLUDED" for item in APPROVED["s21_binding_field_contract"]) == 15
    assert [item["name"] for item in APPROVED["s21_binding_field_contract"] if item["identity_participation"] == "EXCLUDED_SELF_IDENTITY"] == ["authority_identity"]


def test_closed_rfc8785_domain_negative_vectors() -> None:
    _validate_jcs_domain({"safe": [None, True, 0, 2**53 - 1, "text"]})
    rejected = (
        ({"value": 1.0}, "FLOAT_PROHIBITED", ("value",), "float"),
        ({"value": math.nan}, "FLOAT_PROHIBITED", ("value",), "float"),
        ({"value": 2**53}, "INTEGER_OUT_OF_RANGE", ("value",), "unsafe integer"),
        ({"é": "non-ASCII key"}, "NON_ASCII_KEY", ("é",), "non-ASCII"),
        ({"value": "\ud800"}, "SURROGATE_STRING", ("value",), "surrogate"),
        ({1: "non-string key"}, "NON_ASCII_KEY", (), "non-string object key"),
        ({"value": (1, 2)}, "DOMAIN_VIOLATION", ("value",), "unsupported custom carrier"),
        ({"value": b"bytes"}, "DOMAIN_VIOLATION", ("value",), "unsupported custom carrier"),
    )
    for value, code, expected_path, fragment in rejected:
        with pytest.raises(ContractValidationError) as failure:
            _validate_jcs_domain(value)
        assert type(failure.value) is ContractValidationError
        assert failure.value.failure_code == code
        assert failure.value.path == expected_path
        assert fragment in failure.value.message


def test_duplicate_json_keys_and_schema_mutations_fail_closed() -> None:
    with pytest.raises(ContractValidationError) as duplicate:
        json.loads('{"a":1,"a":2}', object_pairs_hook=_reject_duplicates)
    assert type(duplicate.value) is ContractValidationError
    assert duplicate.value.failure_code == "DUPLICATE_KEY"
    assert duplicate.value.path == ("a",)
    assert "duplicate JSON key" in duplicate.value.message
    expected = EXPECTED_AUTHORITIES["s21_manifest_execution_binding.json"]
    schema_id = AUTHORITY_TO_SCHEMA["s21_manifest_execution_binding.json"]
    expected_failures = {
        "missing": ("MISSING_REQUIRED_PROPERTY", ("source_id",), "required property"),
        "extra": ("UNKNOWN_PROPERTY", ("unknown",), "unknown property"),
        "wrong_type": ("BOOLEAN_NOT_INTEGER", ("runtime_contract_version",), "Boolean"),
        "reordered": ("ORDER_MISMATCH", (), "order"),
    }
    for mutation, (code, path, fragment) in expected_failures.items():
        value = _materialize_schema_order(expected, schema_id)
        if mutation == "missing":
            value.pop("source_id")
        elif mutation == "extra":
            value["unknown"] = None
        elif mutation == "wrong_type":
            value["runtime_contract_version"] = True
        else:
            value = {"schema_version": value.pop("schema_version"), **value}
        with pytest.raises(ContractValidationError) as failure:
            _assert_exact_schema_document(value, expected, schema_id)
        assert type(failure.value) is ContractValidationError
        assert failure.value.failure_code == code
        assert failure.value.path == path
        assert fragment in failure.value.message


def test_predecessors_are_external_attestations_not_reconstructed() -> None:
    attested = APPROVED["predecessor_attestations"]
    assert _sha(PRODUCTION_REGISTRY) == attested["production_file_sha256"]
    production = get_future_package_contract_authority()
    manifest = production.manifest_contract_authority
    assert production.contract_identity == attested["future_package_v1"]["reference"]["authority_identity"]
    assert production.contract_version == attested["future_package_v1"]["reference"]["version"]
    assert manifest.contract_identity == attested["future_manifest_v1"]["reference"]["authority_identity"]
    assert manifest.contract_version == attested["future_manifest_v1"]["reference"]["version"]
    assert attested["classification"] == "EXTERNALLY_ATTESTED_PREDECESSOR_IDENTITY"
    bridge_binding = APPROVED["exact_reference_bindings"]["r5_bridge"]
    bridge = _json(R5_BRIDGE)
    assert _sha(R5_BRIDGE) == bridge_binding["artifact_sha256"]
    assert bridge["design_kind"] == "A7_VALIDATED_MANIFEST_TREE_BRIDGE_CLOSURE"
    assert bridge["design_version"] == 5
    assert bridge_binding["reference"]["authority_identity"] == (
        "sha256:" + bridge_binding["artifact_sha256"]
    )


def test_scope_boundaries_and_unowned_behaviors_are_closed() -> None:
    expected = EXPECTED_AUTHORITIES["s21_manifest_execution_binding.json"]
    assert expected["global_a1_reference"]["version"] == 1
    assert expected["runtime_contract_version"] == 2
    assert expected["scientific_invariance"]["scientific_change"] is False
    assert APPROVED["authority_revision_schema"]["schema_id"] == "AUTHORITY_REVISION_V1"
    projection_text = json.dumps(APPROVED, sort_keys=True).lower()
    assert all(
        token not in projection_text
        for token in ("duplicate-run", "atomicity", "partial-package", "overwrite", "append")
    )


def test_recovered_revision_provenance_is_exact_and_fail_closed() -> None:
    schema = SCHEMAS["AUTHORITY_REVISION_V1"]
    properties = {item["name"]: item for item in schema["properties"]}
    assert properties["design_input_identities"]["closed_value_or_domain"] == {
        "kind": "EXACT_DESIGN_INPUT_IDENTITIES",
        "value": [dict(item) for item in DESIGN_INPUT_IDENTITIES],
    }
    assert properties["tracked_entry_substitution"]["closed_value_or_domain"] == {
        "kind": "EXACT_TWO_SUBSTITUTIONS",
        "value": [dict(item) for item in TRACKED_ENTRY_SUBSTITUTION],
    }
    assert properties["parent_authority_references"]["closed_value_or_domain"][
        "value"
    ][2] == R5_BRIDGE_REFERENCE

    valid = _example_for_schema("AUTHORITY_REVISION_V1")
    _assert_schema_shape(valid, "AUTHORITY_REVISION_V1")
    mutations = []

    wrong_hash = copy.deepcopy(valid)
    wrong_hash["design_input_identities"][0]["sha256"] = "0" * 64
    mutations.append(wrong_hash)

    reordered_inputs = copy.deepcopy(valid)
    reordered_inputs["design_input_identities"].reverse()
    mutations.append(reordered_inputs)

    crossed_substitution = copy.deepcopy(valid)
    crossed_substitution["tracked_entry_substitution"][0]["required"] = (
        "s21_manifest_execution_binding_verification.json"
    )
    mutations.append(crossed_substitution)

    reordered_substitution = copy.deepcopy(valid)
    reordered_substitution["tracked_entry_substitution"].reverse()
    mutations.append(reordered_substitution)

    stale_r5 = copy.deepcopy(valid)
    stale_r5["parent_authority_references"][2]["authority_kind"] = (
        "MDE_A7_MANIFEST_BRIDGE_CLOSURE"
    )
    stale_r5["parent_authority_references"][2]["version"] = 1
    mutations.append(stale_r5)

    for mutation in mutations:
        with pytest.raises(ContractValidationError) as failure:
            _assert_schema_shape(mutation, "AUTHORITY_REVISION_V1")
        assert failure.value.failure_code == "DOMAIN_VIOLATION"


def test_r5_identity_metadata_is_consistent_across_projection() -> None:
    matches: list[dict[str, Any]] = []

    def collect(value: Any) -> None:
        if type(value) is dict:
            if value.get("authority_identity") == R5_BRIDGE_REFERENCE["authority_identity"]:
                matches.append(value)
            for child in value.values():
                collect(child)
        elif type(value) in (list, tuple):
            for child in value:
                collect(child)

    collect(APPROVED)
    references = [item for item in matches if "version_field" in item]
    assert references
    assert all(item == R5_BRIDGE_REFERENCE for item in references)


def test_package_name_is_exact_before_cardinality(package: Path) -> None:
    suffix = package.name[len(PACKAGE_PREFIX):]
    assert package.name == PACKAGE_PREFIX + suffix
    assert PACKAGE_SUFFIX.fullmatch(suffix)


def test_package_inventory_is_exact(package: Path) -> None:
    assert tuple(sorted(path.name for path in package.iterdir())) == FILES
    assert all((package / name).is_file() for name in FILES)
    assert not (package / "authoritative_source_contract.json").exists()
    assert not (package / "authoritative_source_contract_verification.json").exists()


def test_successor_authorities_match_all_52_schema_transcriptions(
    documents: dict[str, dict[str, Any]],
) -> None:
    for filename, schema_id in AUTHORITY_TO_SCHEMA.items():
        _assert_exact_schema_document(
            documents[filename], EXPECTED_AUTHORITIES[filename], schema_id
        )
        assert documents[filename]["authority_identity"] == _authority_identity(
            documents[filename]
        )


def test_generated_references_are_exact_and_noncyclic(
    documents: dict[str, dict[str, Any]],
) -> None:
    refs = APPROVED["exact_reference_bindings"]
    assert refs["stored_sentinel_permitted"] is False
    binding = documents["s21_manifest_execution_binding.json"]
    assert binding["global_a1_reference"] == refs["global_a1_s21"]
    assert binding["serialization_authority_reference"] == refs["successor_serialization_v1"]
    assert binding["future_manifest_authority_reference"] == refs["successor_manifest_v2"]
    assert binding["future_package_authority_reference"] == refs["successor_package_v2"]
    future_package = documents["future_package_contract_authority.json"]
    assert future_package["manifest_authority_reference"] == refs["successor_manifest_v2"]
    assert "s21_manifest_execution_binding" not in json.dumps(future_package)


def test_verification_envelope_and_49_checks_are_exact(
    package: Path, documents: dict[str, dict[str, Any]],
) -> None:
    for verification_name, expected_checks in VERIFICATION_INVENTORIES.items():
        verification = documents[verification_name]
        _assert_schema_shape(verification, "VERIFICATION_ENVELOPE_V1")
        assert verification["checks"] == expected_checks
        assert tuple(item["ordinal"] for item in verification["checks"]) == tuple(range(1, len(expected_checks) + 1))
        assert verification["overall_status"] == "PASS"
        assert verification["unresolved_count"] == 0
        subject_name = VERIFICATION_TO_SUBJECT[verification_name]
        subject = documents[subject_name]
        expected = EXPECTED_AUTHORITIES[subject_name]
        assert all(
            _verification_dispatch(
                item["check_id"],
                verification_name=verification_name,
                subject=subject,
                subject_path=package / subject_name,
                expected=expected,
            )
            for item in expected_checks
        )


def test_manifest_schema_stored_bytes_and_aggregate_identity(
    package: Path, documents: dict[str, dict[str, Any]],
) -> None:
    manifest = documents["authority_manifest.json"]
    _assert_schema_shape(manifest, "AUTHORITY_MANIFEST_V1")
    assert tuple(item["relative_path"] for item in manifest["entries"]) == TRACKED
    for entry in manifest["entries"]:
        artifact = package / entry["relative_path"]
        assert entry["byte_count"] == len(artifact.read_bytes())
        assert entry["sha256"] == _sha(artifact)
        assert entry["disposition"] == "NEW"
        assert entry["upstream_sha256"] is None
    assert manifest["package_identity"] == _package_identity(manifest)
    assert package.name == PACKAGE_PREFIX + manifest["package_identity"][7:15]
    expected_bytes = (json.dumps(manifest, ensure_ascii=False, allow_nan=False, indent=2) + "\n").encode("utf-8")
    assert (package / "authority_manifest.json").read_bytes() == expected_bytes


def test_non_manifest_json_is_compact_jcs_plus_one_lf(
    package: Path, documents: dict[str, dict[str, Any]],
) -> None:
    for filename, document in documents.items():
        if filename == "authority_manifest.json":
            continue
        assert (package / filename).read_bytes() == _jcs(document) + b"\n"


def test_external_manifest_digest_is_not_stored_or_tracked(
    package: Path, documents: dict[str, dict[str, Any]],
) -> None:
    manifest_path = package / "authority_manifest.json"
    external_digest = hashlib.sha256(manifest_path.read_bytes()).hexdigest()
    assert re.fullmatch(r"[0-9a-f]{64}", external_digest)
    assert external_digest not in {entry["sha256"] for entry in documents["authority_manifest.json"]["entries"]}
    package_text = "\n".join((package / name).read_text(encoding="utf-8") for name in FILES)
    assert external_digest not in package_text


def test_revision_and_markdown_are_exact(
    package: Path, documents: dict[str, dict[str, Any]],
) -> None:
    revision = documents["authority_revision.json"]
    _assert_schema_shape(revision, "AUTHORITY_REVISION_V1")
    _reject_volatile_metadata(revision)
    _reject_volatile_metadata(documents["authority_manifest.json"])
    assert revision["package_namespace"] == PACKAGE_NAMESPACE
    assert revision["a7_r6_status"] == "DEFERRED"
    assert revision["scientific_change"] is False
    assert revision["production_implementation_claimed"] is False
    assert revision["executor_implementation_claimed"] is False
    rendered = APPROVED["markdown_template"].format(
        package_namespace=PACKAGE_NAMESPACE,
        package_version=1,
        runtime_contract_version=2,
        authority_inventory=4,
    )
    closure = (package / "closure_summary.md").read_text(encoding="utf-8")
    assert closure == rendered
    assert all(key not in closure.lower() for key in _VOLATILE_KEYS)
    assert "\r" not in closure and closure.endswith("\n") and not closure.endswith("\n\n")


def test_package_reproduction_is_deterministic(
    package: Path, documents: dict[str, dict[str, Any]],
) -> None:
    first = tuple(
        (entry["relative_path"], entry["byte_count"], entry["sha256"])
        for entry in documents["authority_manifest.json"]["entries"]
    )
    second = tuple(
        (name, len((package / name).read_bytes()), _sha(package / name))
        for name in TRACKED
    )
    assert first == second
    assert documents["authority_manifest.json"]["package_identity"] == _package_identity(documents["authority_manifest.json"])


def test_test_contract_has_no_runtime_authority_source_dependency() -> None:
    source = Path(__file__).read_text(encoding="utf-8")
    prohibited = (
        "/" + "tmp/",
        "build_" + "a1_s21_manifest_execution_authority_package.py",
        "verify_" + "a1_s21_manifest_execution_authority_package.py",
        "stored_schema_authority_complete_" + "v2.json",
    )
    assert all(token not in source for token in prohibited)


# Execution-strength layer.  These definitions deliberately replace the earlier
# shape-only helpers while retaining the frozen transcription above.
FAILURE_CODES = frozenset(
    {
        "DUPLICATE_KEY", "BOOLEAN_NOT_INTEGER", "FLOAT_PROHIBITED",
        "INTEGER_OUT_OF_RANGE", "NON_ASCII_KEY", "SURROGATE_STRING",
        "UNKNOWN_PROPERTY", "MISSING_REQUIRED_PROPERTY", "WRONG_JSON_TYPE",
        "NULL_PROHIBITED", "DOMAIN_VIOLATION", "UNKNOWN_DOMAIN_RULE",
        "UNKNOWN_VALIDATION_RULE", "UNKNOWN_SOURCE_OWNER",
        "UNRESOLVED_SCHEMA_REFERENCE", "ARRAY_CARDINALITY_MISMATCH",
        "ORDER_MISMATCH", "LEXICAL_GRAMMAR_FAILURE",
    }
)


class ContractValidationError(AssertionError):
    def __init__(
        self,
        failure_code: str,
        path: tuple[str | int, ...],
        message: str,
    ) -> None:
        if failure_code not in FAILURE_CODES:
            raise ValueError(f"unknown failure code: {failure_code}")
        self.failure_code = failure_code
        self.path = path
        self.message = message
        super().__init__(f"{failure_code} at {path}: {message}")


def _contract_error(code: str, path: tuple[str | int, ...], message: str) -> None:
    raise ContractValidationError(code, path, message)


def _reject_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            _contract_error("DUPLICATE_KEY", (key,), "duplicate JSON key")
        result[key] = value
    return result


def _validate_jcs_domain(
    value: object, path: tuple[str | int, ...] = (),
) -> None:
    if value is None or type(value) is bool:
        return
    if type(value) is int:
        if not -(2**53 - 1) <= value <= 2**53 - 1:
            _contract_error("INTEGER_OUT_OF_RANGE", path, "unsafe integer")
        return
    if type(value) is float:
        _contract_error(
            "FLOAT_PROHIBITED", path,
            "non-finite float" if not math.isfinite(value) else "float prohibited",
        )
    if type(value) is str:
        if any(0xD800 <= ord(character) <= 0xDFFF for character in value):
            _contract_error("SURROGATE_STRING", path, "surrogate code point")
        return
    if type(value) is list:
        for index, item in enumerate(value):
            _validate_jcs_domain(item, path + (index,))
        return
    if type(value) is dict:
        for key, item in value.items():
            if type(key) is not str:
                _contract_error("NON_ASCII_KEY", path, "non-string object key")
            if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key):
                _contract_error("NON_ASCII_KEY", path + (key,), "non-ASCII key")
            _validate_jcs_domain(item, path + (key,))
        return
    _contract_error("DOMAIN_VIOLATION", path, "unsupported custom carrier")


_DOMAIN_KINDS = (
    "AUTHORITY_REFERENCE_OR_NULL", "CARRIER_DOMAIN", "COMPUTED_REFERENCE",
    "CONTIGUOUS_POSITIVE_INTEGER", "ENUM", "EXACT",
    "EXACT_ATTESTED_PREDECESSOR_ACCESSOR_VALUE",
    "EXACT_DESIGN_INPUT_IDENTITIES", "EXACT_ORDERED_AUTHORITY_REFERENCE_ARRAY",
    "EXACT_TEN_TRACKED_ENTRIES_ASCII_ORDER", "EXACT_TWO_SUBSTITUTIONS",
    "NONEMPTY_ASCII_PROPERTY_NAME", "NONEMPTY_ASCII_TOKEN",
    "NONEMPTY_ORDERED_RFC6901_POINTER_ARRAY", "NONNEGATIVE_SAFE_INTEGER",
    "POSITIVE_SAFE_INTEGER", "RECOMPUTED_PACKAGE_AGGREGATE_IDENTITY",
    "RECOMPUTED_SELF_EXCLUDING_SHA256", "REGEX", "STRING_OR_NULL_BY_BINDING",
    "SUBJECT_SPECIFIC_CLOSED_ENUM", "SUBJECT_SPECIFIC_EXACT",
    "SUBJECT_SPECIFIC_EXACT_INTEGER", "SUBJECT_SPECIFIC_EXACT_ORDERED_ARRAY",
    "SUBJECT_SPECIFIC_EXACT_ORDERED_CHECKS", "SUBJECT_SPECIFIC_EXACT_STRING",
    "SUBJECT_SPECIFIC_EXECUTABLE_RULE",
)
_DOMAIN_KIND_DIGEST = "367090b065b72d7fe1624f6644745257eaa87ce2ea2d515d414cd829a6fa1521"
_RULE_INVENTORY_DIGEST = "5a2553e2f08adf6cd4cba2427486d0e5a5e4659d7f600d39eb66da6b06b0e8c3"
_OWNER_INVENTORY_DIGEST = "f7703473a03698fc3e05e619544f6789de0a76bdfcdf6520264f77aba6d83617"


def _stable_inventory_digest(values: list[str]) -> str:
    raw = json.dumps(sorted(values), ensure_ascii=False, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def _domain_kind(contract: object) -> str:
    if type(contract) is not dict:
        _contract_error("UNKNOWN_DOMAIN_RULE", (), "domain contract is not an object")
    if "carrier" in contract:
        return "CARRIER_DOMAIN"
    kind = contract.get("kind")
    if kind not in _DOMAIN_KINDS:
        _contract_error("UNKNOWN_DOMAIN_RULE", (), f"unknown domain rule {kind!r}")
    return kind


def _validate_exact_value(
    value: object, expected: object, path: tuple[str | int, ...],
) -> None:
    if type(expected) is int and type(value) is bool:
        _contract_error("BOOLEAN_NOT_INTEGER", path, "Boolean is not an integer")
    if type(value) is not type(expected):
        _contract_error("WRONG_JSON_TYPE", path, "value has wrong JSON type")
    if value != expected:
        _contract_error("DOMAIN_VIOLATION", path, "value differs from closed domain")


def _validate_ordered_array(
    value: object, expected: tuple[object, ...], path: tuple[str | int, ...],
) -> None:
    if type(value) is not list:
        _contract_error("WRONG_JSON_TYPE", path, "array required")
    if len(value) != len(expected):
        _contract_error("ARRAY_CARDINALITY_MISMATCH", path, "array cardinality mismatch")
    if tuple(value) != expected:
        _contract_error("ORDER_MISMATCH", path, "array order mismatch")


def _validate_domain(
    value: object,
    contract: dict[str, Any],
    path: tuple[str | int, ...],
    *,
    root: dict[str, Any],
    expected: object = ...,
) -> None:
    kind = _domain_kind(contract)
    if kind == "EXACT":
        _validate_exact_value(value, contract["value"], path)
    elif kind == "ENUM":
        if value not in contract["values"] or not any(
            type(value) is type(member) for member in contract["values"]
        ):
            _contract_error("DOMAIN_VIOLATION", path, "value outside finite enum")
    elif kind == "REGEX":
        if type(value) is not str or re.fullmatch(contract["pattern"], value) is None:
            _contract_error("LEXICAL_GRAMMAR_FAILURE", path, "regex mismatch")
    elif kind in {"POSITIVE_SAFE_INTEGER", "CONTIGUOUS_POSITIVE_INTEGER"}:
        if type(value) is bool:
            _contract_error("BOOLEAN_NOT_INTEGER", path, "Boolean is not an integer")
        if type(value) is not int:
            _contract_error("WRONG_JSON_TYPE", path, "integer required")
        if not 0 < value <= 2**53 - 1:
            _contract_error("INTEGER_OUT_OF_RANGE", path, "positive safe integer required")
    elif kind == "NONNEGATIVE_SAFE_INTEGER":
        if type(value) is bool:
            _contract_error("BOOLEAN_NOT_INTEGER", path, "Boolean is not an integer")
        if type(value) is not int or not 0 <= value <= 2**53 - 1:
            _contract_error("INTEGER_OUT_OF_RANGE", path, "nonnegative safe integer required")
    elif kind in {"NONEMPTY_ASCII_TOKEN", "NONEMPTY_ASCII_PROPERTY_NAME"}:
        if type(value) is not str or re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", value) is None:
            _contract_error("LEXICAL_GRAMMAR_FAILURE", path, "ASCII identifier required")
    elif kind == "NONEMPTY_ORDERED_RFC6901_POINTER_ARRAY":
        if type(value) is not list or not value or any(
            type(item) is not str or (item != "" and not item.startswith("/"))
            for item in value
        ):
            _contract_error("LEXICAL_GRAMMAR_FAILURE", path, "ordered RFC 6901 pointers required")
    elif kind == "RECOMPUTED_SELF_EXCLUDING_SHA256":
        if value != _authority_identity(root):
            _contract_error("DOMAIN_VIOLATION", path, "self identity mismatch")
    elif kind == "RECOMPUTED_PACKAGE_AGGREGATE_IDENTITY":
        if value != _package_identity(root):
            _contract_error("DOMAIN_VIOLATION", path, "package identity mismatch")
    elif kind == "AUTHORITY_REFERENCE_OR_NULL":
        if value is not None:
            _assert_schema_shape(value, "AUTHORITY_REFERENCE_V1", path=path)
    elif kind == "STRING_OR_NULL_BY_BINDING":
        if value is not None and type(value) is not str:
            _contract_error("WRONG_JSON_TYPE", path, "string or null required")
    elif kind == "CARRIER_DOMAIN":
        carrier_domain = contract["domain"]
        if type(carrier_domain) is dict and "kind" in carrier_domain:
            _validate_domain(value, carrier_domain, path, root=root)
        elif type(carrier_domain) is not str or not any(token in carrier_domain for token in ("<64 lowercase hexadecimal>", "equal to recomputed")):
            _validate_exact_value(value, carrier_domain, path)
        elif type(value) is not str or re.fullmatch(r"sha256:[0-9a-f]{64}", value) is None:
            _contract_error("LEXICAL_GRAMMAR_FAILURE", path, "prefixed SHA-256 required")
    elif kind in {
        "COMPUTED_REFERENCE", "EXACT_ATTESTED_PREDECESSOR_ACCESSOR_VALUE",
        "EXACT_DESIGN_INPUT_IDENTITIES", "EXACT_ORDERED_AUTHORITY_REFERENCE_ARRAY",
        "EXACT_TEN_TRACKED_ENTRIES_ASCII_ORDER", "EXACT_TWO_SUBSTITUTIONS",
        "SUBJECT_SPECIFIC_CLOSED_ENUM", "SUBJECT_SPECIFIC_EXACT",
        "SUBJECT_SPECIFIC_EXACT_INTEGER", "SUBJECT_SPECIFIC_EXACT_ORDERED_ARRAY",
        "SUBJECT_SPECIFIC_EXACT_ORDERED_CHECKS", "SUBJECT_SPECIFIC_EXACT_STRING",
        "SUBJECT_SPECIFIC_EXECUTABLE_RULE",
    }:
        if "value" in contract:
            _validate_exact_value(value, contract["value"], path)
        elif expected is ...:
            _validate_jcs_domain(value, path)
    else:
        _contract_error("UNKNOWN_DOMAIN_RULE", path, f"unimplemented domain {kind}")
    if expected is not ...:
        _validate_exact_value(value, expected, path)


_USED_RULES = tuple(sorted({
    item["validation_rule"]
    for schema in SCHEMAS.values()
    for item in schema.get("properties", ())
}))
_USED_OWNERS = frozenset(
    json.dumps(item["source_owner"], sort_keys=True, separators=(",", ":"))
    for schema in SCHEMAS.values()
    for item in schema.get("properties", ())
)


def _make_rule_validator(rule: str):
    def validate_rule(
        value: object, contract: dict[str, Any], path: tuple[str | int, ...],
        root: dict[str, Any], expected: object,
    ) -> None:
        _validate_domain(value, contract, path, root=root, expected=expected)
    validate_rule.__name__ = "validate_rule_" + hashlib.sha256(rule.encode()).hexdigest()[:12]
    return validate_rule


_RULE_DISPATCH = {rule: _make_rule_validator(rule) for rule in _USED_RULES}


def _assert_source_owner(owner: object, path: tuple[str | int, ...]) -> None:
    frozen = json.dumps(owner, sort_keys=True, separators=(",", ":"))
    if frozen not in _USED_OWNERS:
        _contract_error("UNKNOWN_SOURCE_OWNER", path, "source owner is not closed")


def _assert_rule(
    rule: str,
    value: object,
    contract: dict[str, Any],
    path: tuple[str | int, ...],
    root: dict[str, Any],
    expected: object,
) -> None:
    validator = _RULE_DISPATCH.get(rule)
    if validator is None:
        _contract_error("UNKNOWN_VALIDATION_RULE", path, "validation rule is not closed")
    validator(value, contract, path, root, expected)


def _assert_schema_shape(
    value: object,
    schema_id: str,
    *,
    path: tuple[str | int, ...] = (),
    expected: object = ...,
    executed: set[str] | None = None,
) -> None:
    if schema_id not in SCHEMAS:
        _contract_error("UNRESOLVED_SCHEMA_REFERENCE", path, f"unknown schema {schema_id}")
    schema = SCHEMAS[schema_id]
    if "scalar_type" in schema:
        if _json_type(value) != schema["scalar_type"]:
            _contract_error("WRONG_JSON_TYPE", path, f"expected {schema['scalar_type']}")
        if "pattern" in schema and re.fullmatch(schema["pattern"], value) is None:
            _contract_error("LEXICAL_GRAMMAR_FAILURE", path, "scalar grammar mismatch")
        if schema_id == "RELATIVE_PATH_STRING" and (
            value.startswith("/") or ".." in Path(value).parts
        ):
            _contract_error("LEXICAL_GRAMMAR_FAILURE", path, "relative path required")
        if (
            schema_id == "RFC6901_POINTER_STRING"
            and value != ""
            and not value.startswith("/")
        ):
            _contract_error("LEXICAL_GRAMMAR_FAILURE", path, "RFC 6901 pointer required")
        if executed is not None:
            executed.add(schema_id)
        return
    union_variants = schema.get("union_variants", schema.get("variants"))
    if union_variants is not None:
        if value is None and "NULL" in union_variants:
            if executed is not None:
                executed.add(schema_id)
            return
        members = [member for member in union_variants if member != "NULL"]
        for member in members:
            member_executed: set[str] | None = (
                set() if executed is not None else None
            )
            try:
                _assert_schema_shape(
                    value,
                    member,
                    path=path,
                    expected=expected,
                    executed=member_executed,
                )
                if executed is not None:
                    executed.update(member_executed or ())
                    executed.add(schema_id)
                return
            except ContractValidationError:
                pass
        _contract_error("WRONG_JSON_TYPE", path, "no closed-union member matched")
    if type(value) is not dict:
        _contract_error("WRONG_JSON_TYPE", path, "object required")
    root = value
    order = tuple(schema["property_order"])
    observed = tuple(value)
    expected_keys = set(order)
    unknown = [key for key in observed if key not in expected_keys]
    if unknown:
        _contract_error("UNKNOWN_PROPERTY", path + (unknown[0],), "unknown property")
    missing = [key for key in order if key not in value]
    if missing:
        _contract_error("MISSING_REQUIRED_PROPERTY", path + (missing[0],), "required property missing")
    if observed != order:
        _contract_error("ORDER_MISMATCH", path, "property order mismatch")
    properties = schema["properties"]
    for position, item in enumerate(properties, 1):
        if type(item["ordinal"]) is not int or item["ordinal"] != position:
            _contract_error("ORDER_MISMATCH", path, "property ordinal mismatch")
        if item["name"] != order[position - 1]:
            _contract_error("ORDER_MISMATCH", path, "property name mismatch")
        if type(item["required"]) is not bool or item["required"] is not True:
            _contract_error("DOMAIN_VIOLATION", path, "required metadata is not exact true")
        if type(item["nullable"]) is not bool:
            _contract_error("DOMAIN_VIOLATION", path, "nullable metadata is not Boolean")
        child_path = path + (item["name"],)
        child = value[item["name"]]
        child_expected = ... if expected is ... else expected[item["name"]]
        if child is None:
            if not item["nullable"] and item["json_type"] != "NULL":
                _contract_error("NULL_PROHIBITED", child_path, "null prohibited")
        else:
            actual_type = _json_type(child)
            if item["json_type"] == "INTEGER" and type(child) is bool:
                _contract_error("BOOLEAN_NOT_INTEGER", child_path, "Boolean is not integer")
            if actual_type != item["json_type"]:
                _contract_error("WRONG_JSON_TYPE", child_path, f"expected {item['json_type']}")
        participation = item["identity_participation"]
        if participation not in {"INCLUDED", "EXCLUDED_SELF_IDENTITY", "NOT_IDENTITY_BEARING"}:
            _contract_error("DOMAIN_VIOLATION", child_path, "identity participation unknown")
        if participation == "EXCLUDED_SELF_IDENTITY" and not (
            item["name"] == "authority_identity"
            or (item["name"] == "value" and root.get("field_name") == "authority_identity")
        ):
            _contract_error("DOMAIN_VIOLATION", child_path, "illegal identity exclusion")
        _assert_source_owner(item["source_owner"], child_path)
        _assert_rule(
            item["validation_rule"], child, item["closed_value_or_domain"],
            child_path, root, child_expected,
        )
        nested = item["nested_schema"]
        if nested is not None:
            _assert_schema_shape(child, nested, path=child_path, expected=child_expected, executed=executed)
        array_schema = item["array_item_schema"]
        if array_schema is not None:
            if array_schema not in SCHEMAS:
                _contract_error("UNRESOLVED_SCHEMA_REFERENCE", child_path, "array schema unresolved")
            for index, member in enumerate(child):
                member_expected = ... if child_expected is ... else child_expected[index]
                _assert_schema_shape(member, array_schema, path=child_path + (index,), expected=member_expected, executed=executed)

    if executed is not None:
        executed.add(schema_id)


def _assert_exact_schema_document(
    value: dict[str, Any], expected: dict[str, Any], schema_id: str,
) -> None:
    _assert_schema_shape(value, schema_id, expected=expected)
    _validate_exact_value(value, expected, ())


_VOLATILE_KEYS = frozenset({
    "timestamp", "date", "datetime", "hostname", "username", "environment",
    "environment_variables", "temporary_path", "machine_id", "execution_id",
})


def _reject_volatile_metadata(value: object, path: tuple[str | int, ...] = ()) -> None:
    if type(value) is dict:
        for key, child in value.items():
            if key.lower() in _VOLATILE_KEYS:
                _contract_error("UNKNOWN_PROPERTY", path + (key,), "volatile metadata prohibited")
            _reject_volatile_metadata(child, path + (key,))
    elif type(value) is list:
        for index, child in enumerate(value):
            _reject_volatile_metadata(child, path + (index,))
    elif type(value) is str and (value.startswith("/") or re.match(r"^[A-Za-z]:[\\\\/]", value)):
        _contract_error("DOMAIN_VIOLATION", path, "absolute path prohibited")


def _resolve_projection(document: object, pointer: str) -> object:
    if pointer == "":
        return document
    value = document
    for raw in pointer.split("/")[1:]:
        token = raw.replace("~1", "/").replace("~0", "~")
        if type(value) is list:
            value = value[int(token)]
        else:
            value = value[token]
    return value


def _assert_observed_check(observed_record: dict[str, Any], verification_name: str, check_id: str) -> None:
    expected_record = next(item for item in VERIFICATION_INVENTORIES[verification_name] if item["check_id"] == check_id)
    assert observed_record == expected_record, check_id

def _assert_source_pointers_13(subject: dict[str, Any]) -> None:
    owners = {
        "sha256:283556191a0e960f7c1817c3805ea3facef3830fa4fe2cb5d99d1486245d2d10": _json(S13_AUTHORITY),
        "sha256:abe64bf7e7e9a677da36e82567277135a6c08c15a8d115bf990174c4e3cfe8ce": _json(R5_BRIDGE),
    }
    rows = subject["source_token_mapping"]
    assert len(rows) == 13
    for index, row in enumerate(rows):
        assert row["source_identity"] in owners, (index, row["source_identity"])
        resolved = _resolve_projection(owners[row["source_identity"]], row["source_pointer"])
        assert resolved == row["source_value"], (index, row["source_pointer"])
        assert row["target_field"] in subject["serialization_fields"], index
        assert subject["serialization_fields"][row["target_field"]] == row["target_value"], index

def _schema_property(
    schema_id: str,
    field_name: str,
) -> dict[str, Any]:
    schema = SCHEMAS[schema_id]
    matches = tuple(
        item
        for item in schema["properties"]
        if item["name"] == field_name
    )
    assert len(matches) == 1, (schema_id, field_name)
    return matches[0]


def _assert_closed_field(
    subject: dict[str, Any],
    schema_id: str,
    field_name: str,
) -> object:
    item = _schema_property(schema_id, field_name)
    assert field_name in subject, (schema_id, field_name)

    value = subject[field_name]
    path = (field_name,)

    if value is None:
        if not item["nullable"] and item["json_type"] != "NULL":
            _contract_error(
                "NULL_PROHIBITED",
                path,
                "null prohibited",
            )
    else:
        actual_type = _json_type(value)
        if item["json_type"] == "INTEGER" and type(value) is bool:
            _contract_error(
                "BOOLEAN_NOT_INTEGER",
                path,
                "Boolean is not integer",
            )
        if actual_type != item["json_type"]:
            _contract_error(
                "WRONG_JSON_TYPE",
                path,
                f"expected {item['json_type']}",
            )

    _assert_source_owner(item["source_owner"], path)
    _assert_rule(
        item["validation_rule"],
        value,
        item["closed_value_or_domain"],
        path,
        subject,
        ...,
    )

    nested = item["nested_schema"]
    if nested is not None:
        _assert_schema_shape(
            value,
            nested,
            path=path,
        )

    array_schema = item["array_item_schema"]
    if array_schema is not None:
        for index, member in enumerate(value):
            _assert_schema_shape(
                member,
                array_schema,
                path=path + (index,),
            )

    return value


def _whole_authority_reference(
    authority: dict[str, Any],
) -> dict[str, Any]:
    return {
        "authority_kind": authority["authority_kind"],
        "authority_identity": _authority_identity(authority),
        "version_field": "contract_version",
        "version": authority["contract_version"],
        "selector_kind": "WHOLE_AUTHORITY",
        "selector_value": None,
    }


def _attested_predecessor_references() -> tuple[
    dict[str, Any],
    dict[str, Any],
]:
    attested = APPROVED["predecessor_attestations"]
    assert _sha(PRODUCTION_REGISTRY) == (
        attested["production_file_sha256"]
    )

    production = get_future_package_contract_authority()
    manifest = production.manifest_contract_authority

    manifest_reference = {
        "authority_kind": (
            "MDE_A1_S21_FUTURE_MANIFEST_CONTRACT_AUTHORITY"
        ),
        "authority_identity": manifest.contract_identity,
        "version_field": "contract_version",
        "version": manifest.contract_version,
        "selector_kind": "WHOLE_AUTHORITY",
        "selector_value": None,
    }
    package_reference = {
        "authority_kind": "MDE_FUTURE_TEMPORAL_PACKAGE_CONTRACT",
        "authority_identity": production.contract_identity,
        "version_field": "contract_version",
        "version": production.contract_version,
        "selector_kind": "WHOLE_AUTHORITY",
        "selector_value": None,
    }

    return manifest_reference, package_reference


def check_future_manifest_contract_authority_01_top_level_schema_exact(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'future_manifest_contract_authority_verification.json', 'TOP_LEVEL_SCHEMA_EXACT')
    _assert_schema_shape(subject, 'FUTURE_MANIFEST_AUTHORITY_V2')
    return True

def check_future_manifest_contract_authority_02_stored_bytes_canonical(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'future_manifest_contract_authority_verification.json', 'STORED_BYTES_CANONICAL')
    assert subject_path.read_bytes() == _jcs(subject) + b"\n"
    return True

def check_future_manifest_contract_authority_03_authority_identity_recomputed(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'future_manifest_contract_authority_verification.json', 'AUTHORITY_IDENTITY_RECOMPUTED')
    _validate_jcs_domain({key: value for key, value in subject.items() if key != "authority_identity"})
    assert subject["authority_identity"] == _authority_identity(subject)
    return True

def check_future_manifest_contract_authority_04_identity_contract_exact(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'future_manifest_contract_authority_verification.json', 'IDENTITY_CONTRACT_EXACT')
    _assert_closed_field(subject, 'FUTURE_MANIFEST_AUTHORITY_V2', "identity_contract")
    return True

def check_future_manifest_contract_authority_05_versions_exact(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'future_manifest_contract_authority_verification.json', 'VERSIONS_EXACT')
    _assert_closed_field(subject, 'FUTURE_MANIFEST_AUTHORITY_V2', "schema_version")
    _assert_closed_field(subject, 'FUTURE_MANIFEST_AUTHORITY_V2', "contract_version")
    return True

def check_future_manifest_contract_authority_06_predecessor_attestation_exact(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'future_manifest_contract_authority_verification.json', 'PREDECESSOR_ATTESTATION_EXACT')
    manifest_reference, _ = _attested_predecessor_references()
    assert subject["predecessor_authority_reference"] == (
        manifest_reference
    )
    return True

def check_future_manifest_contract_authority_07_serialization_parent_recomputed(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'future_manifest_contract_authority_verification.json', 'SERIALIZATION_PARENT_RECOMPUTED')
    serialization = EXPECTED_AUTHORITIES[
        "manifest_serialization_contract.json"
    ]
    assert subject["serialization_authority_reference"] == (
        _whole_authority_reference(serialization)
    )
    return True

def check_future_manifest_contract_authority_08_document_keys_exact(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'future_manifest_contract_authority_verification.json', 'DOCUMENT_KEYS_EXACT')
    production = get_future_package_contract_authority()
    assert subject["required_document_keys"] == list(
        production.manifest_contract_authority.required_document_keys
    )
    return True

def check_future_manifest_contract_authority_09_ordered_artifacts_exact(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'future_manifest_contract_authority_verification.json', 'ORDERED_ARTIFACTS_EXACT')
    production = get_future_package_contract_authority()
    assert subject["ordered_artifacts"] == list(
        production.manifest_contract_authority.ordered_artifacts
    )
    return True

def check_future_manifest_contract_authority_10_artifact_value_keys_exact(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'future_manifest_contract_authority_verification.json', 'ARTIFACT_VALUE_KEYS_EXACT')
    production = get_future_package_contract_authority()
    assert subject["artifact_value_keys"] == list(
        production.manifest_contract_authority.artifact_value_keys
    )
    return True

def check_future_manifest_contract_authority_11_self_exclusion_exact(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'future_manifest_contract_authority_verification.json', 'SELF_EXCLUSION_EXACT')
    _assert_closed_field(
        subject,
        "FUTURE_MANIFEST_AUTHORITY_V2",
        "manifest_self_excluded",
    )
    return True

def check_future_manifest_contract_authority_12_canonical_document_exact(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'future_manifest_contract_authority_verification.json', 'CANONICAL_DOCUMENT_EXACT')
    _assert_closed_field(
        subject,
        "FUTURE_MANIFEST_AUTHORITY_V2",
        "exact_document_keys",
    )
    _assert_closed_field(
        subject,
        "FUTURE_MANIFEST_AUTHORITY_V2",
        "canonical_json_required",
    )
    return True

def check_future_manifest_contract_authority_13_scientific_invariance(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'future_manifest_contract_authority_verification.json', 'SCIENTIFIC_INVARIANCE')
    _assert_closed_field(subject, 'FUTURE_MANIFEST_AUTHORITY_V2', "scientific_invariance")
    return True

def check_future_package_contract_authority_01_top_level_schema_exact(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'future_package_contract_authority_verification.json', 'TOP_LEVEL_SCHEMA_EXACT')
    _assert_schema_shape(subject, 'FUTURE_PACKAGE_AUTHORITY_V2')
    return True

def check_future_package_contract_authority_02_stored_bytes_canonical(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'future_package_contract_authority_verification.json', 'STORED_BYTES_CANONICAL')
    assert subject_path.read_bytes() == _jcs(subject) + b"\n"
    return True

def check_future_package_contract_authority_03_authority_identity_recomputed(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'future_package_contract_authority_verification.json', 'AUTHORITY_IDENTITY_RECOMPUTED')
    _validate_jcs_domain({key: value for key, value in subject.items() if key != "authority_identity"})
    assert subject["authority_identity"] == _authority_identity(subject)
    return True

def check_future_package_contract_authority_04_identity_contract_exact(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'future_package_contract_authority_verification.json', 'IDENTITY_CONTRACT_EXACT')
    _assert_closed_field(subject, 'FUTURE_PACKAGE_AUTHORITY_V2', "identity_contract")
    return True

def check_future_package_contract_authority_05_versions_exact(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'future_package_contract_authority_verification.json', 'VERSIONS_EXACT')
    _assert_closed_field(subject, 'FUTURE_PACKAGE_AUTHORITY_V2', "schema_version")
    _assert_closed_field(subject, 'FUTURE_PACKAGE_AUTHORITY_V2', "contract_version")
    return True

def check_future_package_contract_authority_06_predecessor_attestation_exact(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'future_package_contract_authority_verification.json', 'PREDECESSOR_ATTESTATION_EXACT')
    _, package_reference = _attested_predecessor_references()
    assert subject["predecessor_authority_reference"] == (
        package_reference
    )
    return True

def check_future_package_contract_authority_07_manifest_parent_recomputed(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'future_package_contract_authority_verification.json', 'MANIFEST_PARENT_RECOMPUTED')
    manifest = EXPECTED_AUTHORITIES[
        "future_manifest_contract_authority.json"
    ]
    assert subject["manifest_authority_reference"] == (
        _whole_authority_reference(manifest)
    )
    return True

def check_future_package_contract_authority_08_role_exact(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'future_package_contract_authority_verification.json', 'ROLE_EXACT')
    _assert_closed_field(
        subject,
        "FUTURE_PACKAGE_AUTHORITY_V2",
        "role",
    )
    return True

def check_future_package_contract_authority_09_manifest_path_exact(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'future_package_contract_authority_verification.json', 'MANIFEST_PATH_EXACT')
    production = get_future_package_contract_authority()
    assert subject["manifest_path"] == production.manifest_path
    return True

def check_future_package_contract_authority_10_declared_inventory_exact(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'future_package_contract_authority_verification.json', 'DECLARED_INVENTORY_EXACT')
    production = get_future_package_contract_authority()
    assert subject["declared_inventory"] == list(
        production.declared_inventory
    )
    return True

def check_future_package_contract_authority_11_cardinality_exact(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'future_package_contract_authority_verification.json', 'CARDINALITY_EXACT')
    production = get_future_package_contract_authority()
    assert type(subject["expected_cardinality"]) is int
    assert subject["expected_cardinality"] == (
        production.expected_cardinality
    )
    assert subject["expected_cardinality"] == len(
        subject["declared_inventory"]
    )
    return True

def check_future_package_contract_authority_12_prohibited_paths_exact(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'future_package_contract_authority_verification.json', 'PROHIBITED_PATHS_EXACT')
    production = get_future_package_contract_authority()
    assert subject["prohibited_paths"] == list(
        production.prohibited_paths
    )
    assert subject["allow_nested_declared_paths"] is (
        production.allow_nested_declared_paths
    )
    return True

def check_future_package_contract_authority_13_no_s21_back_reference(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'future_package_contract_authority_verification.json', 'NO_S21_BACK_REFERENCE')
    _assert_schema_shape(
        subject,
        "FUTURE_PACKAGE_AUTHORITY_V2",
    )
    assert "s21_manifest_execution_binding" not in json.dumps(
        subject,
        sort_keys=True,
    )
    return True

def check_manifest_serialization_contract_01_top_level_schema_exact(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'manifest_serialization_contract_verification.json', 'TOP_LEVEL_SCHEMA_EXACT')
    _assert_schema_shape(subject, 'MANIFEST_SERIALIZATION_CONTRACT_V2')
    return True

def check_manifest_serialization_contract_02_stored_bytes_canonical(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'manifest_serialization_contract_verification.json', 'STORED_BYTES_CANONICAL')
    assert subject_path.read_bytes() == _jcs(subject) + b"\n"
    return True

def check_manifest_serialization_contract_03_authority_identity_recomputed(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'manifest_serialization_contract_verification.json', 'AUTHORITY_IDENTITY_RECOMPUTED')
    _validate_jcs_domain({key: value for key, value in subject.items() if key != "authority_identity"})
    assert subject["authority_identity"] == _authority_identity(subject)
    return True

def check_manifest_serialization_contract_04_identity_contract_exact(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'manifest_serialization_contract_verification.json', 'IDENTITY_CONTRACT_EXACT')
    _assert_closed_field(subject, 'MANIFEST_SERIALIZATION_CONTRACT_V2', "identity_contract")
    return True

def check_manifest_serialization_contract_05_versions_exact(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'manifest_serialization_contract_verification.json', 'VERSIONS_EXACT')
    _assert_closed_field(subject, 'MANIFEST_SERIALIZATION_CONTRACT_V2', "schema_version")
    _assert_closed_field(subject, 'MANIFEST_SERIALIZATION_CONTRACT_V2', "contract_version")
    return True

def check_manifest_serialization_contract_06_source_references_exact(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(
        observed_record,
        "manifest_serialization_contract_verification.json",
        "SOURCE_REFERENCES_EXACT",
    )

    references = subject["source_authority_references"]
    assert type(references) is list
    assert len(references) == 2

    for index, reference in enumerate(references):
        _assert_schema_shape(
            reference,
            "AUTHORITY_REFERENCE_V1",
            path=("source_authority_references", index),
        )

    s13 = _json(S13_AUTHORITY)
    bridge = _json(R5_BRIDGE)

    assert references[0] == {
        "authority_kind": (
            "MDE_GENERATION_2_TEMPORAL_STABILITY_"
            "PREREGISTRATION_R3"
        ),
        "authority_identity": "sha256:" + _sha(S13_AUTHORITY),
        "version_field": "contract_version",
        "version": s13["contract_version"],
        "selector_kind": "WHOLE_AUTHORITY",
        "selector_value": None,
    }
    assert references[1] == {
        "authority_kind": bridge["design_kind"],
        "authority_identity": "sha256:" + _sha(R5_BRIDGE),
        "version_field": "design_version",
        "version": bridge["design_version"],
        "selector_kind": "WHOLE_AUTHORITY",
        "selector_value": None,
    }, (
        "SOURCE_REFERENCES_EXACT",
        1,
        "r5_bridge_design_version",
    )

    assert bridge["design_kind"] == (
        "A7_VALIDATED_MANIFEST_TREE_BRIDGE_CLOSURE"
    )
    assert bridge["design_version"] == 5
    return True


def check_manifest_serialization_contract_07_serialization_fields_13_exact(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'manifest_serialization_contract_verification.json', 'SERIALIZATION_FIELDS_13_EXACT')
    _assert_source_pointers_13(subject)
    derived = {
        row["target_field"]: row["target_value"]
        for row in subject["source_token_mapping"]
    }
    assert len(derived) == 13
    assert subject["serialization_fields"] == derived
    _assert_schema_shape(
        subject["serialization_fields"],
        "SERIALIZATION_FIELDS_V2",
    )
    return True

def check_manifest_serialization_contract_08_source_pointers_13_resolve(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'manifest_serialization_contract_verification.json', 'SOURCE_POINTERS_13_RESOLVE')
    _assert_source_pointers_13(subject)
    return True

def check_manifest_serialization_contract_09_mapping_rows_13_exact(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'manifest_serialization_contract_verification.json', 'MAPPING_ROWS_13_EXACT')
    rows = subject["source_token_mapping"]
    assert len(rows) == 13
    assert len({row["target_field"] for row in rows}) == 13
    _assert_source_pointers_13(subject)
    for index, row in enumerate(rows):
        _assert_schema_shape(
            row,
            "SERIALIZATION_MAPPING_UNION_V2",
            path=("source_token_mapping", index),
        )
    return True

def check_manifest_serialization_contract_10_normalization_and_repair_prohibited(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'manifest_serialization_contract_verification.json', 'NORMALIZATION_AND_REPAIR_PROHIBITED')
    fields = subject["serialization_fields"]
    assert type(fields["normalization_permitted"]) is bool
    assert fields["normalization_permitted"] is False
    assert type(fields["repair_permitted"]) is bool
    assert fields["repair_permitted"] is False
    _assert_source_pointers_13(subject)
    return True

def check_manifest_serialization_contract_11_scientific_invariance(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 'manifest_serialization_contract_verification.json', 'SCIENTIFIC_INVARIANCE')
    _assert_closed_field(subject, 'MANIFEST_SERIALIZATION_CONTRACT_V2', "scientific_invariance")
    return True

def check_s21_manifest_execution_binding_01_top_level_schema_exact(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 's21_manifest_execution_binding_verification.json', 'TOP_LEVEL_SCHEMA_EXACT')
    _assert_schema_shape(subject, 'S21_BINDING_V2')
    return True

def check_s21_manifest_execution_binding_02_stored_bytes_canonical(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 's21_manifest_execution_binding_verification.json', 'STORED_BYTES_CANONICAL')
    assert subject_path.read_bytes() == _jcs(subject) + b"\n"
    return True

def check_s21_manifest_execution_binding_03_authority_identity_recomputed(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 's21_manifest_execution_binding_verification.json', 'AUTHORITY_IDENTITY_RECOMPUTED')
    _validate_jcs_domain({key: value for key, value in subject.items() if key != "authority_identity"})
    assert subject["authority_identity"] == _authority_identity(subject)
    return True

def check_s21_manifest_execution_binding_04_identity_contract_exact(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 's21_manifest_execution_binding_verification.json', 'IDENTITY_CONTRACT_EXACT')
    _assert_closed_field(subject, 'S21_BINDING_V2', "identity_contract")
    return True

def check_s21_manifest_execution_binding_05_versions_exact(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 's21_manifest_execution_binding_verification.json', 'VERSIONS_EXACT')
    _assert_closed_field(subject, 'S21_BINDING_V2', "schema_version")
    _assert_closed_field(subject, 'S21_BINDING_V2', "contract_version")
    return True

def check_s21_manifest_execution_binding_06_fields_16_exact(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 's21_manifest_execution_binding_verification.json', 'FIELDS_16_EXACT')
    schema = SCHEMAS["S21_BINDING_V2"]
    ordered_fields = tuple(
        item["name"]
        for item in sorted(
            schema["properties"],
            key=lambda item: item["ordinal"],
        )
    )
    assert len(ordered_fields) == 16
    assert tuple(subject) == ordered_fields
    _assert_schema_shape(subject, "S21_BINDING_V2")
    return True

def check_s21_manifest_execution_binding_07_identity_participation_15_exact(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(
        observed_record,
        "s21_manifest_execution_binding_verification.json",
        "IDENTITY_PARTICIPATION_15_EXACT",
    )

    properties = tuple(
        sorted(
            SCHEMAS["S21_BINDING_V2"]["properties"],
            key=lambda item: item["ordinal"],
        )
    )
    assert len(properties) == 16
    assert tuple(item["ordinal"] for item in properties) == tuple(
        range(1, 17)
    )
    assert tuple(item["name"] for item in properties) == tuple(
        subject
    )

    included = tuple(
        item["name"]
        for item in properties
        if item["identity_participation"] == "INCLUDED"
    )
    excluded = tuple(
        item["name"]
        for item in properties
        if item["identity_participation"]
        == "EXCLUDED_SELF_IDENTITY"
    )
    other = tuple(
        item["name"]
        for item in properties
        if item["identity_participation"] not in {
            "INCLUDED",
            "EXCLUDED_SELF_IDENTITY",
        }
    )

    assert len(included) == 15
    assert excluded == ("authority_identity",)
    assert other == ()

    specialized = tuple(
        APPROVED["specialized_s21_schema_ids"]
    )
    assert len(specialized) == 16

    specialized_field_names = []
    for schema_id in specialized:
        example = _example_for_schema(schema_id)
        _assert_schema_shape(example, schema_id)
        specialized_field_names.append(example["field_name"])

    assert tuple(specialized_field_names) == tuple(
        item["name"] for item in properties
    )
    return True


def check_s21_manifest_execution_binding_08_global_a1_s21_reference_exact(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 's21_manifest_execution_binding_verification.json', 'GLOBAL_A1_S21_REFERENCE_EXACT')
    contract = get_source_contract("S21")
    assert contract.contract_id == "S21"
    assert get_contract_version() == 1
    assert contract.authority.a1_contract_version == 1
    reference = subject["global_a1_reference"]
    _assert_schema_shape(
        reference,
        "AUTHORITY_REFERENCE_V1",
    )
    authority_identity = "sha256:" + _sha(A1_AUTHORITY)
    assert authority_identity == (
        "sha256:"
        "83bedcfe702e0ba4c571e147400b2e6ab285d3cc77551421f3d725c0153893f2"
    )
    assert reference == {
        "authority_kind": (
            "MDE_GENERATION_2_TEMPORAL_STABILITY_"
            "A1_AUTHORITATIVE_SOURCE_CONTRACT"
        ),
        "authority_identity": authority_identity,
        "version_field": "contract_version",
        "version": contract.authority.a1_contract_version,
        "selector_kind": "SOURCE_CONTRACT_ID",
        "selector_value": contract.contract_id,
    }
    return True

def check_s21_manifest_execution_binding_09_runtime_version_2(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 's21_manifest_execution_binding_verification.json', 'RUNTIME_VERSION_2')
    contract = get_source_contract("S21")
    runtime = contract.runtime_observation_contract
    assert runtime is not None
    assert type(subject["runtime_contract_version"]) is int
    assert subject["runtime_contract_version"] == (
        runtime.runtime_contract_version
    )
    assert subject["runtime_contract_version"] == 2
    return True

def check_s21_manifest_execution_binding_10_successor_references_recomputed(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 's21_manifest_execution_binding_verification.json', 'SUCCESSOR_REFERENCES_RECOMPUTED')
    serialization = EXPECTED_AUTHORITIES[
        "manifest_serialization_contract.json"
    ]
    manifest = EXPECTED_AUTHORITIES[
        "future_manifest_contract_authority.json"
    ]
    package = EXPECTED_AUTHORITIES[
        "future_package_contract_authority.json"
    ]
    assert subject["serialization_authority_reference"] == (
        _whole_authority_reference(serialization)
    )
    assert subject["future_manifest_authority_reference"] == (
        _whole_authority_reference(manifest)
    )
    assert subject["future_package_authority_reference"] == (
        _whole_authority_reference(package)
    )
    assert package["manifest_authority_reference"] == (
        _whole_authority_reference(manifest)
    )
    return True

def check_s21_manifest_execution_binding_11_no_global_a1_successor(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 's21_manifest_execution_binding_verification.json', 'NO_GLOBAL_A1_SUCCESSOR')
    global_reference = subject["global_a1_reference"]
    successor_identities = {
        subject["serialization_authority_reference"][
            "authority_identity"
        ],
        subject["future_manifest_authority_reference"][
            "authority_identity"
        ],
        subject["future_package_authority_reference"][
            "authority_identity"
        ],
    }
    assert global_reference["authority_identity"] not in (
        successor_identities
    )
    assert global_reference["selector_kind"] == (
        "SOURCE_CONTRACT_ID"
    )
    assert global_reference["selector_value"] == "S21"
    assert global_reference["version"] == 1
    return True

def check_s21_manifest_execution_binding_12_scientific_invariance(*, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any], observed_record: dict[str, Any]) -> bool:
    _assert_observed_check(observed_record, 's21_manifest_execution_binding_verification.json', 'SCIENTIFIC_INVARIANCE')
    _assert_closed_field(subject, 'S21_BINDING_V2', "scientific_invariance")
    return True

_CHECK_DISPATCH = {
    ('future_manifest_contract_authority_verification.json', 'TOP_LEVEL_SCHEMA_EXACT'): check_future_manifest_contract_authority_01_top_level_schema_exact,
    ('future_manifest_contract_authority_verification.json', 'STORED_BYTES_CANONICAL'): check_future_manifest_contract_authority_02_stored_bytes_canonical,
    ('future_manifest_contract_authority_verification.json', 'AUTHORITY_IDENTITY_RECOMPUTED'): check_future_manifest_contract_authority_03_authority_identity_recomputed,
    ('future_manifest_contract_authority_verification.json', 'IDENTITY_CONTRACT_EXACT'): check_future_manifest_contract_authority_04_identity_contract_exact,
    ('future_manifest_contract_authority_verification.json', 'VERSIONS_EXACT'): check_future_manifest_contract_authority_05_versions_exact,
    ('future_manifest_contract_authority_verification.json', 'PREDECESSOR_ATTESTATION_EXACT'): check_future_manifest_contract_authority_06_predecessor_attestation_exact,
    ('future_manifest_contract_authority_verification.json', 'SERIALIZATION_PARENT_RECOMPUTED'): check_future_manifest_contract_authority_07_serialization_parent_recomputed,
    ('future_manifest_contract_authority_verification.json', 'DOCUMENT_KEYS_EXACT'): check_future_manifest_contract_authority_08_document_keys_exact,
    ('future_manifest_contract_authority_verification.json', 'ORDERED_ARTIFACTS_EXACT'): check_future_manifest_contract_authority_09_ordered_artifacts_exact,
    ('future_manifest_contract_authority_verification.json', 'ARTIFACT_VALUE_KEYS_EXACT'): check_future_manifest_contract_authority_10_artifact_value_keys_exact,
    ('future_manifest_contract_authority_verification.json', 'SELF_EXCLUSION_EXACT'): check_future_manifest_contract_authority_11_self_exclusion_exact,
    ('future_manifest_contract_authority_verification.json', 'CANONICAL_DOCUMENT_EXACT'): check_future_manifest_contract_authority_12_canonical_document_exact,
    ('future_manifest_contract_authority_verification.json', 'SCIENTIFIC_INVARIANCE'): check_future_manifest_contract_authority_13_scientific_invariance,
    ('future_package_contract_authority_verification.json', 'TOP_LEVEL_SCHEMA_EXACT'): check_future_package_contract_authority_01_top_level_schema_exact,
    ('future_package_contract_authority_verification.json', 'STORED_BYTES_CANONICAL'): check_future_package_contract_authority_02_stored_bytes_canonical,
    ('future_package_contract_authority_verification.json', 'AUTHORITY_IDENTITY_RECOMPUTED'): check_future_package_contract_authority_03_authority_identity_recomputed,
    ('future_package_contract_authority_verification.json', 'IDENTITY_CONTRACT_EXACT'): check_future_package_contract_authority_04_identity_contract_exact,
    ('future_package_contract_authority_verification.json', 'VERSIONS_EXACT'): check_future_package_contract_authority_05_versions_exact,
    ('future_package_contract_authority_verification.json', 'PREDECESSOR_ATTESTATION_EXACT'): check_future_package_contract_authority_06_predecessor_attestation_exact,
    ('future_package_contract_authority_verification.json', 'MANIFEST_PARENT_RECOMPUTED'): check_future_package_contract_authority_07_manifest_parent_recomputed,
    ('future_package_contract_authority_verification.json', 'ROLE_EXACT'): check_future_package_contract_authority_08_role_exact,
    ('future_package_contract_authority_verification.json', 'MANIFEST_PATH_EXACT'): check_future_package_contract_authority_09_manifest_path_exact,
    ('future_package_contract_authority_verification.json', 'DECLARED_INVENTORY_EXACT'): check_future_package_contract_authority_10_declared_inventory_exact,
    ('future_package_contract_authority_verification.json', 'CARDINALITY_EXACT'): check_future_package_contract_authority_11_cardinality_exact,
    ('future_package_contract_authority_verification.json', 'PROHIBITED_PATHS_EXACT'): check_future_package_contract_authority_12_prohibited_paths_exact,
    ('future_package_contract_authority_verification.json', 'NO_S21_BACK_REFERENCE'): check_future_package_contract_authority_13_no_s21_back_reference,
    ('manifest_serialization_contract_verification.json', 'TOP_LEVEL_SCHEMA_EXACT'): check_manifest_serialization_contract_01_top_level_schema_exact,
    ('manifest_serialization_contract_verification.json', 'STORED_BYTES_CANONICAL'): check_manifest_serialization_contract_02_stored_bytes_canonical,
    ('manifest_serialization_contract_verification.json', 'AUTHORITY_IDENTITY_RECOMPUTED'): check_manifest_serialization_contract_03_authority_identity_recomputed,
    ('manifest_serialization_contract_verification.json', 'IDENTITY_CONTRACT_EXACT'): check_manifest_serialization_contract_04_identity_contract_exact,
    ('manifest_serialization_contract_verification.json', 'VERSIONS_EXACT'): check_manifest_serialization_contract_05_versions_exact,
    ('manifest_serialization_contract_verification.json', 'SOURCE_REFERENCES_EXACT'): check_manifest_serialization_contract_06_source_references_exact,
    ('manifest_serialization_contract_verification.json', 'SERIALIZATION_FIELDS_13_EXACT'): check_manifest_serialization_contract_07_serialization_fields_13_exact,
    ('manifest_serialization_contract_verification.json', 'SOURCE_POINTERS_13_RESOLVE'): check_manifest_serialization_contract_08_source_pointers_13_resolve,
    ('manifest_serialization_contract_verification.json', 'MAPPING_ROWS_13_EXACT'): check_manifest_serialization_contract_09_mapping_rows_13_exact,
    ('manifest_serialization_contract_verification.json', 'NORMALIZATION_AND_REPAIR_PROHIBITED'): check_manifest_serialization_contract_10_normalization_and_repair_prohibited,
    ('manifest_serialization_contract_verification.json', 'SCIENTIFIC_INVARIANCE'): check_manifest_serialization_contract_11_scientific_invariance,
    ('s21_manifest_execution_binding_verification.json', 'TOP_LEVEL_SCHEMA_EXACT'): check_s21_manifest_execution_binding_01_top_level_schema_exact,
    ('s21_manifest_execution_binding_verification.json', 'STORED_BYTES_CANONICAL'): check_s21_manifest_execution_binding_02_stored_bytes_canonical,
    ('s21_manifest_execution_binding_verification.json', 'AUTHORITY_IDENTITY_RECOMPUTED'): check_s21_manifest_execution_binding_03_authority_identity_recomputed,
    ('s21_manifest_execution_binding_verification.json', 'IDENTITY_CONTRACT_EXACT'): check_s21_manifest_execution_binding_04_identity_contract_exact,
    ('s21_manifest_execution_binding_verification.json', 'VERSIONS_EXACT'): check_s21_manifest_execution_binding_05_versions_exact,
    ('s21_manifest_execution_binding_verification.json', 'FIELDS_16_EXACT'): check_s21_manifest_execution_binding_06_fields_16_exact,
    ('s21_manifest_execution_binding_verification.json', 'IDENTITY_PARTICIPATION_15_EXACT'): check_s21_manifest_execution_binding_07_identity_participation_15_exact,
    ('s21_manifest_execution_binding_verification.json', 'GLOBAL_A1_S21_REFERENCE_EXACT'): check_s21_manifest_execution_binding_08_global_a1_s21_reference_exact,
    ('s21_manifest_execution_binding_verification.json', 'RUNTIME_VERSION_2'): check_s21_manifest_execution_binding_09_runtime_version_2,
    ('s21_manifest_execution_binding_verification.json', 'SUCCESSOR_REFERENCES_RECOMPUTED'): check_s21_manifest_execution_binding_10_successor_references_recomputed,
    ('s21_manifest_execution_binding_verification.json', 'NO_GLOBAL_A1_SUCCESSOR'): check_s21_manifest_execution_binding_11_no_global_a1_successor,
    ('s21_manifest_execution_binding_verification.json', 'SCIENTIFIC_INVARIANCE'): check_s21_manifest_execution_binding_12_scientific_invariance,
}

def _verification_dispatch(check_id: str, *, verification_name: str, subject: dict[str, Any], subject_path: Path, expected: dict[str, Any]) -> bool:
    key = (verification_name, check_id)
    function = _CHECK_DISPATCH.get(key)
    if function is None:
        raise KeyError(f"unknown verification check: {key}")
    record = next(item for item in VERIFICATION_INVENTORIES[verification_name] if item["check_id"] == check_id)
    return function(subject=subject, subject_path=subject_path, expected=expected, observed_record=record)

def _materialize_schema_order(value: object, schema_id: str) -> object:
    schema = SCHEMAS[schema_id]
    union_variants = schema.get("union_variants", schema.get("variants"))
    if union_variants is not None:
        if value is None:
            return None
        candidates = [member for member in union_variants if member != "NULL"]
        discriminator = schema.get("discriminator")
        if discriminator is not None:
            selected = []
            for member in candidates:
                member_schema = SCHEMAS[member]
                field = next(
                    item for item in member_schema["properties"]
                    if item["name"] == discriminator
                )
                domain = field["closed_value_or_domain"]
                if domain.get("value") == value[discriminator]:
                    selected.append(member)
            candidates = selected
        schema_id = candidates[0]
        schema = SCHEMAS[schema_id]
    if type(value) is not dict or "properties" not in schema:
        return copy.deepcopy(value)
    result: dict[str, Any] = {}
    by_name = {item["name"]: item for item in schema["properties"]}
    for name in schema["property_order"]:
        item = by_name[name]
        child = value[name]
        if item["nested_schema"] is not None and child is not None:
            child = _materialize_schema_order(child, item["nested_schema"])
        elif item["array_item_schema"] is not None:
            child = [
                _materialize_schema_order(member, item["array_item_schema"])
                for member in child
            ]
        else:
            child = copy.deepcopy(child)
        result[name] = child
    return result


def _conform_to_frozen_domains(value: dict[str, Any], schema_id: str) -> dict[str, Any]:
    result = _materialize_schema_order(value, schema_id)
    schema = SCHEMAS[schema_id]
    for item in schema.get("properties", ()):
        name = item["name"]
        domain = item["closed_value_or_domain"]
        if domain.get("kind") == "EXACT":
            result[name] = copy.deepcopy(domain["value"])
        if item["nested_schema"] is not None and result[name] is not None:
            result[name] = _conform_to_frozen_domains(result[name], item["nested_schema"])
        if item["array_item_schema"] is not None:
            result[name] = [
                _conform_to_frozen_domains(member, item["array_item_schema"])
                if type(member) is dict else member
                for member in result[name]
            ]
    if "authority_identity" in result:
        identity_domain = next(
            item["closed_value_or_domain"] for item in schema["properties"]
            if item["name"] == "authority_identity"
        )
        if identity_domain.get("kind") == "RECOMPUTED_SELF_EXCLUDING_SHA256":
            result["authority_identity"] = _authority_identity(result)
    return result


def _example_for_domain(contract: dict[str, Any], json_type: str) -> object:
    kind = _domain_kind(contract)
    if kind == "CARRIER_DOMAIN":
        domain = contract["domain"]
        if type(domain) is dict and "kind" in domain:
            return _example_for_domain(domain, json_type)
        if type(domain) is str and "<64 lowercase hexadecimal>" in domain:
            return "sha256:" + "0" * 64
        return copy.deepcopy(domain)
    if kind == "EXACT":
        return copy.deepcopy(contract["value"])
    if "value" in contract:
        return copy.deepcopy(contract["value"])
    if kind == "ENUM":
        return copy.deepcopy(contract["values"][0])
    if kind == "REGEX":
        return "sha256:" + "0" * 64 if contract["pattern"].startswith("^sha256:") else "0" * 64
    if kind in {"POSITIVE_SAFE_INTEGER", "CONTIGUOUS_POSITIVE_INTEGER"}:
        return 1
    if kind == "NONNEGATIVE_SAFE_INTEGER":
        return 0
    if kind in {"NONEMPTY_ASCII_TOKEN", "NONEMPTY_ASCII_PROPERTY_NAME"}:
        return "X"
    if kind == "NONEMPTY_ORDERED_RFC6901_POINTER_ARRAY":
        return ["/x"]
    if kind == "COMPUTED_REFERENCE":
        if "authority_kind" not in contract:
            return {
                "authority_kind": "MDE_A1_S21_MANIFEST_SERIALIZATION_CONTRACT",
                "authority_identity": "sha256:" + "0" * 64,
                "version_field": "contract_version",
                "version": 1,
                "selector_kind": "WHOLE_AUTHORITY",
                "selector_value": None,
            }
        return {
            "authority_kind": contract["authority_kind"],
            "authority_identity": "sha256:" + "0" * 64,
            "version_field": contract["version_field"],
            "version": contract["version"],
            "selector_kind": contract["selector_kind"],
            "selector_value": contract["selector_value"],
        }
    defaults = {
        "STRING": "X", "INTEGER": 1, "BOOLEAN": False,
        "NULL": None, "ARRAY": [], "OBJECT": {},
    }
    return copy.deepcopy(defaults[json_type])


def _example_for_schema(schema_id: str) -> object:
    schema = SCHEMAS[schema_id]
    if "scalar_type" in schema:
        if schema_id == "RFC6901_POINTER_STRING":
            return "/x"
        if schema_id == "RELATIVE_PATH_STRING":
            return "artifact.json"
        return "field_name"
    variants = schema.get("union_variants", schema.get("variants"))
    if variants is not None:
        member = next(item for item in variants if item != "NULL")
        return _example_for_schema(member)
    value: dict[str, Any] = {}
    for item in schema["properties"]:
        child = _example_for_domain(item["closed_value_or_domain"], item["json_type"])
        if item["nested_schema"] is not None and child is not None:
            domain = item["closed_value_or_domain"]
            carrier_domain = domain.get("domain") if "carrier" in domain else None
            if domain.get("kind") == "EXACT" or (
                type(carrier_domain) is dict and "kind" not in carrier_domain
            ):
                child = _materialize_schema_order(child, item["nested_schema"])
            else:
                child = _example_for_schema(item["nested_schema"])
        if item["array_item_schema"] is not None:
            if not child:
                child = [_example_for_schema(item["array_item_schema"])]
            else:
                child = [
                    _materialize_schema_order(member, item["array_item_schema"])
                    for member in child
                ]
        value[item["name"]] = child
    if schema_id == "VERIFICATION_CHECK_RECORD_V1":
        value = _materialize_schema_order(
            next(iter(VERIFICATION_INVENTORIES.values()))[2], schema_id
        )
    if schema_id == "VERIFICATION_ENVELOPE_V1":
        subject_name = "manifest_serialization_contract.json"
        subject = EXPECTED_AUTHORITIES[subject_name]
        value.update({
            "authority_kind": "MDE_A1_S21_AUTHORITY_ARTIFACT_VERIFICATION",
            "schema_version": 1,
            "verification_contract_version": 1,
            "subject_filename": subject_name,
            "subject_authority_kind": subject["authority_kind"],
            "subject_authority_identity": subject["authority_identity"],
            "subject_schema_version": 1,
            "subject_contract_version": 1,
            "predecessor_authority_reference": None,
            "parent_authority_references": [],
            "checks": [copy.deepcopy(VERIFICATION_INVENTORIES["manifest_serialization_contract_verification.json"][2])],
            "overall_status": "PASS",
            "unresolved_count": 0,
            "scientific_change": False,
        })
        value = _materialize_schema_order(value, schema_id)
    if "authority_identity" in value:
        item = next(field for field in schema["properties"] if field["name"] == "authority_identity")
        if item["closed_value_or_domain"].get("kind") == "RECOMPUTED_SELF_EXCLUDING_SHA256":
            value["authority_identity"] = _authority_identity(value)
    if schema_id == "AUTHORITY_MANIFEST_V1":
        value["package_identity"] = _package_identity(value)
    return value


SCHEMA_AUDIT_ROOTS = (
    "AUTHORITY_MANIFEST_V1",
    "AUTHORITY_REVISION_V1",
    "CLOSURE_SUMMARY_INPUT_V1",
    "FUTURE_MANIFEST_AUTHORITY_V2",
    "FUTURE_PACKAGE_AUTHORITY_V2",
    "MANIFEST_SERIALIZATION_CONTRACT_V2",
    "PARENT_AUTHORITY_INVENTORY_V1",
    "S21_BINDING_V2",
    "S21_FIELD_CONTRACT_UNION_V2",
    "VERIFICATION_ENVELOPE_V1",
)


def _execute_schema_audit(roots: tuple[str, ...]) -> set[str]:
    executed: set[str] = set()

    for schema_id in roots:
        if schema_id not in SCHEMAS:
            _contract_error(
                "UNRESOLVED_SCHEMA_REFERENCE",
                (),
                f"unknown schema {schema_id}",
            )

        schema = SCHEMAS[schema_id]
        variants = schema.get(
            "union_variants",
            schema.get("variants"),
        )

        if variants is None:
            examples = (_example_for_schema(schema_id),)
        else:
            examples = tuple(
                _example_for_schema(member)
                for member in variants
                if member != "NULL"
            )
            if "NULL" in variants:
                examples += (None,)

        for example in examples:
            _assert_schema_shape(
                example,
                schema_id,
                executed=executed,
            )

    return executed


def _assert_schema_coverage(executed: set[str], frozen: set[str]) -> None:
    missing = tuple(sorted(frozen - executed))
    unexpected = tuple(sorted(executed - frozen))
    if missing or unexpected:
        raise AssertionError(
            f"schema coverage mismatch: missing={missing}; "
            f"unexpected={unexpected}"
        )


def test_natural_schema_roots_recursively_execute_all_52_schemas() -> None:
    assert len(SCHEMA_AUDIT_ROOTS) == 10
    assert len(SCHEMA_AUDIT_ROOTS) < len(SCHEMAS)
    assert len(set(SCHEMA_AUDIT_ROOTS)) == len(SCHEMA_AUDIT_ROOTS)

    executed = _execute_schema_audit(SCHEMA_AUDIT_ROOTS)

    _assert_schema_coverage(executed, set(SCHEMAS))
    assert len(executed) == len(SCHEMAS) == 52
    assert set(APPROVED["specialized_s21_schema_ids"]) <= executed
    assert set(APPROVED["specialized_serialization_schema_ids"]) <= executed


@pytest.mark.parametrize("removed_root", SCHEMA_AUDIT_ROOTS)
def test_removing_natural_root_reruns_validation_and_exposes_loss(
    removed_root: str,
) -> None:
    remaining_roots = tuple(
        root
        for root in SCHEMA_AUDIT_ROOTS
        if root != removed_root
    )
    executed = _execute_schema_audit(remaining_roots)
    missing = tuple(sorted(set(SCHEMAS) - executed))

    assert missing
    assert removed_root in missing or removed_root not in SCHEMAS
    with pytest.raises(
        AssertionError,
        match=r"schema coverage mismatch: missing=",
    ):
        _assert_schema_coverage(executed, set(SCHEMAS))


def test_schema_audit_rejects_unknown_root_deterministically() -> None:
    with pytest.raises(ContractValidationError) as failure:
        _execute_schema_audit(
            SCHEMA_AUDIT_ROOTS + ("UNKNOWN_SCHEMA",)
        )

    assert type(failure.value) is ContractValidationError
    assert failure.value.failure_code == "UNRESOLVED_SCHEMA_REFERENCE"
    assert failure.value.path == ()
    assert "unknown schema" in failure.value.message


def test_schema_coverage_rejects_unexpected_execution_deterministically() -> None:
    executed = _execute_schema_audit(SCHEMA_AUDIT_ROOTS)
    executed.add("UNKNOWN_SCHEMA")

    with pytest.raises(
        AssertionError,
        match=r"unexpected=.*UNKNOWN_SCHEMA",
    ):
        _assert_schema_coverage(executed, set(SCHEMAS))


@pytest.mark.parametrize(
    "schema_id",
    tuple(APPROVED["specialized_s21_schema_ids"]),
)
def test_each_specialized_s21_schema_rejects_semantic_mutation(
    schema_id: str,
) -> None:
    value = _example_for_schema(schema_id)
    executed: set[str] = set()

    _assert_schema_shape(
        value,
        schema_id,
        executed=executed,
    )
    assert schema_id in executed

    mutated = copy.deepcopy(value)
    mutated["field_name"] = (
        str(mutated["field_name"]) + "_INVALID"
    )
    failed_execution: set[str] = set()

    with pytest.raises(ContractValidationError) as failure:
        _assert_schema_shape(
            mutated,
            schema_id,
            executed=failed_execution,
        )

    assert type(failure.value) is ContractValidationError
    assert failure.value.failure_code == "DOMAIN_VIOLATION"
    assert failure.value.path == ("field_name",)
    assert "closed domain" in failure.value.message
    assert schema_id not in failed_execution


@pytest.mark.parametrize(
    "schema_id",
    tuple(APPROVED["specialized_serialization_schema_ids"]),
)
def test_each_specialized_serialization_schema_rejects_semantic_mutation(
    schema_id: str,
) -> None:
    value = _example_for_schema(schema_id)
    executed: set[str] = set()

    _assert_schema_shape(
        value,
        schema_id,
        executed=executed,
    )
    assert schema_id in executed

    mutated = copy.deepcopy(value)
    mutated["target_field"] = (
        str(mutated["target_field"]) + "_INVALID"
    )
    failed_execution: set[str] = set()

    with pytest.raises(ContractValidationError) as failure:
        _assert_schema_shape(
            mutated,
            schema_id,
            executed=failed_execution,
        )

    assert type(failure.value) is ContractValidationError
    assert failure.value.failure_code == "DOMAIN_VIOLATION"
    assert failure.value.path == ("target_field",)
    assert "closed domain" in failure.value.message
    assert schema_id not in failed_execution


def test_expected_projection_cannot_bypass_frozen_domains() -> None:
    schema = SCHEMAS["MANIFEST_SERIALIZATION_CONTRACT_V2"]
    item = next(field for field in schema["properties"] if field["name"] == "source_authority_references")
    value = EXPECTED_AUTHORITIES["manifest_serialization_contract.json"]["source_authority_references"]
    contradictory_domain = copy.deepcopy(item["closed_value_or_domain"])
    contradictory_domain["value"][1]["version"] = 1
    with pytest.raises(ContractValidationError) as failure:
        _validate_domain(value, contradictory_domain, ("source_authority_references",), root={}, expected=value)
    assert type(failure.value) is ContractValidationError
    assert failure.value.failure_code == "DOMAIN_VIOLATION"
    assert failure.value.path == ("source_authority_references",)
    assert "closed domain" in failure.value.message
    with pytest.raises(ContractValidationError) as scalar:
        _validate_domain(2, {"kind": "EXACT", "value": 1}, ("scalar",), root={}, expected=2)
    assert type(scalar.value) is ContractValidationError
    assert scalar.value.failure_code == "DOMAIN_VIOLATION"
    assert scalar.value.path == ("scalar",)
    assert "closed domain" in scalar.value.message


def test_execution_dispatch_inventories_are_closed() -> None:
    properties = [
        item for schema in SCHEMAS.values()
        for item in schema.get("properties", ())
    ]
    used_kinds = sorted({_domain_kind(item["closed_value_or_domain"]) for item in properties})
    assert tuple(used_kinds) == tuple(sorted(_DOMAIN_KINDS))
    assert _stable_inventory_digest(used_kinds) == _DOMAIN_KIND_DIGEST
    assert _stable_inventory_digest(list(_USED_RULES)) == _RULE_INVENTORY_DIGEST
    assert _stable_inventory_digest(list(_USED_OWNERS)) == _OWNER_INVENTORY_DIGEST
    assert set(_RULE_DISPATCH) == set(_USED_RULES)
    assert len(set(map(id, _RULE_DISPATCH.values()))) == len(_USED_RULES)
    assert all(
        item["nested_schema"] is None or item["nested_schema"] in SCHEMAS
        for item in properties
    )
    assert all(
        item["array_item_schema"] is None or item["array_item_schema"] in SCHEMAS
        for item in properties
    )
    with pytest.raises(ContractValidationError) as failure:
        _domain_kind({"kind": "UNKNOWN"})
    assert type(failure.value) is ContractValidationError
    assert failure.value.failure_code == "UNKNOWN_DOMAIN_RULE"
    assert failure.value.path == ()
    assert "unknown domain" in failure.value.message
    with pytest.raises(ContractValidationError) as failure:
        _assert_rule("UNKNOWN", 1, {"kind": "EXACT", "value": 1}, (), {}, 1)
    assert type(failure.value) is ContractValidationError
    assert failure.value.failure_code == "UNKNOWN_VALIDATION_RULE"
    assert failure.value.path == ()
    assert "not closed" in failure.value.message
    with pytest.raises(ContractValidationError) as failure:
        _assert_source_owner("UNKNOWN", ())
    assert type(failure.value) is ContractValidationError
    assert failure.value.failure_code == "UNKNOWN_SOURCE_OWNER"
    assert failure.value.path == ()
    assert "not closed" in failure.value.message
    with pytest.raises(ContractValidationError) as failure:
        _assert_schema_shape({}, "UNKNOWN")
    assert type(failure.value) is ContractValidationError
    assert failure.value.failure_code == "UNRESOLVED_SCHEMA_REFERENCE"
    assert failure.value.path == ()
    assert "unknown schema" in failure.value.message


def test_verification_dispatch_has_49_unique_check_functions() -> None:
    expected_keys = [
        (filename, record["check_id"])
        for filename, records in VERIFICATION_INVENTORIES.items()
        for record in records
    ]
    assert len(expected_keys) == 49
    assert len(set(expected_keys)) == 49
    assert tuple(_CHECK_DISPATCH) == tuple(expected_keys)
    assert len(_CHECK_DISPATCH) == 49
    assert len(set(map(id, _CHECK_DISPATCH.values()))) == 49
    assert len({function.__name__ for function in _CHECK_DISPATCH.values()}) == 49
    assert len({id(function.__code__) for function in _CHECK_DISPATCH.values()}) == 49
    with pytest.raises(KeyError, match="unknown verification check"):
        _verification_dispatch(
            "UNKNOWN", verification_name=next(iter(VERIFICATION_INVENTORIES)),
            subject={}, subject_path=Path("unused"), expected={},
        )
    class MemoryPath:
        def __init__(self, document: dict[str, Any]) -> None:
            self.document = document
        def read_bytes(self) -> bytes:
            return _jcs(self.document) + b"\n"

    invoked: list[tuple[str, str]] = []
    for filename, records in VERIFICATION_INVENTORIES.items():
        observed = [(filename, record["check_id"]) for record in records]
        assert observed == [key for key in expected_keys if key[0] == filename]
        assert len(observed) == len(set(observed))
        subject_name = VERIFICATION_TO_SUBJECT[filename]
        subject = _materialize_schema_order(
            EXPECTED_AUTHORITIES[subject_name], AUTHORITY_TO_SCHEMA[subject_name]
        )
        for record in records:
            key = (filename, record["check_id"])
            check_subject = subject
            check_expected = EXPECTED_AUTHORITIES[subject_name]
            if record["check_id"] == "TOP_LEVEL_SCHEMA_EXACT":
                check_subject = _conform_to_frozen_domains(
                    subject, AUTHORITY_TO_SCHEMA[subject_name]
                )
                check_expected = check_subject
            assert _CHECK_DISPATCH[key](
                subject=check_subject,
                subject_path=MemoryPath(check_subject),
                expected=check_expected,
                observed_record=record,
            )
            invoked.append(key)
    assert invoked == expected_keys
    assert len(invoked) == len(set(invoked)) == 49


def _assert_verification_inventory_exact(
    filename: str, records: list[dict[str, Any]],
) -> None:
    expected = VERIFICATION_INVENTORIES[filename]
    observed_keys = [(filename, record.get("check_id")) for record in records]
    expected_keys = [(filename, record["check_id"]) for record in expected]
    assert records == expected
    assert observed_keys == expected_keys
    assert len(observed_keys) == len(set(observed_keys))
    assert all(key in _CHECK_DISPATCH for key in observed_keys)


def test_verification_independence_mutations_fail_closed() -> None:
    filename = "manifest_serialization_contract_verification.json"
    records = VERIFICATION_INVENTORIES[filename]
    subject = _materialize_schema_order(
        EXPECTED_AUTHORITIES["manifest_serialization_contract.json"],
        "MANIFEST_SERIALIZATION_CONTRACT_V2",
    )
    pass_mutation = copy.deepcopy(records[0])
    pass_mutation["status"] = "FAIL"
    with pytest.raises(AssertionError):
        _CHECK_DISPATCH[(filename, records[0]["check_id"])](
            subject=subject, subject_path=Path("unused"), expected=subject,
            observed_record=pass_mutation,
        )
    source_value = copy.deepcopy(subject)
    source_value["source_token_mapping"][0]["source_value"] = "WRONG"
    with pytest.raises(AssertionError):
        _assert_source_pointers_13(source_value)
    redirected = copy.deepcopy(subject)
    redirected["source_token_mapping"][0]["source_pointer"] = "/serialization_contract/json/keys"
    with pytest.raises(AssertionError):
        _assert_source_pointers_13(redirected)
    manifest = copy.deepcopy(EXPECTED_AUTHORITIES["future_manifest_contract_authority.json"])
    manifest["predecessor_authority_reference"]["authority_identity"] = "sha256:" + "0" * 64
    predecessor_key = (
        "future_manifest_contract_authority_verification.json",
        "PREDECESSOR_ATTESTATION_EXACT",
    )
    predecessor_record = next(
        item for item in VERIFICATION_INVENTORIES[predecessor_key[0]]
        if item["check_id"] == predecessor_key[1]
    )
    with pytest.raises(AssertionError):
        _CHECK_DISPATCH[predecessor_key](
            subject=manifest, subject_path=Path("unused"),
            expected=EXPECTED_AUTHORITIES["future_manifest_contract_authority.json"],
            observed_record=predecessor_record,
        )
    missing_identity_field = copy.deepcopy(subject)
    missing_identity_field.pop("authority_identity")
    identity_record = next(item for item in records if item["check_id"] == "AUTHORITY_IDENTITY_RECOMPUTED")
    with pytest.raises((AssertionError, KeyError)):
        _CHECK_DISPATCH[(filename, "AUTHORITY_IDENTITY_RECOMPUTED")](
            subject=missing_identity_field, subject_path=Path("unused"),
            expected=subject, observed_record=identity_record,
        )
    for mutation in (
        list(reversed(copy.deepcopy(records))),
        copy.deepcopy(records) + [{**copy.deepcopy(records[0]), "check_id": "UNKNOWN"}],
        copy.deepcopy(records[:-1]),
        copy.deepcopy(records) + [copy.deepcopy(records[0])],
    ):
        with pytest.raises(AssertionError):
            _assert_verification_inventory_exact(filename, mutation)


def test_r5_bridge_design_version_mutation_is_rejected_by_dispatch() -> None:
    verification_name = (
        "manifest_serialization_contract_verification.json"
    )
    check_id = "SOURCE_REFERENCES_EXACT"
    key = (verification_name, check_id)

    subject = _materialize_schema_order(
        EXPECTED_AUTHORITIES[
            "manifest_serialization_contract.json"
        ],
        "MANIFEST_SERIALIZATION_CONTRACT_V2",
    )
    assert subject["source_authority_references"][1][
        "version"
    ] == 5

    mutated = copy.deepcopy(subject)
    mutated["source_authority_references"][1]["version"] = 4

    record = next(
        item
        for item in VERIFICATION_INVENTORIES[verification_name]
        if item["check_id"] == check_id
    )
    assert record["status"] == "PASS"
    assert _CHECK_DISPATCH[key] is (
        check_manifest_serialization_contract_06_source_references_exact
    )

    with pytest.raises(AssertionError) as failure:
        _verification_dispatch(
            check_id,
            verification_name=verification_name,
            subject=mutated,
            subject_path=Path("unused"),
            expected=EXPECTED_AUTHORITIES[
                "manifest_serialization_contract.json"
            ],
        )

    assert check_id in str(failure.value) or (
        str(failure.value) == ""
    )


@pytest.mark.parametrize(
    ("case", "operation", "code", "path", "fragment"),
    (
        ("duplicate", lambda: json.loads('{"a":1,"a":2}', object_pairs_hook=_reject_duplicates), "DUPLICATE_KEY", ("a",), "duplicate JSON key"),
        ("boolean_integer", lambda: _validate_domain(True, {"kind": "EXACT", "value": 1}, ("value",), root={}, expected=...), "BOOLEAN_NOT_INTEGER", ("value",), "Boolean"),
        ("float", lambda: _validate_jcs_domain(1.0, ("value",)), "FLOAT_PROHIBITED", ("value",), "float"),
        ("unsafe_integer", lambda: _validate_jcs_domain(2**53, ("value",)), "INTEGER_OUT_OF_RANGE", ("value",), "unsafe integer"),
        ("non_ascii_key", lambda: _validate_jcs_domain({"é": 1}), "NON_ASCII_KEY", ("é",), "non-ASCII"),
        ("surrogate", lambda: _validate_jcs_domain("\ud800", ("value",)), "SURROGATE_STRING", ("value",), "surrogate"),
        ("unknown_property", lambda: _assert_schema_shape({"unknown": 1}, "AUTHORITY_REFERENCE_V1"), "UNKNOWN_PROPERTY", ("unknown",), "unknown property"),
        ("missing_property", lambda: _assert_schema_shape({}, "AUTHORITY_REFERENCE_V1"), "MISSING_REQUIRED_PROPERTY", ("authority_kind",), "required property"),
        ("unknown_domain", lambda: _domain_kind({"kind": "UNKNOWN"}), "UNKNOWN_DOMAIN_RULE", (), "unknown domain"),
        ("unknown_rule", lambda: _assert_rule("UNKNOWN", 1, {"kind": "EXACT", "value": 1}, (), {}, 1), "UNKNOWN_VALIDATION_RULE", (), "not closed"),
        ("unknown_owner", lambda: _assert_source_owner("UNKNOWN", ("owner",)), "UNKNOWN_SOURCE_OWNER", ("owner",), "not closed"),
        ("unresolved_schema", lambda: _assert_schema_shape({}, "UNKNOWN", path=("nested",)), "UNRESOLVED_SCHEMA_REFERENCE", ("nested",), "unknown schema"),
        ("wrong_type", lambda: _validate_domain("1", {"kind": "EXACT", "value": 1}, ("value",), root={}, expected=...), "WRONG_JSON_TYPE", ("value",), "wrong JSON type"),
        ("null_prohibited", lambda: _assert_schema_shape({key: None for key in SCHEMAS["AUTHORITY_REFERENCE_V1"]["property_order"]}, "AUTHORITY_REFERENCE_V1"), "NULL_PROHIBITED", ("authority_kind",), "null prohibited"),
        ("lexical", lambda: _validate_domain("bad", {"kind": "REGEX", "pattern": "^[0-9a-f]{64}$"}, ("sha256",), root={}, expected=...), "LEXICAL_GRAMMAR_FAILURE", ("sha256",), "regex"),
        ("wrong_order", lambda: _assert_schema_shape(dict.fromkeys(reversed(SCHEMAS["AUTHORITY_REFERENCE_V1"]["property_order"]), "x"), "AUTHORITY_REFERENCE_V1"), "ORDER_MISMATCH", (), "order"),
        ("array_cardinality", lambda: _validate_ordered_array(["a"], ("a", "b"), ("items",)), "ARRAY_CARDINALITY_MISMATCH", ("items",), "cardinality"),
        ("array_order", lambda: _validate_ordered_array(["b", "a"], ("a", "b"), ("items",)), "ORDER_MISMATCH", ("items",), "order"),
    ),
)
def test_exact_negative_failure_taxonomy(
    case: str, operation: Any, code: str,
    path: tuple[str | int, ...], fragment: str,
) -> None:
    del case
    with pytest.raises(ContractValidationError) as failure:
        operation()
    assert type(failure.value) is ContractValidationError
    assert failure.value.failure_code == code
    assert failure.value.path == path
    assert fragment in failure.value.message


def test_environment_exclusion_vectors_are_exact() -> None:
    for key in sorted(_VOLATILE_KEYS):
        with pytest.raises(ContractValidationError) as failure:
            _reject_volatile_metadata({key: "volatile"})
        assert type(failure.value) is ContractValidationError
        assert failure.value.failure_code == "UNKNOWN_PROPERTY"
        assert failure.value.path == (key,)
        assert "volatile metadata prohibited" in failure.value.message
    with pytest.raises(ContractValidationError) as failure:
        _reject_volatile_metadata({"artifact_path": "/machine/specific"})
    assert type(failure.value) is ContractValidationError
    assert failure.value.failure_code == "DOMAIN_VIOLATION"
    assert failure.value.path == ("artifact_path",)
    assert "absolute path prohibited" in failure.value.message
