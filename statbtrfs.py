#!/usr/bin/env python3
# PYTHON_ARGCOMPLETE_OK
import argparse
import errno
import fcntl
import functools
import time
import os
import sys
import fnmatch
import re
import shutil
import signal
import subprocess
import tempfile
from collections import namedtuple
from datetime import datetime
try:
	import multiCMD  # type: ignore
	if tuple(int(x) for x in multiCMD.version.split('.')) < (1, 86):
		raise ImportError('multiCMD too old')
except Exception:
	import sys,types,base64,zlib   # noqa: E401
	multiCMD = types.ModuleType("multiCMD")
	sys.modules["multiCMD"] = multiCMD
	_SRC_B85=r'''
GhUEUl[%;VZ68pHI"hM$X1B4"#h#O6H9fA3/m22N/R.dJEo/8d*/XkFN%'oaOI"G&k1eYWlkB$[I?T)1I>R29fsp,Q!%GOkHfqoN6m.WDaN2HDaLHWfk
jc5d5/,*NO0dMdDfND#Ra8]_jO]=cEoj-uX(=1/8&OHM@^mtpBXl2KjJurNT2)`?.\G#oqmel&(e*+u3L`N!r-st`=7c6pLouN6X(]5gQG_7#)9n(QR7
0Q!V4usaRXK_$lW$-.MYqKQKV-d+5-1(GlnU'A(Q7C&PSHVdg_LLr#=#<\lRZ3kLSO3F3-s2D/EbXA@KC%@SofE9R4k8q7XBCSr6<o/qWdkue)*AS3_R
bal`?4E4K,L_5$JfLoe`:8k"gT4U@-XlE&ORhMs527<OAGab>iPGYH@qVRa9P,r%N$TXHp?#!n1h*]?#l$r3jXE)!hYe?X/U\C!eQqmB.NhG-VXRCpEO
@km*Z2C8d^r(ME?)2_Wm[q.p+_#lK>(oV^`Yl-#hD%as5T^,\>;3VGh<A!bQp#htG1K'+Y7i5L#-*A3ZYooi>RrS;G(k+j\;%#^i'&4l_:qtk=17[bfg
Ukq2k%Sg?D3]]o@4?ko$r;Fq?\#o(ICS*@8f<Z>gLEK3Ogtap;s7ta>R"k2'oAcI+3[k#$oR/]+<[OI]Il0b0S:s_f#oi+>Dk8'KEd3naq*VI3!#X=GI
$t6<q0>3gs4dAF@*f>@0+9mirphp'p@_M'B[\$cQhdXpb1j-;j`ro3<e-<dA581lr#rTi`OQ4p*9>Kqb\(6?>@/V@Aq@*>KE8bL5!1uQrqc+QH>rHGjL
F!;i7X;akO:-`Yq$*]kN+6lnEa$PhsTn;HfsSd+_3Z_qr/lLrVZ$FKQ4bTF-Veo)N495%\MXM*i>;Nq/JAGZ:9.^R_CsG4o.MI822&iB1_)9k!f7MVVp
Y#nEnKB_;Qj$aIAC&Y:C068g*Lfh[Y]sQi?FKS&A*0]mY0LFR\Q!,sa,dWG$VQLVnaT="PP2+\L:b]IhF&ZDBMO!)eAtHM#\PUXt9MKMR*mnaoV].aD\
i.p,nT_dWo((T=(70UBa;rre\AWg#lYdtZT)(I,VBcY(aV]?"$2bBt9P8t=4^1ch:"n'>Xnd]gIs(uqfJe[2=[)N^htHB4*4_FKI=d*YY0jfZ/iCV"Z&
;J?NYH@3CI(@UUaJ29F&4?<0_.b>J'%ARIds(ZL:H_2;(B:01(4*["b/KP2G"T1Di]hcZDBGE3LJ3rGBq5f'CR_LMrrg3GR>qDlK._+s]5O*uZem=A8[
2dIEZN(8@J;o4*%7,fg0A13-/9&c<k@-:QEo+N5!\Fr\lh,@b6^og[MO4h\.eBH3f,5-+D">d2q>&87EYS5O!o,AZmf']BjuAiT++f>=P4r9hGW>\)#5
98[]alG%J0l=6+0G0/I>H`Q<L9^8K[hh^Xd:h>&-br=5/M5a4We=OmEE3"Fl6Vi^_8nR/-+1^7B)94hYBji"a&FIlm"bcnV:Mj4\XY!na(7@)3jmPLPU
jB/%F5[.^bLT5KE01)q/i]D(`0614\HqK3Q-?))c]D[Y7r?!^;ZQ:]UV6lC@otJ]Capn:u*.G!QrG&V5L<!ZB1=d;Y6D@48YEa1e#!EAI6\Fhd>8q]m%
<8(cf<"uDQ>jfonJ]Ak5#2b0Aq\"Jf^6O;YpWcnL2O3kArq<H#rH8]@X_qXc!q%EE"q=<+jKA;'Mb_\80]I[A99C+$WCH9V40D&SM4P5_EoIi!q#U>k9
\k965$@W5idq5:$X"hH@aJ6cd;Ei1Ubi!$C+_W/1Rm*QpW%&RqrsgR&MgP^g3?)Nq(012_!9Q/EgITZ9rg3bd3.Ckt1q>E<j6Z-r33lmehVKKf;]C@2'
JL!;r%rnqV8tRbIQRhEi?h8P2oF209"hl$6[n(?n_jk`d9t#b/&.+A0K\,/co0f]E7LehU#`72%=ikr!:+iW%GXhuj',aE')Col,-N:\=[IF0"L-5(X/
%u,Y5h,lb!ae%5$r8ae2slt.5HES-:$:*;@:*EV9mWl)RGSS3C#>!9/a4/9c'j7kFLbd9bDuZ?9\EVQ4jk$dg7]p5q"2"'`ljaBg&47p'2M9^mPI-_tZ
.9VIL,sg*#kgRXSeb3/dpr5ZYUe"T6ItQ;@E&aY5E4$nl%fH@[>4pHkh:A9W56&Kjp!HRF2`i,n0HC04D_=6e/--%)%^Dn$NQfD%G%61m>5OhLo9ghD^
t3^`,#l8u)eEn=;S["HdC)!SfP\q$!clBVfe9l;DOTbIm2.FE#T1\hVW+P)(HaHjW3Pq%XIj#2LeK,pkY5$'I0kW=12I0(KFkK\05HC*iL8PN*Dn/GoV
caXA@R=P!(aSILs0Ni!?0@D#Hq3lm(@^:o=FM9Keg:DA@3o`(O_n\`6`SC"3)Uo]?1A(94eGD?%#7B3+;n6).l@e:>0O?KYe`Wd5Q40kq4lL'6?O`p?'
Fk!)9/=bM<BuU[9laS>43`"pS2l6';S'L/;Gn#8Ip%p+-bIg=_OCsbSr^SCY#NTX2kP>=<9cZ+G@@'2i*MHdEP".i)$-DeA?tNHrT+;W6+XIImK_TSqW
IO!Q)1e=BImcWmIlXe,rW/(Ysum5OU+.jR+b73f^kU-Y*oQDH3*3ZEI]]ETND:+"CYMe)0c;!rL`9KN3X-U`>GdK=aAub.@=$X$Rh,@qbX.M4W$ql!!?
?<e+p"o1T(bBj>,$g3*-gI2?(Q*n;BgJ5DUOPf_dt;o*g,hb?I)`_UH*;OGs'Z8-5&F<)nSd78ciJPseM=,SeCT-9Xq:$-,%&o/]gW*U6>V5C()f'Dfl
YfM7$JA6\(0'D^`XC-J?+S00sdjHgOV>D`9XiBdLL$IQa-S`,2=ruUYqF;gC[/[K.L/9!!q]?;MN2_#*3E"1P<$;Ei5Y7RMh:PPMB/0%!Q&kulG%WM05
l8f@?C5QK+ePdfB)Rs4.L2!T[87h;DDGiI02sV?uSk'3H4p2*t@"U<r,ES?fLR6<S9bXQR;=0^sSDNZ'>C/>])-pu68Yn(MjLGu@/ejRpa>LCPH]%g*L
`,jfVkJ<ooO<:>T)gAIU^E'l+l&W]Os(gt!rq92O0D"XnAX;;lDXq5D"M>,YCrb[[c1gcdlEp@J]+q-e=/0$S4FFC7jOIl\O81rZ$ecj)4f+E;%PW3(K
>?p"]U]J=q?S=!R<EX6lMhqLc"0nI#VZm1IWc`X5'/<HW]BnU_C@2DLp$"0SF=s7D]L!;Hjup&6Wbg!kW=p4a;F'Hud5`M2c?!X6a"1GSk"Yf`]ptYXh
pTRc9G[5i@N%&eII@<'&IHI.FNm%<b7ZRD8;^J;/"OT4KsQm.E_r*E%UqoJM7aq.^?if$/#4Q4%W=q(05%VF]i<`&ktqk3YjE,D4ugbUH@c.:C`W%fdQ
^6hC,2lVZCDmO;o$@l%scVTA&_\q>$5S$r/>YX^+&7Lko2IbF9BHPU6glk9(@)@p77Ak^NsH?W!NO-!bJ0-R'_([rUjUZ;k6Jg[s.(`G;F,Z7I_Qf_d#
cU%?I+r&XJ%$N6h;9GOJ^\",`6q#d_,<]h:,+_-Ofr.,kn45j/a.M94]##o+*\INE4%938(a[uKauC!L^<Q/UYp+d00"'O_11<Sq/d<`@c;hi\J@/WqF
V7G*i4&s,Edm7sjDY76TE-g.9Yh'#fGf^>4Me4V=CWCp7LUu9^jSli-)q5"PM+du%B=Y<Hr5T23nuKVHt8R30reufdLX5Ls4rnTMRXn*R?6l<6dokWdZ
&&c]>G.FB03rK-/](/A#d"rQ/Y^O*J`.CC\+(?AO<[L&3gSi):J_T;+u7L"5fI)_F@93l@pBa=dTVjp)g.UMUkG#SD*M&Q-YNrc9Q5K$h%"#`PuJ+CAk
Ls.iUZ+XghJIEQV+Y$cX)kY\1uM.i6ONHp/!5GQ5e.`[RnQAE(-#Xa-NXc>KKQE]8\PdihDF`%uZgUrgc!34:dC*J]9/?$s.QZ2"Cg+l<;`*W`#Y1*^V
;JdnR=\J1Rp(:QTnp4A&0IhXn3#g5.9j*3BcL1!I`KcTt[?rbtmonR-G^@D<3,Rgok=n2WCMQ7h5Sd;a6qht8:0bH6p)H;+PFp9C:1V1^umhFUTeG6pE
>I%4B;YZ$o)@.LAOZl`I-QcG<X:8U7R_-Y6D'4+':jV7sGNY0S`Dclp]d_7fZBg,e,Y+*4<q`766^VG89sQaIa>VTZVg(_-<)Y8$ANV88_VQNO15T!F?
%4'JP`#h`74DB-aF3Pi/m>=comMr=Ms1e6CSU,6NYZRN5[f9GM4a>D5E)+3biabNO&[IuW]rp(Zgi'\1VB)ep:4t[@LYdG4p\D!Egkb9\2SR<p"4R<8X
h;="qEYuNkagL_4Do#cLbRP:FKOG^RB,<.&eknjl`t(dLX'Yi1@`]^dg\VU>"h*kp6jG$fZ-\oHG\](<<D<4RE`F7rCYl1&N6nh-8OjkMtojjAC;R<nC
'&]#j%@,%#cfR2F/752EsM]h/ZLb*iL67-(*i7fd9.YQ114AU^S\]2Th8f1Au+l+4C1ps?Uq4?AK.20:H[,VMs?ClZG]SDjEBCh&S3nID]>Kt%:e+G+C
#.S?Imi[Z1?,qUrN1PA\9-GX":kO7r"o@62^ftI!\8(V8.9Q*[!='roBpTZ*AN!am3\XMmCN[hRM@j#K>a'q>&JMA_J7E3pe^nV"RS)_nX7_o)4eu2uL
YLYF"rsV62@1&lER6ZL_rZ=TbF)ZG2W^R^ILQg_O@QK[sd6>&@*8mVRaZi2#YVC>geY8]:$@/(D3$KSNV"XZ'NsjHmTkbC+[g"jr)b75e3_mpT;C"hhe
udDB6`:GGMQ(cAW:eK'IZlkMUlIC=i[0%f_RC'3MuG@nkp+Q&UcE0X^]m@$k;+#4:6fRbD5`^3^I0)ZaOUqp7qs>KaW(AiW`[:,X=/gi(8\"UlT]+#VT
;R.)T/-&1TggFH5H2CD.7&&%X^gE%:(+<"$X-.SrVl#Y.X:.2KW>WNAe&e-@Pg)4\&0.<n#9sfqi]?egMhQ"&Z[_:lO(p)DRC=g5rg!k6+;,9h/6L*rb
-^bW]-1WB4(P>4<M4h&0Gp.lL^f;@(53;5,=g"ho]CLd^bHJZr/jj^ijj7[[-f4UljBcJN3>fD.a$C'X@`N+MQu17/KIjn0TT%bTR#,7(5C^;j"^qIq#
m*WPR'9DWCh/26%@/C8Dn2cYNAME-2mY^Hl'r-7ko$*%u=8.EOSdqr(7R*C7[/#Htdg8Cn73N%r1c/J71LMtW@o_.LmCr!,Kl+]E-q==%")aEV@+7$Z>
r:W!s;mLIPKbVi[^diVu%5(Y"0qV3h-+0\'66R@j<a;S_AUpPN1dHaf3"<Y[f0CUea.r)JW16%b!J[D#pJ*(N;W5Vt'(AqC&8+D[X4!qt$N!lAX<eCun
G%#W8>GN7]GA$5\;`0j3h]l@Pjc*TYiAV_'*j4a*u.,f(PP4RRJ4XA:G*TOWWBiG@,sAGq),fi%mQl@+Ui[1V'O/n3X8XXo@_(6/To5%e1)&-!TL2^<'
49X>l#)P4L*]BWi"HTd)59rDHEEOq<4PPM;.iBS:,A"o!.;%EB>*[I`PpC!G8`7#%VqNMmn>V`>'?mPBOR?"VMii*i->CGD*iKO?0a2(K]:3WmYU"P*a
RD3bN$-88FP[8mrucog^3!F2[DJFt]t1`DK7*@32)r0hl7X1T*Al4G1bR.P7:pGk"K=k2`JM,@+J;orRJ%Xgdof0/si<oN*'T&>\r"E\Lbo7h0hJ?2?'
s!64M8%m\:Q9gm>.#luBiiT.Zo+U=NLf9i'&o>o4Rjok7T7mDTBD12RkeL\&1%FiUI[)83ZrZFKp*g53ECau/Wgk)?'6Jl1qhVEqo5_:!(=7mW5#K>Y<
3E<u6cdpe3gMA&h8iuD.]'m"j_<^`_A9I(B*>k?(m93'+MRKco<._39qoC;tV(e_%iL?dIT/jmH7**?WI:rD3BnG;f2SMO>,PdlrGXtbXIV3.RUbf%.)
77-h\*5R]X'-@V``^SidQgYi;-I2LC*^;=Db9E<KgqVt$Y>r]Q8mo_PKAuI3[bTfqN554)O*UEh"`suqtrMeJKpF_cQ4Q9,EHA1',HjAfI*VJaYFta"a
S,AGU.eZ_0X^:3kT3@kLTJPn6IJu?ohY-9*-o:r7p`Li;^/-a)lipFR12XE<IG4mdWK#Ud:Rl;P@6<?$ej(CR#4&HY$+JH=T<`)"V,cNAmi6.'t8DOs_
$4W+.:=;q\+Tp]BCNXopC,'O,MY^@-CI51:7Fjc"?']I9dYGF2"'Vau_:=m*jU!L)Q-3X,$n@3V?Ale50;_9%?`Hqr;2f'mhm;M$*^Lo:AT[@2?($:;?
Dp2&F]%UoVaas.%#6Ik_(ba:+_Zu65J06:MU'<UYp_-lS8(hQX)7b&;V.b<ES,d?)^T[=LngJQWEdZ/[DY[cQj0m2_P%](A"'K"'F$V1RL`;UB?k`;I[
r5-$NoV`J:$j`+r'oP!Bc:,Z?kXs18I"Ui@:^++_FL7k@^u*@9:0"Df'/?U\62sXO4mJ]:pOlW-1ghBnA65RU/13^aTA8"BGM2q4PZd&0g23Z:^"B=#f
P*uQr79'io%McIpspJ#lmYPXZ#J45$dET7mqqO[ps+4:5,fP;T6V6l-e,u-?fDpe)mbFsa=JM]!k3s"Ll:o+0pAXOp'P.$g/NC:8"[TRn(hc(.%p%e;&
g#*YS6`m2`#'`D5LSM!D8SO7Q,u<M3"gW3@gA?*R7GGP#D>_bjZgH6\$P0'I[hTK_#d`,o6[:E%:_6+l?H$dH7SW#>Tuq_i27jl(o,`,1R+JQc8*.-CR
'=_\6b:I]6q%X6P6"<G-i:Cma\Q)c!\Jf]AUAH;b<5$ne`d5f1U9Td%#+0]o<$Z0D#eFm-s>[-#CdoD9Q^s%c1R&(pc;FZphp;D/*b5-3dAA=\YbRIt!
DqJXY4\sqt..\45&jH7IIee;KT#sCI<k0iO-W6^8jdmr`c'"&ma0gA:A4X@6oDa;X,q=MA5#4si0"iHp0E7Gib,s^JFF7o_%0Ss`o2V./Y^4)8ijLt1S
*7<8hoSiqU5*VsT2sUU9NVEP!i1;-6g!\Z.hq!rZ+hW%1;W>rjh4DkY.YSB[mO@O#!>TG5;+Kgf%F2a?da/Fj\`pnHbe<8F-HoA1e*YiG)qJ=JBau4dA
d!<[,K57h3E0r0="hMK*jf[Z>=34,VRCl]XLh,pm.RM_.Wg'Q@OVbaX>RXrDp;6]OU^<.eP]CebMD$W%V"6>Y`ko#K>+5ti@H.DI&lV(cGoZ%D;V]2Ls
BnqQ`!,KOqC,%jBIbSd`ZaUV1u(&mncGC<"rJ5U.>DTT1:h-XbjPR45,:tX2JN8pp%u[3\a5Z[m:TqLl-93[PaR!.q:.\gSe`3SXuefOYi[7("L-=1ci
eX5\\=-BIiamdSiPR1abHNCfafiA!;6>&H[3[Al+K2`j:o-apW8u%7b`elE-f*=IDOhB>j+ceqGWH*g%-\S%H'EKuG&nZS%TnenCkn32Pq896Tjk[5$3
G]n2*XIn5cF046Wu,SdjlL&aK#'Jg=4ejm>JY4>5b+&<Q8eN0d)ea(0kG:?O/fp&Y6'j+TOPZKC6rNhhWV.\a7e?-@7F,]ZD)cqq9HF*:A+_tRXH^Jr'
`\t(:I7.,rQAjEI`Zq?[@[!0)lF2WVW^bhuS,qjkg9qUT+kA/ig.O%B^F`o7C[94B'Bght0pgJDmJlbiW</.7DAX>@9pD9q;7_9IK+0_n>)/=F1YMsmY
"E\m(7PnD\Cte"j%j`EWH:_=O^p!YNPYeQHc<T:23;9Nl_o\O<%heaG9^sf+i4iRj?B=JR#%^S@oo\RVJ<c`b`^LLB0]FAomK;>@K]<h;K*(\N2rhGkH
e*uqMrm7];U,:H(r_2?mUdfr,>8/cS9/:eR_++BQm8lefN[W_jP7&?&?dZP_Gcb_kj3-N72]nLt0dd3n:T@p?JmkV<9[0e^Bp[Qp+uI'S5=O2tY;B[&G
O[GXSZ7fMthtD@Nl^Me2N%35lT?9&Ks5^Y($a,_e\fMl#H(l-?2Z$`+e4)#&K)$c84.rdHeDFU-=M4Z?p!%mrEX)9CZBm'F9u^/ArK)l@N5+&ih,+Q`/
N:j@RuVMdPU_%)?PV013ILY%4YU5t0O:X6$Y=6%@m[%o*o8.`VD.VjecaZchPHGb.S01b%FTB(*L:G):jf0N:85C_r.<&`O*@tu\,@R!1t,W2pGB\?>^
Jj#W=H0hionr\dG*3:<A>%oGMV$.7W2WDuu;u'7_[E?Uu*D5AVQunhe[]M:lY)gC<p9<-%D"'`%C7+TE^l3Y<Z0_VR0a[AZ3)8*3B#]g`&O)qpTB:SM]
6APU\V%!Xj87XNT0?-a+0f4[)\2#R4q2O?o`GR>a&d:Q26KM>^#o0_6Y?Ao%gO`tJ(/3UII/A^T+=Pb1\LI@^-Q;+5]q^=>ug:N08aO7[+<oqf2_NqI<
uPLO>!O;LkCc?$T*W;3f]u(4NLB\?tdIBibF:l=F!2dBT7DVFKe8l4IYX-Utkcq5j_"?K,#.dq"MDZVMU2Ahs.bhk7S1/PA8[2[D9t32j=EXjlne!P^u
X@LM6>mESj^XhIG_.V`b8(-l3[F6\L"XJ7s1H9HF6oQG]joe2Bf#_Er=KA:G_YRU7c%:e@>$0%#4anWo)YO`]4gjI.s5!(W"r\2LQD@o=>?p=/e)=dA@
:.F\s13gJp/:\jn_aiQX^i-HDLc1=e%*<=FfR7fNgj`1jd3F-f:O,ET6og_#f'Cs7666J^@8;d2-%r2$DPYi[^7s5_sg%[E+*XK)>c_1pQ7Wjf69>o7c
--C;D$3?;P'hCkVk!EJI5k.3TAtfKE!%>5`>V0D/Xn[RBd9[pLMrf?!*g+DZf*StIi_<='7ZI'%o@(&<pEslcS0m(#;#j#OLhq;Vn;jm61Dcgp[PEc%1
k5*Lb8*ZPA!!+>%#+AMf']Q@4%ei83)\b,NNOkuPUCm\7p.D<ld_g(^!HBP78dXM?n3d,%tk3tDj<$)ku5f9-3XW@$[Gh5>Z,As(J"Z3_oK(N^889QA\
aG4Q'SFk(mf!g'%&I6FGm/0@g?ijd\/X/;V)'g[jsEu/l<FpLV.`C>%tZ?Of=]./sn]2>0l%ON!+"9Mf/%O2rB#UX_k9$q"dmDT<,-`HP2g;GpS&B,G\
AaG93LG:9&]_ZcX3Me>]'X4G/co*s.WQOpZ#jk"DThqbp,p4gij<WF8g6Q'7i2U_^Wll%n[KR'3ZuAOIRtOS3BY7BGCtL)#3_c3r-!OpYmQ;m[jXgND9
f;>pq[VVq'45b@7MVNhe$DaVo0h^NWHh,r%(aTYpT"3%#Jc4toAGA=/M)Ot?E$sIDW6&h]qOU]IMDP=FY-oEZXAihB>FuU?IV(Q/A8nDg7]2fqkfGIRl
FB=MZFP9H9"eZ`=64n$#UC[O"TAW6-`[n_FCNB\?DR9gloW3faBM7!A0$BlRnei<TWIU?eao/#f1<.TQp$IV4^tYW1e#RRKIaT[i-1=$`*_jmlA17+-;
(AFC??BGC#7W/s:ZI<L^jR"Z#*o#DR4TRJV,V#LPj+Pu_e".l/*CY<TBh&OSC+QISOH#-l;&G27BAaIV62KZ>J]5UU]tFFPd(*/&S*)-61#PW4RU][4&
[nnLO>YT8c!7gY3'beHj/7RZcM@g-G<ODQWG]ijU.CK%c&^>8c/B*m8LqK#Ku<d]$PY&kc).!r#,:HpAVi)bMI8XDnk!)k54W@0'T@irHdo6Skqj=0s*
ZggAU`SqqleM]6"\#VmHg^N>#!XWZ<7+fufG!i_,XpdZG'q5rRO"L6)):PSoBIqG4*9Vf'&T(_*BGi[-iIO$2c1ZJ;4&dA?bIn?7X(9_KiO-g<nA%63V
&#4Ug[i/+8'0N&4DjTK:$H(:hKYbheYG0s<]Zo\l(PThMMc1u0_Cbp68$/f"Y.L0?2C?!b#>jYr9>0AV2<6pn>FJ59Z_Fj.CH*T3d*]cT*!`WjUW_gB*
NU#WBfL'<`U%Vit$k5`ejg(%i+Vsf;I8Y/=*MD*d52^Z=Vt5i*e5O)YHh+=F;en0-<@E%H;JQk=:-q&u(n)8'&'roi+8aH-G^V:f`n_2CBKE!<JiUD"o
9i1E>i&ZhZ/cmo3[@mn1Cjj_ap*$K*`+"QgWM6_EtfG+Br'R&qdH\X[+Mg^3r'`ca"^W'_dV>7UaL*,dZYd%(PemnDiS.rS\-s_9]N/qO'WksnoB[BHp
E64J9bH2=d5SeTH1'h3e12BFjh_hSKP\PW83775HR,CD7FHa[$0VL0A0%rU?%4]+R>dQi&-i)=ui6\Bm#]6%@ZCD\B[?j4VN``@[Tp5"#7>.VI.@G1&<
44Fq!s$CQU3E.qm=qU2PXg;I56b>AP^VFHhOc1>=OaO!Q$lSmZ0=I\AJerI!27Dga)qJ1Ao+rd"lbg'K?0"'$U"YV-%M<Z<#di<YY>MP?Rg]&R6r/qu<
k!54;K"a@m/Dqeq17Qs`<>g#Sub"!r4J8?NA`&K4)8+0osbRt^RT]6#B:N=3U&M5T6KFn@po$O09e.kX_qqZhh#,CHA=lJqniUL'(SP\a<m15loAZJ=A
Q].Ib8]M^3WJ#0A!)X3L)PrA3k/3_R^rE_:rXVL`abZKV?K\t(#"J=U=r4a9/YL+OokSYu=J1k+D1&qJdg-=>iE51"$CCaeZh2oIZLGU[Xo0XU\Na6YE
14&^jO!S3.cV`#<0_]RUdk0\7\b*N+,$ERQjl[#)I"l6.5Tsp;F/_P/P?fR\Yjk^>*FqfL%;1S:lA<;P<3>h-JcEE43b\hfZ7]8l`Z__fU_Ya/:*5p[I
l;U(c4@.-T*O3_cY/=)r?m\reFAmX*`8g"`pNR;R4Ft&5mE]3&U!JrDUnFo,'RkV)MJn<P#t"0I[mokY(m)7De3MBr[r[Uo?][eO?%W@Bd=VY:e8F&l>
MiTj,t=BV%g=O;'?EY9<-f.t"q'GB,K@8!8)/5mU.P*LJkN%Hg2r(P8mGK37r(F6eMN(f]2+2:0CiI35Y%rIOKfKRsk%*G=hRlflo[>2<#NS!'>UPJ[F
WFJk,W6t3+$W@AqU02Q-=%jLsIr1H8NVHOYm![m=ZMNDcS-u!g6A.RlP3`4As.8.BuMml`:SXo2\)fc[;LI93sIVb#,`Sp9GhnFIUWR8`.7ufQ;O/6DC
91:`2qhD4k*cok[?R5]^N4M#T$)jFU;l5G?cVW!$(uok[Ii'PtAh#3Z&OC,LO"1X,:YOL;dnmGPp=9Y(CJO+\"Zk-FrnlGP7mJ"o(j/,Yl17$Ub3lE.D
AC**d(?N=O\V?g)I71`n"TQX#Q7tc-3l[C'7f_*6`Qs$Cq(mrjsu?g^8MkRLMftcZkh<=Wj"N$DCETb$q?+RU6a'MNaB/Q-U`4hNYm]E9r"LCG377nMB
QPo%?Y8(5VjBl`f;#.n]hG$F)Q&7`5:8S6S3)_joX^/l'HW-^NJVTT2YYDnfp5*:dj?"n/`X2RWdGq3n7@-H?ANbR\[TMNR/CS+@bo%l8:J:Y@VnmV.q
2=71Y;Y"BGtqk+s0>Rtrn8ddY8W]pUuB!N1]cYF_Bc&ufl*[SsS2KR_^6S8OoM`jt4WBFO?8LEl.GW8qm8\C"+j)B8?E/>%X!,C(<FUV+,e0$Ch-2J3Y
OpQ\VhKlCg+`=tWBArLO=4F"*U1.$abMqdf!%ule&H(1#pL:Mc>:U9E%L=TPX-IMW?X-V7gnn,VS%ErbPJ<PD.(mEdfGPB58HbRU''I=c*TlCS=$)!;o
nfkpX?/OB-Rs&rClrm#0<L)4!KAb[D<P^loE2ObU:(;B>O`IacE4FBG7nn^3hAnrKITQH!eAW&VfYV@;UCZq\qJr!4]Wl9hl`k^RmV&K:3o?8")K?NPm
<!%l8ijg5(j07_>pgbC,UZ/Z'$EoOVY&R17I.!?dmmi-`_TqQNm)541i\_?Oajhk"%Zi-=BE9;jkb7?_,60_nB&P7Wj1HaL:Kd(Z9$8:E1qCDg^p`^,G
_3*p@c9"k3K4cqW>D.]>*`^qqZJRm<?=mdTS1dg&7Q>?[^hdn(fSaHZthGho5QeDT&-b3nM*W#N'8d`QMB:bo&pYc2N"<)B2B7P4'Wm.;FF%/Ws[7a![
ZKp-s>KeF%aPjB^n5;lhZ@IJaK.$`&]nD!$tDShm>k[m=S<KiVd'>>dP!hCh2L+;qb1N0L+DVOS,Lo5U2'V9^j$GPQ?l\.!JqSl&K(MY`c#Q'_+<]Cj#
J+L&2Gf9CqoP2L8g>uW^:Y(Csq9Tdc>2\9fX4h#(0g16sr0HJVSbm:c-<S(*got@W-+9em1+`Bd/.?"=_p1(eXlD$;`coY@Ae*26Y('Gbb1I*Z6MWX`8
,JXbSqnQ=I!PV/u@-^q;IG?TiQCqA"D(HU"Tck:hU($Oa:a/\2Hi&rN*ORso!3"%LRUllP+ioUsfdV#f4u8i`WO-?3Uh,?]!2<?I\ej5/S2P&+:n;K+U
m1dRNipDOLLLSMP5e,f0G+&P42hN^McjFG6\gq?S`t8[R&LCH/%EK9P.r!MI-F_LS,%lp6&8i#B60,#5V/06AJO#$ZP^S9%6[U/;8FSPTN%?3VEhhK%K
";8J88G7\E>4Y8^gJQcrdnkTPl?F<m:&P+K>Hb$W&ce?$I?V@p:UpFi3j(+mc]t..q"q-T7`;\/@i&h*C;42mt::1<I#'(f*#$Bsg%Yn8i?M_X&;WGnp
$2Im5nQ``NFfY`KfL4BKah3D0-KlPo_QXNh#b25hCEY'nJ1E%Mr<2I4jEbO]=0W/:E4H,Cq!/!-j6o1RI3F]Xr)HX%;[OACTl?t&kPDq"9#B?]C7W-`G
O40\;DS6k!V"&?m`SdKpK3`_%?H%XA"<9V8`j%ZYU83KpLOd2P7laBeNdaOm*NQ.IQ#M1,lc,RSS==^eK,8JMD:=FTOXi]+G\>")4*hlgR[AYGg7MX;D
HHIajce04K:7#f&o%VM[)&BQQ[lflO`Hhs8[G+*k9\+*-)^B/9f^ie$!U^Zf'q;al(E-jMW=X\g9R"D2B"k1%5Dn\[Fk)mY51.rG%XA.WU9VU$<$nXu$
`+Zt<[(M2#JgF`.ES1eNLe5;W#-u/Te/@2Cd%1\e>8,B[2+NeBFDr0k`'N.g;TtmVWXm.S$&o%Ee\hq.88c1X;9u0S7::/SqD-$i7PAt8u8K.1+>[Q;P
e&+0hFUDTK,eDT-(a#WR>t?diNsXD(Vk,gSf(b!.[FkEP;NMCgOKlW<"_U)!-P6(s+[tKFOXUFsC6H@\l]I*Q8:8<4=[oPGZ)t?`]AmWM5Pe'%3tt%CE
NCD+.4PTC"GhfVr^EESGP1f?3oF7C5d^>eQ=fNiLR]MG0Rt]@qX,26e0KQaAYV<>UR9?JTqZA>#<$^`X%KAr&J4F6'G2,SoU!\+%;H-m^.q`$)tdZK6E
U&KTJmGMO)Jo[cIKSuA"dhe/mFJJBbQ6/r0a`M"TJh<8moI&0EG1pIc.C/`6I>`r',PU]!\cAL")?``D5,+U9k/ElAWGoa`S<op<kGGGbCF(8CE^[3`u
W]WcG^kCHt-.*SqGf+X`r!.H!IH\oJY%@6>PZVVUo'=8B\ah)BfkQBGh">=qdJ76XoPiV%M7g5t,HY4(P8s/VIWt;9jM.WU-\-)I4]A)Z9;m0kB*Y?\O
&(3H;$D3J0jS/4MJ,#b.2#gSI(l#GW,*H,rHNh=UCOa(q.MW;f627VE;KI,j3p4as4[qRVrI^bs*Ug\Prf(^V54_bg@'\l-gHA-U2WVW@A@uJ-KXUPkO
aPm#JZf,pg_as>+P+SM<X!h$PZ?X<Vkt+cef]hhf_%AiU$&VddF\Q[:++t?=jdUn]iMG8-dfT@u>AaJcQjHq@7cmg\$>a<OqWB!(AgOeAAC$LX4u1cSA
bdq?o$K.3A-Q?(u*l?G6/.+Jq-*ZV0,3DO8%cZ[/kLpaqc)5OtRZ97=[e4Ei/h34fX<CNeX#rFinCr:Y88G/WeChc@$LlijRc/[;TH6a02J+f>?2agF6
7X(%7^<#TISdqLUWc7D343[Mb;@ZdD_$%6h!/aR'4&E?dmOkb<83sBf`!Acme4;$7e%lbi;3pN*/;UdNp%_9gIop2el/FrIk`@OmUVcP<7\]?CYZfG`t
Y0*[:A8NYG4])'!r<XpVFjA8U^u=m$IT()Rdg!'6j5)t2lNPkTi1sBRjf;=Yj#f][-QOf/fo#*+gV$2>Xog86Ko$QcU'1gG!TD"g/^pi"!jnjsQ&<S]3
!$]90jhCe9T_k<dZ^+LXeeFj>LfP:-2S-3b&3+-MM"a-<@0"A9tFcp8HQ,Q?Z0V,S[.c'%s;)OPHPo8muQAfNiL%*clSh3AP))Ik28.<X\hu*V_TDFcm
Xf;</.4L%HY[=>HZG?>+1uW[]-.7]7a`,ibIW*ki*"hfrGDeR%Qu)`)(_?U2d:<g(DZ@B;fj\A#p11)1U\+6'Z8%ctZsbeU.jS_X*Ta0\j3rfZ<<]q]'
J['g'P-$_+gEA@`g9bIQcIaqb;pdJ`2b3]\,[D[1Z,W+=IHP0$id^ro^[`uHm@En<\J=(s@c=t\LOjB#ih]X+-Y0t8KB$[S/08S`%'7Gn^d2[S$enXVc
!V&kqE1FphV8\#EZS#tUS(9#NiG"J13$0si^qS:r+an%<VQs1qVQ6VM,%uQtFb7]gP<OH#)oM'C3*L5K<5'%Cc$F??^.iPAi%F![]=7,i7R9$=JYE5_]
^`@JmdZh%b-+4DPX%6\S8CmK2iFW@-MM?lsmhXL:T_10>]HHpqH9TtPg>\Aje>N`/MT[-WjmR=RS`XJWHmTZ6FPTsW/?%haBNM:BffIE3mWS>FX/jrEW
UR-K?G^A>LEaq`1(;>%VLgp4-Dhb>^9(@+d&dMeC38CA!^&Ml661;44F,3p_2*[$7c$_3&+Pi%\Lc61Ejk=CnFRcjnt(ch>;Wr(>*^f8UP_a>`a+lG'I
](ID=XS=1DtBnU\RWJ.%S`WcA3/"G[K3V@+h%)h]#8C72Y%=g>+>%$DAj7mM6Um4Zd+)q_KLpbdrCT+=&VPN6)j#X*;rJ)iDfi4ooWtUS@J'a0KpL#Z:
0X_!XhebDIinIUT:dG,7Mr+.NIljDI%3+>_!m@8/9;R(/%72ps!#SJscaBI_.h%icAM!)u-6BJcMH5ip[Z*D4p,+`g3/;3:?b$4ctEFdgE_<[e5[%i5T
fDd,iMRL>i/-/uqL>OSk%G2lH`;@7VA@>ue!gK)<:TcI13r%A27+d-U:n2pt.&]l]ZD2j(!b):&,g%uK>I#)P\<-#)jGZNT(WHc3p6\hNBNtQrN,(kJ>
\U\M7;0_q`\@R!S^WXL"Il(&b(1/KV3QMWfluq=pH"b[RWQ:lFYOB0j2:0q_=C`gd\t_6Id^b#l7ne9j;/\S*$</&:mj!GWh$U0I*jekOR7Pg(>ohhtE
;'91c*n]3Bm;@I^G7TZa.4:_=$o3P$S$m<PZM+;:@O=eGaY[QQ;h1Xf2>9_bY6LaBi1'Bs!L5<Ec]gM=7R@cI(9[5,YaVaXJ4bJ-nDc:(QN7Q&b#(N+9
d/)CK=DR<3K:0%qj(G^;Uj*[EB.f5Z+4ISE"AJE)lkVq6!"Sm#$daWjTD-DWP;u!fqYT9X#+*&HrCCGL5ITrEk[N0<BFg;`o5AUI"%)(*+)_bbE-m<-M
i]CV/0CM?I_/oZoaD3p<h@?5%VP40'nR#XF>j2D@kd1[&sFG+8'jTU&*kHe"o%5[NT%biBC4,nA9o,YU)HQWaX+c+s&Tjhos`OYE/k4?LW%51,"Yau0c
!fBuqhVf^C2r:ZsG\f*2V,?T'"`kpA)8$,6Q;DQ9V"dZW\_Gs&I4'!kh3c5G:btR:JoN\PZ0$q<O91qYik;!Eq92m6X,JZAd!"Ca'C:l<!ANPT?&aA:E
.=-`^/;&gCT8lj$ipMU])""XTXBUn"C9oD7E@$4memjOL+1B\T!tK"cFHk-pNc'UA-IjYJ4Tou:DWiaDB(3%,Y#9AQcRo!%>`H_M0Uk6V79QL`Ptgh!o
Z/WF5nIG%%GPYN]Z\s,mFH#jY48m>;,gS:SO>>n$TYplRZ%o-2H7j$5COa%gDUB_B]-$/VpqKFT?LKn(c&g;X_GC0mga,conMk..On!qble#XJjnjV]B
)+bgNmu^TdEY3M%'dYYc$0Ok&/-DPq>P5]im^b3rDi,:=)GYp3ofW>Pegd,l?>sY^3*[6S8p^Hak&B8;72LK7!""(U@"+l$i`+<H-=^)n_IVkHi5CP8&
o>c;'<q<m*S!.*cnLk/hk31&'l)<aXf12J=Ch$<j+4IQ/Bi_s56Z]tiRcF)klQX&008(Q7O[Z1SEn(`%qq`.0,C)mmSbBoG-cF[AAEdlK*bg$=tBOc!S
0ZFV8]Vef01qdr0%82t%#6]4TO#G&H'(uoFirTZcHTWr4OUh]d-Q%K3G9&'U3`6M!H\lmJN05Z*BH.aNMd:.?g=cTa?L5!S19sb40<3j#Cmn1L7[AE$l
Y%9[PWnq>]m;arMc'th6D&uO*Y5f8O2[J%=_EbKt?9eJSn4ho'L+>Lbl0'\+hF"QaICQW5;%\C!ca)2-kC_Liqc8GTocn@_=8o5sV/eD7R'(Zieschqd
pOGs''Qppp6T%r>,FTGDF::c)_0PNiju?pX$J0j*4d$poQkP*Gl%$R=k349`sh.F>&A51'uie<$\(t?9"G_AlA!f!FhM&SI?-"\WnOBP$h@8QQDA"YGR
AKY/n,[b#6Y3O>@b:.ADq]0Dh$3QCq#8'Ohl%!8K^b;[QC&YW#PG,rLB\1<.ojp8iB_Ze\X(9;P8R"<-=UtBI#G6Qoia:]s8<?b=Whs5T*J8=44J^7I5
2uDq-4FFZh3aGFVAg^eZp[Iki(<LIB0=T2OhHm=0+1a>1or+tQ!W=^P^m]:`ADTu#ItQ`)r,[2^`,Lt8lD50"Tg#@uKFG#X,W,pY@]8IqC7+.n@,ZfMm
c2.hrdOLaX=;>BjhSC.\^?"F.<NhAK/1.EK8f`=m.^(*b(KFC!1R[=kN/kmN5.;F"0YsDUWi1$genlIUAo#ubGFPI^Me81B;*@%AC1:40[4bt)1H?K63
::NOUb/8%/g:'MQ7C9e68=e]"H3(A+*8e5effo+k?^4)TJ'\koCMPDmLNMsAX&Wo!;p"nQp:9&uKTY@.P4R:oDJC:?ijd/i)<VdrDuDT?dGM@$+#-g)I
/<&2(TkQiHBQ8oYjrH9`ZO8_dZb2OT`4N!k5hRW*Wm@AMDofg/?Y2$b'VesIH.!%I^4q_HR,l.([3U:S&@5<*f.:[G005,.OC7$0n7$[?Cc4XDpq/E`g
]C;T14TZhB$LCFS3X!!rnpN`.Qcb#)gqPL<E7\+?#8$UQ(kdAW>D*1$>h6,fPY8XFHXp!p5,o9YY2k2]Ra`oD^+D./cGS!u;A'9<<ML<\KhTfT9MrT-Y
#I#B$eHg-4UU$XGDIrY?F<ed=QJB.F/fY/_:CW_].s4XG<n$6U,IOJ/#W6(7qHe81=QaZ3b:^A1[9NEs`*#al&F'WnT2mZepGeZ7?Qoh)dr2M9OYoCAm
4SNWi*DSr<bC!^/sQg`"I,Z,.]'f"ohLBQ>u.!$9X^j,0QWpiqGH7n-C?0m;H^Yp`E/g4^n*NW;Qqd0_FWO]sS"t#JOXHBO*ppH[=MJS,iH%AZMT5h2u
oQdGVZcLZ+[6lBG+gpgQhm.jqfMRJ8<m.Idi/P&XOGRcnH&$q'Qe?1sl^bmL5gs^a^gDMf<dFL>X"+n26sONs(sup2#&:-neL/?=5\c'$-.Kh?S4`>0g
Q'P?kW#13<XD/oNT*dn?6o*tFe+]_"1s+!>I?)ZPoB_Hoi=E%%m(E39K_3QaKNN_9+gGcVc<=bdZq)sH93;,8qA(K2H#P#ST8,F^DfcUFMWIE[WtJG(O
LUPS(f#h"ff%']un`dZ?4GW<Ei)?/Fd_02[%9X-UqH6E/'glb/^a&Qr)@6ltFmn+g(N96r-j*j+HsG6ga;k(\n]CNdYAOLWP"07GP,PnTFdnQCK9k[MQ
ld[]saFA(KHLT1c0nU.8i!"0mYK0S'$d0&4T_WGlb8):V'TG_3>6C?Ha(Z(]u^@d&s[1rD5*b1hS&-/Tn)VQd%OV4!;:SJ8Dh@U/EaR<\NObU_Lao)T-
Q_G`ab"skTX<J3*(-I[*WPt40$HD;mSK9g-#lkZB^_I79'Sho_M;,gV13nZ)uAYV2FN=qd1BkW_$7k)Y+S."eN_K6*<KHAY;O_-A2/1M&A6F^\&?52NN
F&PLddf)8]*;1o-']9&(/E:_BZSbK@_pE;)$BLWm\G+?&]`#?=_>\:ZAtdVX9Te/hQ4g,o+@>Qp[h6-8n4K<+Xk?f!%9\rfY/KaWBTKX>N`q>-ih8t\J
WW[.1*3(7X=Fr]oO#-6Ko)i$MeDqB,A1gTV8b5q`H#hUFcd5+MHm<&X7#'-dIP"l=3j%IT]R^"6S,e6F8X?`0*3.1I`aD@#600Vb1u_5?f\Q6`Kb[n<.
WdC%lI0>>j=;<0$dC#&+)+8l;ujJ.i<5A5JDmocHpLf)?Y_V3h7(SMdrauW``qE3\\RC57;qPqEgi^p/cEVo'5l?i;m7<>`[:5-(pk0fH+FHnGMo4IId
]:;Mb5YoH*H+c^m8aT:b$=VDSWLE1B'U07mhVn-ftghE[7@G1_0H^\J<;[.iMK+tJBmq!ioq[SOe1H?>[K^3s"\*p`f7YSRN,nF'M0pY6j<%+!8gcHkt
*ch@NTMfX:,Zk.7A97m.]rdF8e%"SXWO&+3a\$(7r$Q[q0-JgB4\_^T9;&*_lI?C3i5iLPTX0?^/kJ%<)0+@+=H8UHe)kE(__b0ZHJ(*6HT)NoJa'P1l
<tm]p\s06?O+@m'j&<*"/K]GUGE+UES/"OU=\kq0@Lg3l#Q7E`?O"dEMsslrDmfkrn9rscbOa;W+OuOWme0PYqTZeP<m8q&H_4M"#"%+&')[qP^fEB8:
jbe.()VB']#j!ROU7B6d!g\S;T&tXAVI;J!.hc>!k7?B5fFm!f:L9+nD]Rt^@-mn`6R)W[#WI>],_;/RU=>Q+#mLX%N?8UlhYnh2d<B!kk?VqDH/>2"X
+D,JGoH`fqY@tdCsF/jD9!a;,D(#Xu4($@9?$`'HAZ]!Xj"!U?k-.0Ng[qbN4KTTL87lHda?1nHTY`GfcnI4^VYbO!kG*8]ZFtB+]:Ga5$H8c_$:i_.n
?&NrI#o3oLti56trhB(<5GO&VMq(P[mlZ2[P;Lo=#G*!!P4^*6hN6U7e$QdekRRlG^QnZ,QbY@2%jl`)eZb%2_)9QEuM76:VgT(o.%2pa7OEur>%?$F6
Fq#oGcfADSdF*]k@rHf_u"IR:19c(?s]UA-@m@^1W@YQ<57OmsW_:feW3YpcY-M*a-H^ijV4P1t1/=;lqh#WbtV,XhFB!Tj_<6!K4"eWVUCR>W$F.<lB
312=`,h-3)_74+%^'kPtXq'C"@5,f%rLjR4dHn/IWWbT8_`2T&&#p2p3#+[heQcY.An(KZ$4m3"&(FWVRsB*IFAN"=TiSoX[n6gp$[/r6<)K*2TiJp'=
#e-eO'@OGcYkq8.U'!^1CIm0@4+pZ=`#00P+(aJ[=NpF2jZOt+`k,7lq+7#R!!Mc`6X)gJO5r6r1Z#di"r@2AGV;#D3urCXf3+9Zs-Fn5/Kq","i&EZF
`UD',mfL+bEiO^bMoM?P!a38gC/C(1&m?qJ)]/jrs*T)@s7"<TC3>4t.%'@=lYOqI5Fc3u$f3GY')#;WMF>3`FIE[j.X7b&b8dBQ"t-C_-6B;!sO"6E)
:4K[=D6H_=!AR?U$p$2*qO$L=K,(."H2<Og))[VU>aSR75YL?0gWHa"u4<[Ya@Q*XhSAWA`jD*emZ:oD'/!+Zb\=&cjb%<kc\+d_a7O7PLj>BYI\#c6%
GDl^m!=Zs/3[;qh;M$\DH),)_-XFV=>Df0O%<mEj9YlL"L_]tk85Oq(=Sp9Qn*%UL&7mIJ4W^!4R<HC,64W--3m%B,f081]!LAuS]PI,f(\bDt)EOY,@
"AImcB?)qGNK8fG9U2HU]\ipY<GC,r<'tB$MT;R/Ilu$55@1I0IC-ID8`.2UrL8l?FF8+JG4rtVDNS4eZ,Rr"5E!_H!`][CXBrSYWhF7^?Xq/q,L5F+p
%?HL+SV42n1+SK@[+3=Ra2VGMBnp,<IcgNW=^VVj%l0@OB]_#%PcQM'"_t#_jP]1McrSUoo@(+>qJ@9-:S3^b"?foTD-,:b=tkl'M)nqIukE%q1NLV`_
*d&c(C/DLT%53''7Iaia`ooYA,]c!28F)`SOpM<M]@@@0RWNS9*^GZnBe>.cpk*-UFeQFD)p9,Y5n'.r;:#WGL3'#"CAR5t&)jT]8=6FkKhs?*'W($th
imrW:0@,W'oig*Y.CG*R%nYMq*L;`cHDQ?:A+br2VAm.U3B$!lVdQ<&9V.f,DO$l%LA(DVe`%&e%J\P$Q6S,l]\l'X`f:7BAAYDYQYZ")`W$oN-)_iaX
o<`EMs+B6OAIi`,CBSiH(=E$,N<r,]Yku*aM0ni?OI4I=fH0Di)HV)&LdeR^*lR&t;^FG26!+7K0J)pGPisMAd:*CR_+QQ@gj7nRJ>^-@5m,8Ds1eVg6
M/f)"+Y8]%(0n_p:Njk:mZ)%spU]3%A\6h?3#,W56Q[e)^Pc$K:H5OWRo4nf%5"^_Mjmj]`Ho*F&ka-K<4q0?cV;\a=jJj;Nl5,gK[.55cdg]!-^5t+H
)jVPkrmf%L#K,C+e:$VP_%k=PqlI(L=052LpP=dW>P97:H,;5j^QdTE]*DfaJec7/MF(5MS%&,dOjQR5!./!Q<:GTFo^mZEk%Pk;&,WQLG0<MUd^e41A
#+F/[?N>cc@NLjo`Y]$9*!q7W2".SLi-M0P05/M8Ii7.,A7_fM^+S:qdR@29#IO`dj)LaBY*%N"Qr=3Tt@AJoOli=-:l_S3Yto!K#D!<h:C8%0MM,GL/
hTNP4LGo8[a&<)bkEgG:?:OhRH9nBONQI;[Xsq4)dR9>AsD!h\8I'o#!doMa0;j+OYtGY@rol5<L";@)7_j-$1GMcCQ2OS/qBht#u_B:MAY5gDM=%5eQ
q]\sjK.W"H`S(S-b>[Qu8ml$dJ<Ei11,>@Efs/[.oc*V$@6dk7YL]neE[<8A-J46@<<o$+@e!26@B0F+Z(71oE;W1$NYT&96@V$S?fnQJ_$Rc>T5spaW
/q-+_UM!T7.)4'_]6B++i/)iDMS`=AYsFSZ9%5E"3E=BaNe@"#BFMI"=2ApNc0#7.P"!JV8WM;OcuHuI[4,&f'K(cCF`meG(EMW!KiB\4U-E"Bg[Rn42
qm$]Nnm.cX@ME5'G$I:R-G3/G':cId!iq;Pj^Z"J="dqoL1D0IN'b5Ll8`iKkDsBp"QlS&o:Jf4Qk)-Xj3,(m:F!$%P6=BhAn&LElZ(E2!1VKR12\a%T
7Ce6?+[p&M9u.48`pS;T8hIN"XFCikL9)4cTMB\%;1J`jCAk0gMX2Y//2k/c0d7.0+*!gO<Pa?0,!O[tGYD<3=h/M,_QJm.-^YdP2suk;nA%W+1IsEoc
VY98%"C>CS?@F"O;m`pKui3jQKM3;li_7kG;;^@HP&*/s#e`"fU0j!qC0$J$p_bWUWF<h88Whhj(*D[bnFX#Sjo_p`cn9AT4.4b(9H`8YT'r_;H@'P\m
]3sBSe(Q*Yg;K0TBIBLe!:N7u<D^5knJbafmqVZq2!5TOu!=`Z6i5"&m<Y2aXlm3XP%UfkI3QGEf`C;^_fU>@cC:i;NiqiZ]0=QN&Il*00a(R`"Op`k2
94\?d#cu-i%Ko'X!^jjf<]5S.>OJ*XihMAF^NsY<W#o2R>5((d#A*[HPW>[%L/tV4pK;&K-!e)=@Mh<D:U*Ep+K7[BUK@!Y4m#P(rl4_rI''=tMfc:II
%^E"#gp$i%F&cMkUFfg&sP^M"ngdc^W[19R_c.G2.'t@4?#lIi`-2\XLDJmIq77,mee!"EnAe.][3[i>d<;:6q?oYI9dHk-m.g,Os:VbW,[qD_[rV)&<
+GM5ob<EF,iE2L3&E\MNlpo%RS`d80?>`$iLaa2$;$:T\clC0L++:0r[U.#H+[%d<Rtr2$i)N[tSk;a(Ecmc'T`'R;[S2F16Gh<4Gh:ouNndD6R73/Eq
0oO+$5SfC7F)ggsM*9mHIi?XlKlF_KN;FLG+2/j01CfCrfuA=kOqHgV`7SV49MqG,RLU-?>+42#qnZta$C3(EdjeJ>GkP\<qt[p@n@R4.E,6,cb8nYsS
P5j)3nCI.i+lLP!IDTZ)oI)LuLPqkC-i@'VAYfV[\e"`O%]U1sM(5:In<'Z^#BR4;@/Q/^OGCQoiNMQ*#Pcn*OG03L!8kY'>I4[76Uct<NW%FX$/qXRt
=d4#5/Deckf^(M`/;J0ORA=Z#2,cjm.!QJTA1nK`+oGq3I@%)hJul'DXmo^LDN[P(CAbFXJ$SR)kt@$"cSDBmHr3e`^-Z?\KsjB"-mY6X\p2[I6q<uUk
c^mP8*.lOM/AL.n.3_<]571%=0@G!B)u-nqe-'XeuA7to&GAa`CYm)9[W:J7Q)O?nL@b6=(@c@b)ScCO_`n-K5giY8O<!;ktACPYD,u6eSmq=RWm8MPG
L/f*E1RD%[S%p)?^\oTON8rhdicehaim[PcMuc>W.]j_*1;VLkRGX(=kQund0ta6(1RoMb:A`Me7j.e\JC<[WIHIk0U9"-;(%;/<$-;<4YmPh!DKs,Xj
:1HEndFD@W7b7j[e63/Q!qX0g%^Ta!Z,$gQKWgkN$D"'_.J#pi1"<ksqIic?73$-mZ&r3rt7-8t#>gXGfX_j@P?T@D!1_:H2RcY&j$n`V'LNP@>_!:/#
\bJn5P$Ctn=J@02Zjd?(8o:m9p)lb;&?W8s9X$AucH5F%3D`cfilui';Dk;9K<DA&3_FLa,j^$,L37rj7DqI(sV@5gLF?<bZ]$EgsaRuk.%TBuHd7D>L
F1GUjcgGJMgH'ipET8%m=G8,NN))[QIE`<&l0Zk9pTFC9Q[6\FP$)@pinlIsKa2\`IIsZB_Z,X.%lt7*U=KBm9TECtjA74e:2CmZ07FF%NVQ<-Kt_RG!
`YYe_VC!)gOFYgQiEAoM5KCC$'uf[[ZRoUQC7AX[Q7:;gmA1G>'=&\VC/,"DRX0`d#.L=d/>ht4cHrm-!R-UN%S2/\V(AdeYXFmS*Gji!f40c?Ur$>Qq
3@I@9e/&n67:DMg:a#iUf#2Lp)[#iS4Wn'fsC$(obTkdAp9?iV8C??417T+8l'-Kce=ODOJ$+.TA-M[TpqM07J9tX.K6s!gnAO:S4Whr8\+$:Jk/d%O=
)I*4JX+H7_>kS?!je0(Xi*6B;b[;b'%mf*hY0YIHa`Z"a=uMR0WRVGQjYq9.7`P&BYBrO%j+CEc)d9$:j248IKWn*k*Ae47W81UQ3!C9F&n0^XcHXB'L
-qP[.q4anWm>E0>3[Q`<d'"cQ"pc;qoW#A>$Y&@/&6PPmbh/Fj]7%gu=/eNhuZhLd`,!!2uYghgrK@X=]?V+__`S\Ej3I^cobN\#2^"<ipQBG`6RoS"=
LQ^9-TWE.kBpl@Qqg*7O1+cK>:&_da!PpfTTjamk^^U;J!PL2*;L).76A0cp13d58<im4:JW+It._(C>bNlP@74@<(-u\6X%&M!il!nHA$VG93D[t+M^
,\A:H#]4cI/_%BbL>OT]Dm#TSRnH+GO3L5>:d6<n[mF4QK.^#Lb:/6)%nHk$l\6PU0Y(tX`9(=3q.1gju:LAYHqq:G42N*.%V:3mZqVLOCpOsjOR5FNI
Hc#g1itFHW_;,O@i8kKlOV<fs+Z'c;j9CHXO!uLknt5oU?&-=3]GX)$X'R%fa$IXPkQj>i5gP[rM[(J=FALaJaon;\;YC-X'hJZfcSUi>T;d_[!"Z"o#
)5?]nG1pOTeoDSNZtF+<3@>[qcJ)<`H_htOnT[4;9&H=K;%q!;G.+"5B),<Njo['[*riO-7LhK[:K-B*lJXbTV"EFU'k8HltEWsaeZ80@XZe8J9N]1Pm
R_<ODChOiR>]B"$IKb@[g6>;HApamA,,?3%/a6H\_7VMl`d7=(*nc62Ze%65gX\`j<9.mPoZ+^Kkmr&0k:37R?9DT_8_!XY*k=:bjl&V?KOmfga4MN[N
G&MB;<cSQi\J/SZ\FVfF"$c-1PcpLWeK[]MRW^8/H0Ak(b,SRf6WDuMXO/p!l:QDQTl#M]7UgD$phW;hDp^,J+`gW?kDT'YnV]7e?kB-8!1"[FM7/!B)
K)XZ*as'\pH4;SM$!PG8LA;gif5Yho+0O8r56JWr&=0#9#J)3Y14ufFh.3Bq&<ES<s-WYk;+3nd*I*FWVjO=DXbIi?DB_2B5pQeUB=pYm!E=?_L=t9\P
UFie-sAnJHrQ4U-/>h_lF@8gp6Q'[$b&_L9uY_X/%jQOH&q2GkZ(bq5DbWELDuRDbTce@]![aU\\A&QkCQEjOjh8`3uH\NDt$BEP-i4I2qrWB3-#[ROi
%!IU/'I'93\M!*(3ted3ZH+WCgLS\YLLBWM?o6ktFkK;fXSbY5+&$a#Ji8PmO]hH4hXdDhAQ5_]VB)i@h?d-42_D5(A<e)M?6l%.sLo:a0P]=k'Y<oZq
@#n\P`WskCGksi#Jqh%^h&XsgY)aP1B@[D*jm&,ITrpoCPYhCg&Xr0m3gqX1]b8&suAmb5*XJ29bE;8J8S&=mVjOL<Kj0Pc)Isg\Ys6\S`m%+"qGOZFI
[6OBbD&48uiSNum9)2rb,A*_#0*WN?;h0(@^)DZ3KR:G]5(Vaj^86R5d953]LqnD>"E*!V-n3drR6DaLU#n8FPot\qa(kd*KKi!88BT6m9%t5FO!'1WQ
&d]RDG`NCYuJfN&0g5JN:o<?[M*L;?FClL-FG+o9H6Z$)48*u/kV)I.Q+c![++lJn2VJPe4dT`N4m=8,a8'uoHC<7R4Ar'LW?B8erI'l/N>'5I+]U[-)
stS:NBu,CGlkaVmL0/Hatg-d(0$/K1(4+8Ti:6feT['0mVB2+So2P@/=7i6PdC^VioEDY/R5f6[="1A?]3nW*n?mW=^XJ)&`%D@"MQ:4F/fmFd=2?4$Z
0g?nl@5OHbS8&d)**$T@m31.b(5M!a*@!$'<=,VYpU20/0J7PHST);,#><b/9'!cJ_!g8#^t?!l%'l2*K2H1MD'1%HK8j'd>UNj[')10<#OKRi20\fAX
[r/gD"rA;"/iP/p4(\?U+I&&$knHMS>=.KV!Y9P9bp!F'u<=@^>Gd/!_9qC^h#+7e,o+WbkC*Y,Er$3V`L/OUr^_-epOP%rg#tfSRXH.rm$t8duRc9+`
(q!h:NSPm6QkD(>2/Y56d,C-GSG%#Df#-`EB#`gaMK:,5,,$M9UYoL"fHHZ/&2rLo5fjDlWUF?"!tHSS!Eq'iH0Du=8l(6Dm8AG"M<^cAaaqJtoK29!$
LM;k);.#$7OSDgT1skl!<Y$j9IcAF&bcotp':eX*r;AbbmW"Ace3F1UWSI[f[pQ?m?&lJ7Y.aHp&QYD+me0E9(M4I4$ah!):G.qht&(c3"):P:^Y3nnD
2"7CiU-`pHd+r`&H(,5W2"><nnU<]*S?E]kT-\#AhdH58oP!AAr;tbfKWNFbBb<$;4m.QpY.1q"BW?pHU)VJDSrJMAk'/-k2Ei_h405(T.<K;G`8s=@C
T"hOl"8nf];\/6n8[KTUQ$]/*dRi5$'O`[#M"H&k.On7#Pcg]Ep[lCi>,DtVOMV4PQnF[*Ld:WSf.YHP@;U5;sC:l,E0h1L`N_ktP;m!;A3nS(JX0*(+
Yh//hqhR5FDc4oV>WIU9`XnCPGWtYnGh8?[=\V#T`TAbLPcr7C-FAKr#d],D;"1IjkcNI(m8_DTi<c^Ri@Bk$1?E;R<bDZW^Ij4Ug8r1Q=18eSSdq#)Q
DABW<:9LsKrMWG]?&$-JDYKsO0[[&p:`!R#I*alu93V[/]-Y+9SZa]M4?9!YXUtsWA\#%dH]e&eef<O5'kDTpA\8n?QQ/G-S3;?#l7i%io9XA+9rIdAU
cJYU^PB?24"2E3#@g.^Ei;I!fjOI?h/2)T@Q=T-$[Z-rE/H%$ATg4dO2?e!@%'nfOisu?MD:>SFcu0l%7cC!o.YMZ2oLVJ)!&JJH-H8Ho3'DOQk!ct6u
mm-rdnm8*l';#0`)I<!mi*5',!L0X-EulV\E>,]!DB7*Wj_A+QkX78,-/@6sZ'8OB>f&?E_r$e=a]Of_9GpMqE<?c<Wdr.,>.!<NK#5-Ef&]NokljkVR
44R8CFd#"bE_>`@$31N(Gb\Dm-q%2@WX4]ISA1h2R;@Z@>7a4^AlFVET+W.'W!).)7oh:oT.Tm]u/h6rnt$`!kUe;A7+-FWrn!(j%rqX#kBCYPXIr!?(
r5.>)k14@1,_20PQ-I;"MKJG$(V,*#7Sd9Ytgp9YPcO>'^/W'u1MjE'e]OK0U%F5F=<uN>mBSfUi7=iq,6@VYsE432uODLBOHO'uiGs`jgAkMQ#,^h-D
[H`-/?Ct3i=V+_#K>/Yb!@n;d/"<^*"F3Nb]3h;=r6)>6mNh2VqcE4rcecI)^3G*MG`NO>GclPpbC"<ACp/b&P("0]53W=,/cqe#m`H[%!Ei&3@O[cq2
rk/[#b%001fcpe[haBIGACq&*ugBBKZ#Rbfs"T3qE12tE_CYf1(.@G#9N35FPRE&<c3'^KG(>&%H0U`VOk[,Uof9j-i*)[]!rB.(RQ5U!Mj!rM-i4N.S
F,>h')YO/=(m_j<^Z'6@P2`K4$q6XihV6jE>LJgWCSdk%l7*=tSX"B,*j:pU$!h8J!rjTLGEVU9a20VNP.&Q=RcES1V4M]]^;^,6t9l0$SY5>e?$/;#V
D\2XW8Slg&<oN6.kh)d$jc](NE5';$ka&Jj8>rt-6FhRu$m0[NgZVBiEA&:9`17RL.Jc;oie<"68WBN*Zl3/P)WOmPV*m#!2_XFYJIZ[(ig;NYKT6Oga
b`AcZB/<fE]gD^kdH)ibel%IYZ5a7.IfgM*;hf1<VDhs.R5`m^jP0TJ_l3P6>D1*[6G>0?8%JS\%l%Jkrcs-V$BYKT?JPNL"9oR:[=\=m]OR`7gKYR\q
I(b'Dj>@Q'A0(0XGro@d4V$A%FI[GG8og_6ftTOKFRSnkY(s'Yp*e+^Wfceb(rY8`HU%.6?09asq%?Fi`V\&'V+"c^PfgQFr(4goJ.Y3,PX"qjAh3%Y9
bm=Unp+Piei41e'BK>tFk<VP8o.&K"?J$]'j:'LnY-tYmX/Ua>#30"W'/_aBMY6:4YChBlLCC_Nm"BEPB#7TC@GI#iTT4qn]>e'>HMeNq00N<c5;j!ae
pY/iWSU24MHji*H)iVA\b=6!5`l/!='O'Cm1fD>F"\T70_NpgNa!8P'+l#l6pd8cH&%er;7t:[U\`V,aOSVHtf::j=0-7%Vk2T]$XP$q-'ko+Y=A`kX]
e^Sg:R6Z#(=7*]RSpoEH]<_"Mr9\,GaSb&YeCbDbj08/ADt#@4\J3)DS&rWt9C?:;M]aiG)h5[?aJea8Y\=MJBQn?)\#*.?Z=(\I(\&Z2Ne69P:m">d*
inX6t0JTpkJ',_ICoofS3L<NW5"f\Nk.CN`33@TY6`1)5"7i-#qGD-_F`;s^1lJcLE4+F)\:pZ%E>(Yt._-(3[R^Bg'UUn+6*as(5^d`9,G9FpCiNB80
hL7O:er'\8-U([HG:p0KaG+_[ntU7N&B7IV-."[O4#fL%'jhQ>OBuT9$<Iu`X=8;\H8Ss)A;hCbY2h3HFS3TPJ,^>B[eFF_Z\H<s;P&2VNbR@4WP+s2@
Qct=SSu<F?HusqJkr=/q[2FXY>FG'0L<IcrdXsOs0r"RJT__,^]1eCa1&K@[68i4k)_#eLIFCsRGMH(^P>F2<5-?)(YC'WTlEO'6fiCdMPH9]1MIINCM
&gQYhN#c+4f&M_U8Np^aug`3gFgAqqYSIaK%L(ctZD&Cs-.tW&s(YMj>Ip:`R)W4:ESQ#:kAqKcqc.@>+>s-Y?;S1?FhKnhI4P$^*Rqnq'7M+KcS!hCp
bie7]\"Z%/qE^WUNn6'D^)2V-;'4%hK9'MUIo1!QOCS&nnAY"a%1>]&k#YJ-;-$Yufq10h$nR0'AuT>J1M!_VJQYmM+L*d.A)^t%K\"JT[E_!%!NqLPW
`L(0aHQh-\M,_1!;+or?knNdg`>EEo&/Q)'n7ml9ZAU%8ho!$Ve_Zbd8"G1qOS>%Nq_=TRuUKd<oWY",-@tSnQdMpJhgsnMI5QB*D3'Zm+40<.J]tW*E
%"J;boj7nOjtIK$Z)AUK[_7H)_>6sL:0hJXa3)Kq0noc=[)G(XIUjP\-lan'f-5<M,?JE&-bU!pP"N1gUn:J>^T[n.Xp#c[lRfkbqOYG<:h%W8V3Dmlh
RtDXB1!"DOE;\CTG$;tW>iBoW]VPqW?Tim3<+$VG,WaK*,"W8j7JJCnsdQ<S_BdB2pIhiPTDXM>MYlo5NI.b-?%DL6JQ7ag&AZ^&T5`C'FE^=SjEc"3`
qcL6A(>:nq]!S))l*ma/\KV#QB1@fYF=M!g*0*Vl&96<&ob-n&bGUorUbdo9?]fdLG1f]!=ok'*)nsEOf?"]#BeL_sP*NRLFbt>EZdj;,in50\92C]dt
4pBbc3Rm/hS@2.4.\MJfkF@q/5UbI4[n&%W&dn@U:X\N#r1)dI&8dFA\gEdA:63g2"5C(CbQE-7;$63C@/R[YSq$#-`#$%kN5JKdIX:`$]/AHFok`BTq
7$Q:a1G[PD3a#7m?g06g%0f.F<62Yh#j]59mE@ipO]g5ON":2/a*#4GmPR,j^nPlT`6O)BcN3<[JYI*EB_aU\BXAZKqqM[RD(28o),/J$.9RQ<(kP).A
bPX"YG(rrm;leUBHV/T9\<#LTFA`/4#NXp"W$AQiMC]VjJJo-X%%0QTCaQbChtP3#M=mRm'rnl6*damU"L[G<)2GRq*`Z/u*n@t2&(WD#j():S[?Y\@6
iqu@p>h]<L!a4'?U)i!Ku>sBE"Gq"1);tPWFE3P>&Xh5S;P5R8`EL0EA)(EN]8SjY"o->&_n#QI,'B39k>77+/\Xo4WW^L#no1%7E[#bE#P4M;]U.m5C
N[u,7FA_8B5b&5n8.IHkmE"/eAr<9jl!j&iUh>"%0oK\AAN]gLN@X^).Bo%rpo&^H9dXJ2R;B1TY$n.*0kJJk6a<Z-:5R;3kPD->:;S)5=^"_Oa-+>)=
k5$P2R8:lOL^L?DG[]F6*CX_(\:]YlMPGJG%#;)f;-54QFCU+oD?Tt/&:MD/\R.UihJRrh#Od6u(C.k9!@qoiPQNjZ,CZ&$sR>5PP2gML<L,q"9/cp)f
n"H)1)QK>H*hM2&j2X33^J)mV?*dh+$B1<Ye(bQ'mCCF"H(lkn4?fWBFm\I!'+Hfs."4)R`hI['8@SVPg0a5BT%A.(=](>OQcDP>e\dpKGdJZT1YkOX6
mu])>-6<LJ?sGl7dns=aNN<m_()<X4(Zp*!kUGJEE&+Z3WBQY-OX<E/iL6WSl:6[loTuNn&%@FsQb9+L$F&S8`^LMl;$(Fq-;aOg0,,q[p4S=i$[rofW
q9R%5uPrr<.q"i20R+D&3Noq7s%tagS$UJ-E/e#:!J!6eQ+=?7EQD8o(=?/FAjpBlZVC!785B^$QeGAGV$B:Gl^4bA[>2Y%1!oBM1C.(6D^5@QTBVH#r
B%Q3[:b_@_0:t-b%m>KZasY>=I=Y$0$7n-q%7hCV7]nMp&VIl()Du"98/:?Om!)Q*oPW3WBJPTC'fEEEJ1jglHgiH^)?-'\T[;#gnk>lVn(=rI6mn^O]
D8)GkZYQ9Ime_U&i5akVK<K-k=Zk_<Zn[o0J<WSpPP>jRka$Zkj$5S/cS8Vnus/m)ULmG7h;7^Ei_J?MJD86lHPaO*RGhqImR[$h1>os&pgFE6m"muNK
)s!5S;Qp'qgL4=[%iW%lX%>.k1P&idmo5ZWq5MdL3>p?8R1qZRZ"$l:_&6,T[Q<G2I!Nid:TF?.$dXJWM_D#M1.7,IppZ]80A+W5d<G+3\XTUm":HQ_S
<or@o*-RqL&KXH=Zi7e_bI=[8:]9L(ZE7(NjQcHRmY';)Qc/P&LMA+gO,aaEMZ'`Z<IE7M.ho2Z*8Cg9oDo5n5<OFZrp]L>i0Vp2s4^o\f>%:WJ,@u-s
7a;,p&FgA?iTHLrq_-DmB?QWDh%`#r'pP\o\ep=1ZP:>YD;R%o_MPj<r'gTa/u/JpZ34F,V,?Z$[1$-q9DL29Tb%VVi!H-4?HXm/p)DOM;lUB;r9g@=%
,07d+l/qW0+W'NWJW3?fWV$c>KuP9<3uE9.?6@&<]2?UdBpj=-ZR%WL2G:H/S']4HZA/U7lHQQ,8VKV,OT><3$tcs7,Srl4OmaDH8?`CYD*Gl23e)7/S
Y]1Zc5QfBNF38^c"W*R`,)EXFB`(TiqkZt%<V*I-#a0W(HX7aoheJZ@fB-l,Y0YY]j:3akiiD+r]FF(9iT$'"T=iUbMS6E+k#OWL#4T=m71H()6L'q%o
Bd!W5CL/%!I]Dl0drO.?uOO&<,%&1KKL`2%\`cI-$r2%7l;efh**RKFl-Jko![4cSq<]N3UY4p?-gL.iEVEdfL/?hs,"@Z2q];+)@.sSq.rURMPeMf$N
@\oi82`4+R_jk;%e8nAOE''U)oY<"t\\BI\U>8o#YPQ2?WfB^+euDXt]WOHps,_]0WR<S/X=$!fr)5Q7r2"H'U=@0m05*CJEBZ.t-PWec";J)k5=Zlr^
kF'3QiYc`-]G-!'p/(K8_l.IBPa2X'!G>I4U@/!VZKY3W<Gm.]/VDT16kE"Q?P/)'Y?W'D)"aMD-J)FNR.CT,Wm^<EsZ&'ZPi?4.4S4JZ_BuDL3,'.bA
'4d.lAii';9"O(*(a4M-D$i'JV5`GCF>V-::8eRQuOhV=pC'&XKG$ltE!h#L_-]S7EtYT'fm3V]YB@40J=,Qd%$pri:-+0FFif/,7K0A3iIbPJFo%OU@
>tjW[ohd$+$2pZ%fof888<ah9@Y>!]XHfe]j[/Dd.A3+3Z\J*H>%^GWdW_qf5KU>"X6F)(h4IS!d"(qFDb\m8jipDI\ocl2'W1+rGGThFduQ_#j:)!t@
mFt6:dk:-+dc@Y@^7$K!sU!f=-AJ]8VEV'Q8+\+;rA@*]EPQAR(pf*ia%,^$mUKW!;^peMh:Q4bcC>2Y?PS,hPUbNK2YLsc"-YK>CDF6'&as;nAL'U[e
D?]5X,F_tBbJX;8EY5!V:O_U[V*fLL&icYB0HiB*WDnlD2F$UI]RA!PgX@DL)&g:X_`RQ=9@hMq5#p]:.eQUq/Z1nKX<la4e94PL/=Uk<7eqGa"%l"cM
>OPrlK$,KVo>R^YP=hqOM[X]k@Rd97Q9CL.W)2g2#Yp*<Oa7g4TYeG6r/E9_'Wt/#K,e>%3uO^L[DP5lR?UmT-iB4R=]e"eOP>6V7dW@e!.sU3JcCa@N
5]fLcmRiaco,VER%"F.[j93(nf;o2O+f_jHW0ZjkBZ+V:lAN<B[6@3ShA[6,4Yoaeq8P<Kur*kOWo`Kld/Jh6F2kgoGBu$fp'&`aWdaqA9r.b]%.'^)/
+56%iqc2d#VUb-Bn0U8*D(`1OXHRshc6#j5q2C+Q4_3A]OjHVtWf/$iY6'aNT^D(c%5:N4ZR_(r.hcDT$rmS9qJZ2t6n<4XgNNm(!:I+Cetd*;EWJ]US
HSY*g287rXc'&N*2/VQ?V%k8]7.:(1s:6sWA;7d7<F\JFLA$_V+i:%e-EYt.`+Hk\(40qn[lF3i.lJt2g(&@D>Ua)AfoIE0@g43mXG=cPel>s%UM%`U$
ZFc\+Y;qU8k#QOG]]sUP6;:Mr[f`3i"Y]E#q\*=^i2$Jr`HT`sG,jC+FBe_I--V?$,cKAdS#Y*a+YsK*n:$T"EM35Xgk7n/ptZ=MKd^FAJnK*'h=]lEO
o=D8QWHDB]fuAC*s_cBB^dR#f"^t\IUMt;e_5@CD`u9Fl#_.NZ^0DBIb]eXGCJ>,r+eORO8MX8r[RJ?If+?L0DtSa+FS_:D<1`9O2$VN><i,d?FrCVDV
:&7U,9a0D;fgRE.]PX>q(&q5(Hr67ND`K)Zl*'\4b<4\or9^C(D5Z1*XYhJ#3mZnQ[183"Ccd$r8Y>.a;)7.,md6HgnY?>8pCgOc<E.-O(2mcPPX25.3
ZE,;3h>[Nj,e[_M?]b(&mmQ1+sLcY#Je0uOp[BUN%G)Hpdq)I:!@E$kI/Hej^JfQ16*Za]ZDb?X2Y%-C!`.1(4<2J-^!<@5'XBJ!%J^4ltQ<O$M(lJ:4
$OGCmJpbB3G53#W!7NDmfX"eVJ/?_eB<@pn)]49EgGml8rO]/NrR8H^UZnhH7H;PV;_,BDA>iXE$Q9;>9RUeH<D5%2[NKY.h"UU0S5PWP#TW+&-5*SjF
+j1hR`W6A)<gO2/44c,.3f+]dlHPJeO5;b9kes^#G@UZ>glM/=rtYHZ(&L53ce#FO#!_"`rbM<)2YI[?kI]CH'E!5"qgZigHQrd6^-,2hC6f%O9q0rQn
B;$-a.01hCH;M_oI'cJj#_kspMd&8G4Y^YY,4E&h!Z/ZA"H39'13]nX@9I4^cYpE/ru;'b@BY-njrdj%9/>9_LH2Y)XIf(lS.+1G-dq[$(`.$!]!K6`(
s;=-CFY7G3HeLO2Co-jOF[O'''
	exec(zlib.decompress(base64.a85decode(_SRC_B85)).decode("utf-8"), multiCMD.__dict__)

version='0.56'
__version__ = version

# -s runs for hours, often into a log: don't let output sit in a buffer.
_print = functools.partial(print, flush=True)
_unwritten = []  # why output could not be written, the last time

def print(*args):
    """The builtin, flushed. One that fails (the disk under the log is full) does not end the run, as -s has scrubs to start: main()
    says so at the end. A reader that went away ends it."""
    try:
        _print(*args)
    except BrokenPipeError:
        raise
    except OSError as e:
        _unwritten[:] = [str(e)]  # not e: its traceback holds the table, at every look for hours

EXIT_OK = 0        # healthy
EXIT_PROBLEMS = 1  # device errors, scrub errors, missing devices, or a filesystem forced read-only after an error
EXIT_FAILURE = 2   # could not check: no mounts, unreadable filesystem, a scrub status or device stats that could not
                   # be read, a scrub that did not complete, an unreadable /proc/self/mountinfo, a filesystem that could
                   # not be asked whether it was forced read-only, no root, or output that could not be written
EXIT_INTERRUPTED = 130  # Ctrl-C
EXIT_PIPE_CLOSED = 141  # the reader went away (`statbtrfs | head`): 128 + SIGPIPE, as a shell reports it, and as statblk does

# Colors (set_color(False) blanks them)
_ANSI_COLORS = ("\033[91m", "\033[92m", "\033[93m", "\033[0m")
RED, GREEN, YELLOW, RESET = _ANSI_COLORS

def resolve_color(mode):
    """--color: always / never / auto (a terminal, unless NO_COLOR is set to anything non-empty)."""
    if mode == 'always':
        return True
    if mode == 'never':
        return False
    return sys.stdout.isatty() and not os.environ.get('NO_COLOR')

def set_color(enabled):
    global RED, GREEN, YELLOW, RESET
    RED, GREEN, YELLOW, RESET = _ANSI_COLORS if enabled else ("",) * 4

_COLOR_RX = re.compile('(' + '|'.join(map(re.escape, _ANSI_COLORS)) + ')')

def one_line(text):
    """text as it is printed: a message, a note or a cell, on one line. A mount point may hold any byte but a zero: each
    character that is not printable (a line break, one that is not UTF-8), or that stdout has no code for (any but ASCII
    under cron on Python 3.6), is written as \\n, \\x1b or \\udcff. The colours stay."""
    text = ''.join(part if i % 2 else ''.join(c if c.isprintable() else c.encode('unicode_escape').decode() for c in part)
                   for i, part in enumerate(_COLOR_RX.split(text)))
    encoding = getattr(sys.stdout, 'encoding', None) or 'utf-8'
    return text.encode(encoding, 'backslashreplace').decode(encoding)

CLEAR_SCREEN = "\033[H\033[J"
EVENT_LINES = 10
# mssh -T, and a script that calls mssh's functions, stop a command that prints nothing for 50 s, and count down on the screen from 25
QUIET_SECONDS = 20

class Screen:
    """Prints status tables. With redraw (-s on a terminal) each table replaces the previous one and
    recent messages stay listed under it; otherwise what is new is appended, which suits logs."""

    def __init__(self, redraw):
        self.redraw = redraw
        self.events = []
        self.steady = None  # of the last Status shown (show_status)
        self.shown = 0  # when

    def event(self, message):
        message = one_line(message)
        if self.redraw:
            self.events = (self.events + [message])[-EVENT_LINES:]
        else:
            print(message)

    def flush(self):
        """Print held messages when no table will follow."""
        if self.redraw and self.events:
            print("\n".join(self.events))
        self.events = []

    def show(self, table, notes=()):
        lines = [one_line(note) for note in notes]
        if not self.redraw:
            print("\n".join([table] + lines))
            return
        lines += self.events
        print(CLEAR_SCREEN + table + ("\n\n" + "\n".join(lines) if lines else ""))

    def show_status(self, status):
        """show() of a Status. -s and -w look every -i seconds for hours, and without redraw (a log, cron's mail) a table is written
        only where something changed since the last but the figures of a scrub on its way, or it is QUIET_SECONDS old."""
        steady = [[cell for name, cell in zip(TABLE_HEADER, row) if name not in ("FS Used", "scrub_rate", "scrubbed_data")]
                  for row in status.rows] + status.notes
        now = time.monotonic()
        if self.redraw or steady != self.steady or now - self.shown >= QUIET_SECONDS:
            self.show(status_table(status.rows), status.notes)
            self.shown = now
        self.steady = steady

# Prefix each btrfs command with sudo. Set by acquire_root() for the per-command fallback.
USE_SUDO = os.geteuid() != 0
# Whether that sudo runs plain (not `sudo -n`) where statbtrfs has no terminal: acquire_root's plain
# `sudo btrfs filesystem show <first btrfs mount>` decides. None: not asked yet, as the run began at a terminal (_as_root asks
# once that is gone). Library callers that never call it keep plain sudo there.
_PLAIN_SUDO_WITHOUT_TERMINAL = True
MAX_PARALLEL_COMMANDS = 32

def _is_root():
    return os.geteuid() == 0

def _only_btrfs_needs_no_password(listing):
    """Whether, in what `sudo -l` lists, root's btrfs is free of a password with any arguments and this script is not. As in
    sudoers, the last entry that fits decides. ALL, a folder, a wildcard, and whatever else is not the plain path of a
    program, fits both."""
    btrfs = script = False
    for entries in re.findall(r'^ +\((?:ALL|root)\b[^)!]*\) (.+)$', listing, re.MULTILINE):
        free = False  # NOPASSWD: holds for the entries after it too, up to a PASSWD:
        for tags, path, args in (re.match(r'((?:[A-Z_]+: )*)(\S*) ?(.*)', entry).groups() for entry in entries.split(', ')):
            if 'PASSWD: ' in tags:
                free = 'NOPASSWD: ' in tags
            name = os.path.basename(path) if re.match(r'(/[\w.+-]+)+$', path) else None
            if name in (None, 'btrfs'):
                btrfs = free and args in ('', '*')
            if name in (None, os.path.basename(sys.executable)):
                script = free
    return btrfs and not script

def acquire_root(argv):
    """Make the btrfs commands run as root.

    Non-root: if sudo allows re-running this script, re-exec under sudo once (one prompt, two where sudo
    remembers nothing, timestamp_timeout=0: the check below asks, and so does the re-exec; one re-exec
    instead of one sudo per command). Otherwise, e.g. a sudoers rule that allows only
    btrfs, fall back to running each btrfs command through sudo."""
    global USE_SUDO, _PLAIN_SUDO_WITHOUT_TERMINAL
    if _is_root():
        USE_SUDO = False
        # glibc (EL7's 2.17) writes a program's abort, with its backtrace and memory map, to the controlling terminal
        # unless LIBC_FATAL_STDERR_ is set. btrfs-progs 4.9.1 aborts in some commands while devices are added back to
        # back: on a terminal the dump landed on the operator's screen (470 of 2,483 runs as root on a pty, measured on
        # EL7), and the reply statbtrfs reads held none of it, so a note had no reason to quote. Set, the dump goes to
        # stderr, into the reply, as with no terminal (0 of 2,469). sudo's env_reset drops it: root only.
        os.environ['LIBC_FATAL_STDERR_'] = '1'
        return
    sudo = shutil.which('sudo')
    if not sudo:
        print(f"{RED}statbtrfs needs root: run it as root or install sudo.{RESET}")
        sys.exit(EXIT_FAILURE)
    command = [sys.executable, os.path.abspath(__file__)] + list(argv)
    def passes(options, what):
        return subprocess.call([sudo] + options + ['--'] + what, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0
    # -l: may the user run this exact command? sudo asks on the terminal, not on stdin. It may ask where stdin is the
    # terminal (a background job then stops at the prompt until `fg`, as in 0.45) or statbtrfs is in the terminal's
    # foreground (`statbtrfs </dev/null`, a pipe, nohup in the foreground); elsewhere (cron, ssh without -t,
    # `statbtrfs </dev/null &` in an interactive shell) never wait for a password.
    may_ask = _stdin_is_terminal() or _in_foreground()
    rerun = passes(['-l'] if may_ask else ['-n', '-l'], command)
    btrfs_alone = False
    if rerun and not may_ask:
        # The listing also passes where this script still needs a password (by default one NOPASSWD rule is enough for it).
        # Where that rule is btrfs's, the per-command way works and the re-exec does not. sudo's list of all the user's rules
        # tells, and refuses nothing: a command that sudo refuses is a line in its log, a mail on Debian, and with 1.9.9 a
        # failed login. The list only chooses what is tried first: where btrfs does not run after all, the re-exec follows.
        listing = subprocess.run([sudo, '-n', '-l'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout
        btrfs_alone = (_only_btrfs_needs_no_password(listing.decode(errors='replace'))
                       and passes(['-n'], ['btrfs', '--version']))
    if rerun and not btrfs_alone:
        os.execv(sudo, [sudo, '--'] + command)
    USE_SUDO = True
    if btrfs_alone:
        _PLAIN_SUDO_WITHOUT_TERMINAL = False  # `sudo -n` runs btrfs: what it refuses is not counted as a failed login
    elif not _has_terminal():
        # No terminal (cron, ssh without -t, mssh): plain sudo can't ask, and where it wants a password PAM counts each
        # refusal as a failed login (pam_faillock locks the account for it); `sudo -n` counts none, but also refuses a
        # sudo that signs in with no question (an ssh agent, Kerberos) or asks an askpass helper. One plain sudo of
        # `btrfs filesystem show <first btrfs mount>`, a command the first poll makes too (where no pattern leaves that
        # mount out), decides: the same sudoers rule judges it as the rest (a rule that lists btrfs's subcommands refuses
        # `btrfs --version`). Where it runs (NOPASSWD, a sign-in with no question, an askpass helper), every command
        # runs as plain sudo, as before; where it can't (one counted failure), as `sudo -n`. With no btrfs mount no
        # command runs: no probe.
        _PLAIN_SUDO_WITHOUT_TERMINAL = _plain_sudo_passes(sudo)
    else:
        # A terminal now, where the commands run as `sudo -n`. Once it is gone (`nohup`, a logout) _as_root asks the same.
        _PLAIN_SUDO_WITHOUT_TERMINAL = None

def _plain_sudo_passes(sudo):
    """Whether one plain `sudo btrfs filesystem show <first btrfs mount>` runs, asked where there is no terminal."""
    mount = first_btrfs_mount()
    return mount is not None and subprocess.call([sudo, 'btrfs', 'filesystem', 'show', mount],
                                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0

def _stdin_is_terminal():
    """Whether stdin is a terminal. It is not when fd 0 is closed (`statbtrfs 0<&-`: sys.stdin is None)."""
    return sys.stdin is not None and sys.stdin.isatty()

def _in_foreground():
    """Whether statbtrfs is in the foreground process group of its controlling terminal: sudo can ask there, and
    in a background job of an interactive shell (`statbtrfs </dev/null &`) it would stop at its prompt."""
    try:
        fd = os.open('/dev/tty', os.O_RDWR | os.O_NOCTTY)
    except OSError:
        return False
    try:
        return os.tcgetpgrp(fd) == os.getpgrp()
    except OSError:
        return False
    finally:
        os.close(fd)

def _has_terminal():
    """Whether statbtrfs has a controlling terminal (/dev/tty opens). That is not whether stdin is one:
    `statbtrfs </dev/null` in a terminal has one, and sudo can reach it."""
    try:
        os.close(os.open('/dev/tty', os.O_RDWR | os.O_NOCTTY))
    except OSError:
        return False
    return True

def _as_root(command):
    """command as statbtrfs runs it: behind the per-command fallback, through sudo, with `-n` where it could stop at
    sudo's password prompt: on a terminal, as multiCMD starts each command in a process group of its own, and so
    does run_detached. There sudo 1.8.23 to 1.9.16 stopped and statbtrfs waited until a Ctrl-C, showing a password
    typed meanwhile; with -n it fails at once ("sudo: a password is required"), and the rest run on the password that
    acquire_root's `sudo -l` asked for, where it could ask (stdin the terminal, or statbtrfs in the terminal's
    foreground); a run it could not ask in has none, and fails there at once.
    With no terminal plain sudo can't stop at a terminal prompt: it asks an askpass helper if one is set (and waits for
    it), else it fails by itself; `-n` would refuse, before it tries, a sudo that authenticates without a question (a
    PAM ssh agent or Kerberos) or asks the helper. But PAM counts each refusal of plain sudo as a failed login, so
    there it runs plain only where one plain `sudo btrfs filesystem show <first btrfs mount>` succeeded, asked by
    acquire_root, or here at the first command of a run that began at a terminal and has lost it
    (_PLAIN_SUDO_WITHOUT_TERMINAL)."""
    global _PLAIN_SUDO_WITHOUT_TERMINAL
    if not USE_SUDO:
        return command
    terminal = _has_terminal()
    if _PLAIN_SUDO_WITHOUT_TERMINAL is None and not terminal:
        _PLAIN_SUDO_WITHOUT_TERMINAL = _plain_sudo_passes('sudo')
    return ['sudo'] + ([] if _PLAIN_SUDO_WITHOUT_TERMINAL and not terminal else ['-n']) + command

# Each reply is the command's stdout, then its stderr: btrfs reports some failures only there (`scrub
# status` that failed to read the status file part way still exits 0). The parsers skip lines they don't know.
def execute_command(command):
    return multiCMD.run_command(_as_root(command),quiet=True,with_stdErr=True)

class Reply(list):
    """The lines of a command's reply. killed: the number of the signal that killed the command, or 0. The reply of a
    killed command is cut short, whatever its lines say, and it is btrfs's behind sudo too: a sudo that refuses exits 1."""
    def __init__(self, lines=(), killed=0):
        super().__init__(lines)
        self.killed = killed

def _killed_by(returncode):
    """The number of the signal that killed a command, by its exit status in multiCMD's Task, or 0. sudo ends as the
    command it ran did: by the same signal. -1 is taken for none: multiCMD could not run the command (a death by SIGHUP
    reads the same)."""
    return -returncode if returncode < -1 else 0

def execute_commands(commands):
    return [Reply(task.stdout + task.stderr, _killed_by(task.returncode)) for task in multiCMD.run_commands(
        [_as_root(command) for command in commands],quiet=True,return_object=True,max_threads=MAX_PARALLEL_COMMANDS)]

# Where packages put btrfs. run() adds them to the end of PATH: cron's (/usr/bin:/bin) has none of them.
SBIN_PATH = '/usr/sbin:/sbin:/usr/local/sbin'

def btrfs_not_found():
    """Whether btrfs is missing from PATH (multiCMD's quiet=True hides its own "Command path not found"
    line). run() asks it before any btrfs command, wherever there is a btrfs mount: discovery reads the kernel's fsid,
    which needs no btrfs. Behind the per-command sudo fallback sudo's own PATH decides, which can name another folder:
    there only the note of a failed read says it (build_status)."""
    return shutil.which('btrfs') is None

PROC_MOUNTINFO = '/proc/self/mountinfo'
_MOUNT_ESCAPE_RX = re.compile(r'\\([0-7]{3})')

# A btrfs mount. device: the number of its filesystem (its superblock's), the same in each mount of it. rw: this mount is mounted
# read-write; read_only: its filesystem is read-only. btrfs sets only the latter when it aborts a transaction after an error
# ("forced readonly"); a mount -o ro is read-only in both. hidden: its mount point does not lead to it (_mount_at).
Mount = namedtuple('Mount', 'point device source rw read_only hidden')

def read_mountinfo(path=PROC_MOUNTINFO):
    try:
        # As os.fsdecode reads a path, so that a mount point reaches the kernel as the bytes it is (Python 3.6 under cron: ASCII).
        with open(path, encoding=sys.getfilesystemencoding(), errors='surrogateescape', newline='\n') as f:
            return [line.rstrip('\n') for line in f]
    except OSError as e:
        print(f"{RED}Could not read {path}: {e}{RESET}")
        return []

def _mount_at(lines):
    """A function that tells the id of the mount a path to a mount point ends in, from the lines of mountinfo, split. The kernel
    walks a path folder by folder, and goes on in what is mounted on each: so a mount is hidden by one over it, or over a folder
    above it. What is mounted over / is passed over: a path starts at the root, and looks at no mount there."""
    ids = {fields[0] for fields in lines}
    # (the mount below, the folder in it): the mount on it. CentOS 7's kernel can have two at one place (one that propagates under
    # another): a path reaches the first.
    over = {(fields[1], fields[4]): fields[0] for fields in reversed(lines)}
    # The root's own parent is not listed, or is itself; in a chroot to a plain folder the mount it lies in is not listed either.
    root = next((fields[0] if fields[4] == '/' else fields[1] for fields in lines
                 if fields[1] not in ids or fields[0] == fields[1]), None)

    @functools.lru_cache(maxsize=None)
    def mount_at(point):
        mount, folder = root, ''
        for name in filter(None, point.split('/')):
            folder += '/' + name
            for _ in lines:  # mounts lie on each other; not more of them than there are, whatever a table read while it changes says
                if (mount, folder) not in over:
                    break
                mount = over[mount, folder]
        return mount
    return mount_at

def parse_mountinfo(lines):
    """The btrfs mounts (Mount) in the lines of /proc/self/mountinfo."""
    # The kernel octal-escapes space, tab, newline and backslash in a mount point (e.g. \040), and no other white space or
    # line end (U+00A0, U+3000, U+0085, a carriage return): a line is split at ' ' and the file at '\n' only.
    def name(field):
        return _MOUNT_ESCAPE_RX.sub(lambda m: chr(int(m.group(1), 8)), field)
    lines = [fields for fields in (line.split(' ') for line in lines) if len(fields) > 6]
    mount_at = _mount_at(lines)
    mounts = []
    for fields in lines:
        try:
            # Fields 7 on are optional tags (shared:1, master:2, ...) up to "-": then type, source, its options.
            dash = fields.index('-', 6)
            fstype, source, super_options = fields[dash + 1:dash + 4]
        except ValueError:
            continue
        if fstype == 'btrfs':
            point = name(fields[4])
            # A longer path than the kernel opens (PATH_MAX, 4096 bytes with its end) leads nowhere, and is not walked: that takes
            # the square of its folders in time (400,000 of them: 28 s).
            hidden = len(point.encode(errors='surrogateescape')) >= 4096 or mount_at(fields[4]) != fields[0]
            mounts.append(Mount(point, fields[2], name(source), fields[5].split(',')[0] == 'rw',
                                super_options.split(',')[0] == 'ro', hidden))
    return mounts

def find_btrfs_mounts():
    """The btrfs mounts by name, a single file (/etc/machine-id, bind-mounted) after the folders: `btrfs scrub` takes no file."""
    return sorted(parse_mountinfo(read_mountinfo()),
                  key=lambda mount: (not mount.hidden and os.path.isfile(mount.point), mount.point))

def first_btrfs_mount():
    """The first mount point that leads to a btrfs, or None."""
    return next((mount.point for mount in find_btrfs_mounts() if not mount.hidden), None)

# A filesystem that is read-only is forced only if btrfs says so. mountinfo does not tell: a mount that is read-write on it looks
# forced, but `mount -o remount,ro` of one mount of several leaves the others so; and a forced one that is then remounted
# read-only (which btrfs accepts) looks like one mounted `-o ro`. BTRFS_IOC_SYNC (_IO(0x94, 8)) tells: a filesystem in btrfs's
# error state answers EROFS (btrfs_start_delalloc_roots, its first step), any other that is read-only has nothing to write but
# what a read-only scrub of its own left to be committed (seen on 3.10), and answers 0. From the source of EL7's
# 3.10.0-1160.119.1 and of v3.14 to v6.17; a kernel before those has another answer. Not BTRFS_IOC_START_SYNC, asked up to 0.55
# where a mount is read-write: it tells the same, but from v6.5 on it first deletes the inodes that a crash left orphaned, read-only
# or not.
BTRFS_IOC_SYNC = 0x9408
UNTOLD = "untold"  # a forced-state value: it looks forced, and the ioctl could not tell

def sync_errno(mount):
    """0 if BTRFS_IOC_SYNC on mount succeeds, else its errno (that of open() if mount can't be opened)."""
    try:
        fd = os.open(mount, os.O_RDONLY | os.O_DIRECTORY)
    except OSError as e:
        return e.errno or errno.EIO
    try:
        fcntl.ioctl(fd, BTRFS_IOC_SYNC)
        return 0
    except OSError as e:
        return e.errno or errno.EIO
    finally:
        os.close(fd)

def forced_state(mounted):
    """Whether btrfs forced filesystem mounted (still_mounted) read-only: True, False, or UNTOLD. Asked only of one that is
    read-only: on any other the call writes what is dirty. It answers for the whole filesystem, so the first definite answer
    decides (a mount may not open for this user: a mode 700 root gives EACCES while another mount answers). Where none answers,
    one with a read-write mount looks forced: UNTOLD."""
    if not mounted['read_only']:
        return False
    for mount in mounted['mounts']:
        error = sync_errno(mount)
        if error == errno.EROFS:
            return True
        if error == 0:
            return False
    return UNTOLD if mounted['rw'] else False

# btrfs-progs 4.9.1's `btrfs filesystem show` calls a device missing only when the path the kernel remembers for it does
# not open, so a device btrfs does not have, at a path that still opens, is shown present: a device wiped while
# attached, or swapped for a blank one at the same name, or a loop device detached with its node left, then a degraded
# mount with no reboot since the filesystem was last mounted whole (EL7's 3.10.0-1160.119.1). With 6.2 on kernel 6.1
# the wiped and swapped devices show as MISSING; the detached loop device, with its node left, is shown present. The
# kernel tells it, and answers a user who is not root:
# - From kernel 5.6, /sys/fs/btrfs/<fsid>/devinfo/ has a folder per device the filesystem has (devid, a replace's target
#   as 0), and devices/ a link per device it has open (loop0, sdb1, dm-3): the devices not open are the folders less
#   the links. Not devinfo/<devid>/missing: kernel 6.1 clears that flag when a scan sees the device again, without
#   opening it, so a raid1 mounted degraded whose second disk came back showed none missing.
# - Older kernels (EL7) have no devinfo: there BTRFS_IOC_FS_INFO's num_devices (missing devices and a replace target
#   in, seed devices out) less the links. show's Total devices is not the count to compare: it adds seed devices,
#   which EL7 leaves out of that list for a sprout mounted again.
# A device that failed while mounted stays open to the kernel (EL7 and 6.1), where show marks it missing: the larger of
# the two counts stands. A remove drops the link, then the folder (btrfs_sysfs_remove_device): for that moment the
# count is one above, which the second read is for.
BTRFS_IOC_FS_INFO = 0x8400941f  # _IOR(0x94, 31, struct btrfs_ioctl_fs_info_args): 1024 bytes, num_devices at 8, fsid at 16
SYS_FS_BTRFS = '/sys/fs/btrfs'

def kernel_fs_info(mount):
    """(fsid, num_devices) of the filesystem mounted at mount, as the kernel answers BTRFS_IOC_FS_INFO (the call `btrfs
    filesystem show <mount>` takes its uuid from; it answers a user who is not root): the fsid as show prints it. None
    where the kernel can't be asked: the mount does not open for this user, or what opens there is not btrfs."""
    try:
        fd = os.open(mount, os.O_RDONLY | os.O_DIRECTORY)
    except OSError:
        return None
    try:
        args = bytearray(1024)
        fcntl.ioctl(fd, BTRFS_IOC_FS_INFO, args)
    except OSError:
        return None
    finally:
        os.close(fd)
    fsid = bytes(args[16:32]).hex()
    return (f"{fsid[:8]}-{fsid[8:12]}-{fsid[12:16]}-{fsid[16:20]}-{fsid[20:]}",
            int.from_bytes(args[8:16], sys.byteorder))

def still_mounted(fs, mounts):
    """Filesystem fs as it is mounted in mounts (find_btrfs_mounts, now): 'mounts' are those of its mount points that still lead to
    it, and 'rw' and 'read_only' are as in Mount, of any of them. -w and -s can run for hours: at a mount point unmounted
    meanwhile, a btrfs it lies in (the root filesystem) would answer in fs's name, and be scrubbed for it. The kernel's uuid
    tells; the number only where none can be asked, as it goes to the next filesystem mounted once this one is unmounted."""
    def holds_it(mount):
        info = kernel_fs_info(mount.point) if fs['uuid'] else None
        return info[0] == fs['uuid'] if info else mount.device == fs['device']
    held = [mount for mount in mounts if not mount.hidden and mount.point in fs['mounts'] and holds_it(mount)]
    return dict(fs, mounts=[mount.point for mount in held], rw=any(mount.rw for mount in held),
                read_only=any(mount.read_only for mount in held))

def kernel_devices(mount):
    """(how many of its devices btrfs does not have open, the names of those it has open, flagged) of the filesystem
    mounted at mount, or None where the kernel can't be asked (the mount does not open for this user, not Linux, a
    kernel or a container without that folder). flagged: the count is devinfo/'s folders less the list (a kernel with
    devinfo); else it is num_devices less the list, which a device added or a replace's target raises for a moment on
    EL7 (the kernel counts it before it lists it): poll_filesystems() reads that again after KERNEL_SETTLE_SECONDS."""
    info = kernel_fs_info(mount)
    if info is None:
        return None
    folder = os.path.join(SYS_FS_BTRFS, info[0])
    try:
        opened = sorted(os.listdir(os.path.join(folder, 'devices')))
    except OSError:
        return None
    try:
        devinfo = len(os.listdir(os.path.join(folder, 'devinfo')))
    except OSError:
        return max(info[1] - len(opened), 0), opened, False
    return max(devinfo - len(opened), 0), opened, True

def read_kernel_devices(fs):
    """kernel_devices() of the first of fs's mounts that answers, or None."""
    for mount in fs['mounts']:
        devices = kernel_devices(mount)
        if devices is not None:
            return devices
    return None

# What one read tells of a filesystem's devices, from the kernel (kernel_reading) or from `btrfs filesystem show` and
# `btrfs device stats` (command_reading), for build_status and _unclear:
#   shown          the filesystem is in it (always from the kernel; from show, _has_filesystem)
#   used           FS bytes used, as show prints it
#   paths          the devices there, as show names them, in devid order
#   missing        how many devices it says are missing
#   counters       each error counter summed over the devices that have counters ({}: none was read)
#   no_counters    the devices kept no counters of (ENODEV, "No such device"), as device stats names them
#   failed         device stats' own lines for a query that failed otherwise, or that it was killed, its counters then
#                  not every device's (from the kernel, none: no reading)
#   counters_only  every device's counters came back, and nothing else
#   answered       none of it can be sudo's refusal: the kernel's always (it is read as root), the commands' only where
#                  both replies are btrfs's (command_reading); _unclear asks for a second read only then
#   show_said, stats_said  what the source said, for the note where the filesystem or its counters could not be read
Reading = namedtuple('Reading', 'shown used paths missing counters no_counters failed counters_only answered '
                                'show_said stats_said')
NOT_MOUNTED = Reading(False, None, [], 0, {}, [], [], False, True, 'no longer mounted, or hidden by another mount',
                      None)  # see still_mounted()

# Run as root, where a mount of the filesystem opens, a read asks the kernel what `btrfs filesystem show` and `btrfs
# device stats` print, with the calls those two commands make themselves: no btrfs process that can abort (EL7's
# btrfs-progs 4.9.1 does, in get_fs_info, while devices are added back to back). Only as root: show calls a device
# missing when its node does not open for root (the path the kernel remembers), which a user's open can't tell (EACCES
# for a node that is there and one with no disk behind it alike), so behind the per-command sudo fallback the commands
# read as before. The last scrub's state is only in btrfs-progs' own status file (mode 0600, root), so `btrfs scrub
# status` stays a command. The numbers are x86's and ARM's encoding; where they fail (another architecture), the
# commands run.
BTRFS_IOC_DEV_INFO = 0xd000941e       # _IOWR(0x94, 30, 4096 bytes): devid at 0, path at 3072
BTRFS_IOC_GET_DEV_STATS = 0xc4089434  # _IOWR(0x94, 52, 1032 bytes): devid at 0, nr_items at 8, the counters from 24
BTRFS_IOC_SPACE_INFO = 0xc0109414     # _IOWR(0x94, 20, 16 bytes): space_slots at 0, total_spaces at 8, then 24 bytes a
                                      # slot (flags, total, used)
DEVICE_COUNTERS = ('write_io_errs', 'read_io_errs', 'flush_io_errs', 'corruption_errs', 'generation_errs')  # their order

def _u64(buf, at):
    return int.from_bytes(buf[at:at + 8], sys.byteorder)

def kernel_reading(mount):
    """The Reading of the filesystem mounted at mount from the kernel, or None where it can't be asked: the mount does
    not open, what opens there is not btrfs, or a call fails other than below. BTRFS_IOC_FS_INFO gives the highest
    devid; each devid from 0 (a replace's target) to it is asked with BTRFS_IOC_DEV_INFO (ENODEV: no device there;
    devids are reused, and EL7's device count leaves a sprout's seeds out, so the loop runs to the highest, not to the
    count) and BTRFS_IOC_GET_DEV_STATS (ENODEV: no counters kept, as EL7 for a sprout's seed); the bytes used are
    BTRFS_IOC_SPACE_INFO's, summed as show sums them. A device is missing as show tells it (_device_gone). Run as
    root: read_kernel_reading asks nothing of it otherwise."""
    try:
        fd = os.open(mount, os.O_RDONLY | os.O_DIRECTORY)
    except OSError:
        return None
    try:
        info = bytearray(1024)
        fcntl.ioctl(fd, BTRFS_IOC_FS_INFO, info)
        paths, missing, counters, no_counters = [], 0, {}, []
        for devid in range(_u64(info, 0) + 1):
            device = bytearray(4096)
            device[0:8] = devid.to_bytes(8, sys.byteorder)
            try:
                fcntl.ioctl(fd, BTRFS_IOC_DEV_INFO, device)
            except OSError as e:
                if e.errno == errno.ENODEV:
                    continue
                raise
            path = bytes(device[3072:]).split(b'\0', 1)[0].decode('utf-8', 'surrogateescape')
            if _device_gone(path):
                missing += 1
            else:
                paths.append(_canonical_device(path))
            stats = bytearray(1032)
            stats[0:8] = devid.to_bytes(8, sys.byteorder)
            stats[8:16] = len(DEVICE_COUNTERS).to_bytes(8, sys.byteorder)
            try:
                fcntl.ioctl(fd, BTRFS_IOC_GET_DEV_STATS, stats)
            except OSError as e:
                if e.errno != errno.ENODEV:
                    raise
                no_counters.append(path or f"devid:{devid}")  # as device stats names a device with no path
                continue
            for n, key in enumerate(DEVICE_COUNTERS):
                counters[key] = counters.get(key, 0) + _u64(stats, 24 + 8 * n)
        used = _space_used(fd)
    except OSError:
        return None
    finally:
        os.close(fd)
    return Reading(True, _show_size(used), paths, missing, counters, no_counters, [], bool(counters) and not no_counters,
                   True, None, os.strerror(errno.ENODEV) if no_counters else None)

def read_kernel_reading(fs):
    """kernel_reading() of the first of fs's mounts that answers, or None: also None behind the per-command sudo
    fallback, where the commands read (see the comment above Reading's calls)."""
    if USE_SUDO:
        return None
    for mount in fs['mounts']:
        reading = kernel_reading(mount)
        if reading is not None:
            return reading
    return None

def _space_used(fd):
    """The bytes used of the filesystem open at fd, as `btrfs filesystem show` counts them: the used bytes of every slot
    BTRFS_IOC_SPACE_INFO gives, the global reserve's too (btrfs-progs' calc_used_bytes sums all of them; measured with
    its used bytes at 16 KiB, not 0, in 400 of 400 reads on 6.1), asked first for how many there are."""
    head = bytearray(16)
    fcntl.ioctl(fd, BTRFS_IOC_SPACE_INFO, head)
    slots = _u64(head, 8)
    spaces = bytearray(16 + 24 * slots)
    spaces[0:8] = slots.to_bytes(8, sys.byteorder)
    fcntl.ioctl(fd, BTRFS_IOC_SPACE_INFO, spaces)
    return sum(_u64(spaces, 32 + 24 * n) for n in range(slots))

def _show_size(num_bytes):
    """num_bytes as `btrfs filesystem show` prints FS bytes used (btrfs-progs' pretty_size): whole divisions by 1024,
    then the last one with two decimals. format_size divides exactly, which can differ in the last digit."""
    last, unit = num_bytes, 0
    while num_bytes >= 1024:
        last, num_bytes, unit = num_bytes, num_bytes // 1024, unit + 1
    return f"{last / 1024 if unit else last:.2f}{_SIZE_UNITS[unit]}"

def _device_gone(path):
    """Whether a device is missing as `btrfs filesystem show` tells it: the path the kernel remembers for it (none for a
    device the filesystem was mounted without) does not open."""
    if not path:
        return True
    try:
        os.close(os.open(path, os.O_RDONLY))
    except OSError:
        return True
    return False

def _canonical_device(path):
    """path as `btrfs filesystem show` names a device (btrfs-progs' canonicalize_path): symlinks resolved, and a
    device-mapper node (dm-N) by its /dev/mapper name where that is there."""
    real = os.path.realpath(path)
    name = os.path.basename(real)
    if name.startswith('dm-') and name[3:4].isdigit():
        try:
            with open(f'/sys/block/{name}/dm/name', encoding='utf-8', errors='surrogateescape') as f:
                line = f.readline()
        except OSError:
            return real
        mapper = '/dev/mapper/' + line[:-1]
        if len(line) > 1 and os.path.exists(mapper):
            return mapper
    return real

def discover_filesystems(mounts):
    """The filesystems of mounts (find_btrfs_mounts), by their first mount point: [{'device', 'uuid', 'source', 'mounts', 'hidden'}].

    Status and scrub are per filesystem, and the mounts of one (its subvolumes') share its number, whether or not they open for
    this user. mounts: its mount points, those that lead to it first; hidden: none does. uuid: the kernel's fsid, by which
    still_mounted() knows it again; None where no mount opens."""
    by_device = {}
    for mount in mounts:
        by_device.setdefault(mount.device, []).append(mount)
    leading = {mount.point for mount in mounts if not mount.hidden}
    filesystems = []
    for device, found in by_device.items():
        points = [mount.point for mount in found if not mount.hidden]
        uuid = next((info[0] for info in map(kernel_fs_info, points) if info), None)
        # A pattern may name a covered one: it means this filesystem, unless another btrfs is mounted at that very path, which it means then.
        covered = unique(mount.point for mount in found if mount.hidden and not (points and mount.point in leading))
        filesystems.append({'device': device, 'uuid': uuid, 'source': found[0].source, 'hidden': not points,
                            'mounts': points + covered})
    # Stable order for the table and the scrub queue.
    return sorted(filesystems, key=lambda fs: fs['mounts'][0])

def select_filesystems(filesystems, patterns):
    """Filesystems that any pattern selects; all if no patterns. A pattern that is a mountpoint of one, a slash at its end aside,
    selects that filesystem alone; any other, each filesystem with a mountpoint that it is found in (substring glob)."""
    if not patterns:
        return list(filesystems)
    mounts = {mount for fs in filesystems for mount in fs['mounts']}
    def selects(pattern, fs):
        path = pattern.rstrip('/') or pattern
        return path in fs['mounts'] if path in mounts else bool(fnmatch.filter(fs['mounts'], f'*{pattern}*'))
    return [fs for fs in filesystems if any(selects(pattern, fs) for pattern in patterns)]

_SHOW_UUID_RX = re.compile(r'\buuid:\s*([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12})\s*$')
_SHOW_TOTAL_RX = re.compile(r'^\s*Total devices\s+(\d+)\s+FS bytes used\s+(\S+)')
_SHOW_DEVID_RX = re.compile(r'^\s*devid\s+\d+\s+size\s+\S+\s+used\s+\S+\s+path\s+(.+?)\s*$')
# btrfs-progs 4.9.1 leaves a device whose path does not open out of the rows and ends with this line; 6.x lists it as a
# row marked MISSING.
_SHOW_SOME_MISSING = "*** Some devices missing"

def parse_show_uuid(info):
    for line in info:
        if line.startswith("Label:"):
            match = _SHOW_UUID_RX.search(line)
            if match:
                return match.group(1)
    return None

def parse_show_info(info):
    """Returns (uuid, fs_used, device_paths, missing_device_count) from `btrfs filesystem show`: device_paths lists the
    devices it shows ([] for none), and the filesystem has as many again as missing_device_count."""
    fs_used = None
    total_devices = None
    device_paths = []
    marked_missing = 0
    some_missing = False
    uuid = parse_show_uuid(info)
    for line in info:
        total_match = _SHOW_TOTAL_RX.match(line)
        devid_match = _SHOW_DEVID_RX.match(line)
        if total_match:
            total_devices, fs_used = int(total_match.group(1)), total_match.group(2)
        elif devid_match:
            path = devid_match.group(1)
            # A missing device is listed as "path  MISSING" (btrfs-progs 6.x: empty path)
            # or "path <missing disk #N> MISSING".
            if path.split()[-1] == "MISSING" or path.startswith("<missing"):
                marked_missing += 1
            else:
                device_paths.append(path)
        elif _SHOW_SOME_MISSING in line:
            some_missing = True
    missing = max(marked_missing, (total_devices or 0) - len(device_paths), int(some_missing))
    return uuid, fs_used, device_paths, missing

def _has_filesystem(show):
    """Whether a `btrfs filesystem show` reply has the filesystem in it: its uuid, its bytes used and a device, shown or
    marked missing (a row marked MISSING, or btrfs-progs 4.9.1's "*** Some devices missing" line, as a filesystem with
    every device missing has no device path). One that has not (btrfs failed, sudo refused it, btrfs-progs 4.9.1
    aborted, or a reply cut short before its rows, which "Total devices" less the rows would count as missing) tells
    nothing of the filesystem: "Could not fetch complete info" (build_status), and it may be read again
    (_show_answered)."""
    uuid, fs_used, _paths, _missing = parse_show_info(show)
    return uuid is not None and fs_used is not None and any(
        _SHOW_DEVID_RX.match(line) or _SHOW_SOME_MISSING in line for line in show)

def _show_answered(show):
    """Whether a `btrfs filesystem show` reply is btrfs's, so that asking for it again can't be refused: run as root, any
    reply; behind the per-command sudo fallback, one with the filesystem in it or of a btrfs that was killed
    (Reply.killed: EL7's btrfs-progs 4.9.1 aborts). Any other reply there is never asked again, and nothing beside it is
    (_unclear), as each refusal of sudo can count as a failed login: sudo's refusal, and btrfs's own "ERROR:" line, which
    exits 1 as a refusal does and which this rule does not tell by btrfs's texts, as statbtrfs does not control them.
    One with no filesystem in it that is btrfs's is read again once in each read (poll_filesystems: as root only for a
    filesystem no mount of which the kernel can be asked about; behind the per-command sudo fallback, always)."""
    return not USE_SUDO or _has_filesystem(show) or show.killed != 0

def format_device_path(device_path, missing):
    """The Path cell: the devices shown, then how many are missing (alone where none is shown)."""
    if not missing:
        return device_path
    return f"{device_path + ', ' if device_path else ''}{RED}{missing} missing{RESET}"

# `btrfs device stats` prints `[<device>].<counter> <count>` for each counter of each device of the filesystem, a
# missing one by its last known path or as devid:<n> (btrfs-progs 4.9.1 and 6.2). A path may hold spaces (measured on
# EL7: `[/tmp/x/dev dir/sample b].write_io_errs    0`). A device whose query failed prints no counters: an "ERROR:
# device stats ioctl failed on <device>: ..." line on stderr takes their place (4.9.1 goes on with the next device,
# 6.2 stops).
_STATS_COUNTER_RX = re.compile(r'^\s*\[(.*)\]\.(\w+)\s+(\d+)\s*$')

def parse_device_stats(stats):
    """Each counter of a `btrfs device stats` reply, summed across devices. Lines of any other shape are skipped."""
    err_dict = {}
    for line in stats:
        match = _STATS_COUNTER_RX.match(line)
        if match:
            _device, key, count = match.groups()
            err_dict[key] = err_dict.get(key, 0) + int(count)
    return err_dict

# The kernel answers a device stats query with ENODEV for a device it keeps no counters of ("not yet valid" in dmesg,
# measured: EL7 keeps none for a seed device of a sprout mounted again; 6.1 keeps them) or does not know (from the EL7
# and 6.1 source only: "device not found"). The name can be empty: a device removed as btrfs-progs 6.2 listed them
# (measured on 6.1).
_STATS_ENODEV_RX = re.compile(r'^ERROR: device stats ioctl failed on (.*): No such device\s*$')
_STATS_FAILED_RX = re.compile(r'^ERROR: device stats ioctl failed on .+')
# glibc's abort line of EL7's btrfs-progs 4.9.1 (`*** Error in `btrfs': corrupted size vs. prev_size: ...`), in a `device
# stats` or a `filesystem show` reply. It only decides which line a note quotes (_said), so a prefix test is enough;
# that btrfs was killed is Reply.killed. With a controlling terminal, EL7's glibc writes it to /dev/tty instead, unless
# LIBC_FATAL_STDERR_ is set (acquire_root sets it as root; sudo drops it).
_ABORT_RX = re.compile(r"^\*\*\* Error in `btrfs'")

def parse_stats_enodev(stats):
    """The devices whose query a `btrfs device stats` reply says failed with ENODEV, in order."""
    return [match.group(1) for match in map(_STATS_ENODEV_RX.match, stats) if match]

def parse_stats_failures(stats):
    """The lines of a `btrfs device stats` reply that say a query failed with anything but ENODEV, in order: each names
    its device and why."""
    return [line for line in stats if _STATS_FAILED_RX.match(line) and not _STATS_ENODEV_RX.match(line)]

def command_reading(show, stats):
    """The Reading of a filesystem from its `btrfs filesystem show` and `btrfs device stats` replies: behind the
    per-command sudo fallback every filesystem's, as root the one no mount of which the kernel can be asked about.
    answered: both replies are btrfs's. Behind the fallback a reply with no line of btrfs's can be sudo's refusal, and
    each refusal can count as a failed login: a show reply is btrfs's with the filesystem in it or of a btrfs that was
    killed (_show_answered), a device stats reply with a counter, its own line for a failed query or of a btrfs that was
    killed. Run as root, every reply is btrfs's. A device stats that was killed is a failed read, whatever counters it
    printed before: it may lack devices."""
    _uuid, used, paths, missing = parse_show_info(show)
    lines = [line for line in stats if line.strip()]
    failed = [_said(stats)] if stats.killed else parse_stats_failures(stats)
    answered = _show_answered(show) and (not USE_SUDO or stats.killed != 0 or any(
        _STATS_COUNTER_RX.match(line) or _STATS_FAILED_RX.match(line) for line in lines))
    counters_only = bool(lines) and not failed and all(_STATS_COUNTER_RX.match(line) for line in lines)
    return Reading(_has_filesystem(show), used, paths, missing, parse_device_stats(stats), parse_stats_enodev(stats),
                   failed, counters_only, answered, _said(show), _last_line(failed) or _said(stats))

def color_error_count(error_count):
    if int(error_count) == 0:
        return f"{GREEN}{error_count}{RESET}"
    elif int(error_count) < 10:
        return f"{YELLOW}{error_count}{RESET}"
    else:
        return f"{RED}{error_count}{RESET}"

_SCRUB_COUNT_RX = re.compile(r'^\s+(\w+):\s+(\d+)\s*$')

def summarize_scrub_errors(summary, following_lines):
    """One line for a table cell: the error types plus the non-zero counts indented below them.

    btrfs prints e.g. "Error summary:    csum=3" then "  Corrected: 0", "  Uncorrectable: 3", ...
    """
    parts = [summary]
    for line in following_lines:
        match = _SCRUB_COUNT_RX.match(line)
        if not match:
            break
        if int(match.group(2)):
            parts.append(f"{match.group(1).lower()}={match.group(2)}")
    return " ".join(parts)

# Older btrfs-progs (EL7's 4.9.1) put the scrub's state in a sentence, and print no rate:
#   scrub started at Sat Nov  7 02:56:56 2026, running for 00:00:05
#   scrub resumed at Sat Nov  7 02:57:08 2026 and finished after 00:00:26
#   scrub started at Sat Nov  7 02:56:56 2026 and was aborted after 00:00:12
#   scrub started at Sat Nov  7 02:58:27 2026, interrupted after 00:00:05, not running
#   total bytes scrubbed: 1.25MiB with 2 errors
#   error details: csum=2
#   corrected errors: 0, uncorrectable errors: 2, unverified errors: 0
_OLD_SCRUB_STATE_RX = re.compile(r'\s*scrub (?:started|resumed) at (.+?)(?:,| and(?: was)?) '
                                 r'(running|finished|aborted|interrupted) (?:for|after) (\d+):(\d\d):(\d\d)')
_OLD_SCRUB_TOTAL_RX = re.compile(r'\s*total bytes scrubbed: (\S+) with (\d+) errors')
_OLD_SCRUB_DETAILS_RX = re.compile(r'\s*error details:(.*)')
_OLD_SCRUB_COUNT_RX = re.compile(r'(\w+) errors: (\d+)')

_SCRUB_REPLY_STARTS = ("scrub status for", "UUID:")
# btrfs-progs 4.9.1 and current print these on stderr when the status file can't be opened (another reader holds
# its lock: rc 1, no status, only this line) or read (at the very end of a `-B` scrub: rc 0, and a reply that says
# nothing).
_SCRUB_READ_FAILED_RX = re.compile(r'WARNING: failed to (?:open status file|read status)\b')
# What a failed status read shows: nothing in it can be trusted.
SCRUB_UNKNOWN = {"scrub_status": "unknown", "scrub_time": "N/A", "scrub_rate": "N/A", "scrubbed_data": "N/A",
                 "error_summary": "N/A", "has_errors": False, "no_record": True}
# A scrub that stopped before covering the filesystem: cancelled (aborted) or its process killed (interrupted).
SCRUB_INCOMPLETE = ("aborted", "interrupted")

# Sizes as btrfs-progs prints them (pretty_size: two decimals, binary units), e.g. "5.87GiB", "0.00B".
_SIZE_UNITS = ("B", "KiB", "MiB", "GiB", "TiB", "PiB", "EiB")
_SIZE_RX = re.compile(r'(\d+(?:\.\d+)?)(' + '|'.join(_SIZE_UNITS) + r')')

def parse_size(text):
    """Bytes in a btrfs-progs size, or None if text is not one."""
    match = _SIZE_RX.fullmatch(text.strip())
    if not match:
        return None
    return float(match.group(1)) * 1024 ** _SIZE_UNITS.index(match.group(2))

def format_size(num_bytes):
    """num_bytes as btrfs-progs prints a size."""
    value, unit = float(num_bytes), 0
    while value >= 1024 and unit < len(_SIZE_UNITS) - 1:
        value /= 1024
        unit += 1
    return f"{value:.2f}{_SIZE_UNITS[unit]}"

def summarize_old_scrub_errors(following_lines):
    """The same cell as summarize_scrub_errors, from the lines after an old "total bytes scrubbed" line."""
    parts = []
    for line in following_lines:
        details = _OLD_SCRUB_DETAILS_RX.match(line)
        if details:
            parts += details.group(1).split()
        parts += [f"{kind}={count}" for kind, count in _OLD_SCRUB_COUNT_RX.findall(line) if int(count)]
    return " ".join(parts)

def parse_scrub_status(lines):
    # "no stats available" (never scrubbed) leaves these defaults.
    scrub_data = {
        "scrub_status": "Never",
        "scrub_time": "N/A",
        "scrub_rate": "N/A",
        "scrubbed_data": "N/A",
        "error_summary": "N/A",
        "has_errors": False,
        "no_record": False,  # the reply can't tell a scrub in its first seconds from no scrub at all
    }
    old_seconds = 0  # the old format's duration, for the rate it doesn't print
    for index, line in enumerate(lines):
        old_state = _OLD_SCRUB_STATE_RX.match(line)
        old_total = _OLD_SCRUB_TOTAL_RX.match(line)
        if old_state:
            scrub_data["scrub_time"], scrub_data["scrub_status"], hours, minutes, seconds = old_state.groups()
            old_seconds = int(hours) * 3600 + int(minutes) * 60 + int(seconds)
        elif old_total:
            # With "no stats available" this line is all zeros and says nothing.
            if scrub_data["scrub_status"] == "Never":
                scrub_data["no_record"] = True
            else:
                scrub_data["scrubbed_data"] = old_total.group(1)
                scrubbed = parse_size(old_total.group(1))
                # Under a second there is no rate to tell; modern btrfs-progs show 0.00B/s there.
                if scrubbed is not None and old_seconds:
                    scrub_data["scrub_rate"] = format_size(scrubbed / old_seconds) + "/s"
                if int(old_total.group(2)):
                    summary = summarize_old_scrub_errors(lines[index + 1:])
                    scrub_data["error_summary"] = f"{RED}{summary}{RESET}"
                    scrub_data["has_errors"] = True
                else:
                    scrub_data["error_summary"] = f"{GREEN}OK{RESET}"
        elif "Status:" in line:
            scrub_data["scrub_status"] = line.split(":", 1)[1].strip()
        elif "Time left:" in line and scrub_data["scrub_status"] == "Never":
            # Until a scrub writes its first progress record, btrfs prints "no stats available" and no
            # Status: line, but "Time left:" only appears while a scrub is running.
            scrub_data["scrub_status"] = "running"
        elif "Scrub started:" in line or "Scrub resumed:" in line:
            scrub_data["scrub_time"] = line.split(":", 1)[1].strip()
        elif "Rate:" in line:
            scrub_data["scrub_rate"] = line.split(":", 1)[1].strip()
        elif "Total to scrub:" in line and scrub_data.get("scrub_status") == "finished":
            # The filesystem's used bytes: btrfs-progs print the line for a scrub that stopped part way, and for none, too.
            scrub_data["scrubbed_data"] = line.split(":", 1)[1].strip()
        elif "Bytes scrubbed:" in line and scrub_data.get("scrub_status") == "running":
            scrub_data["scrubbed_data"] = line.split(":", 1)[1].strip()
        elif "Error summary:" in line:
            summary = line.split(":", 1)[1].strip()
            if "no errors found" in summary.lower():
                scrub_data["error_summary"] = f"{GREEN}OK{RESET}"
            else:
                scrub_data["error_summary"] = f"{RED}{summarize_scrub_errors(summary, lines[index + 1:])}{RESET}"
                scrub_data["has_errors"] = True

    if scrub_data["scrub_status"] == "Never" and any("no stats available" in line for line in lines):
        # Current btrfs-progs print "Rate: 0.00B/s" and "no errors found" with "no stats available": of no scrub.
        scrub_data.update(scrub_rate="N/A", error_summary="N/A")
    # A reader that lost the status file's lock to another reader gets no status, only btrfs's WARNING line (rc 1), and
    # one whose read failed part way gets a reply that reads like a filesystem never scrubbed: neither tells anything.
    if (any(_SCRUB_READ_FAILED_RX.match(line) for line in lines)
            or scrub_data["scrub_status"] == "Never" and not any(line.startswith(_SCRUB_REPLY_STARTS) for line in lines)):
        scrub_data.update(SCRUB_UNKNOWN)
    scrub_data["incomplete"] = scrub_data["scrub_status"] in SCRUB_INCOMPLETE
    if scrub_data["incomplete"] and not scrub_data["has_errors"]:
        # No errors in what it covered, but it did not cover everything: not OK.
        scrub_data["error_summary"] = f"{YELLOW}incomplete{RESET}"
    return scrub_data

def parse_scrub_time_to_epoch(scrub_time):
    # btrfs commonly prints values like: "Thu May  2 09:56:55 2024"
    time_formats = [
        "%a %b %d %H:%M:%S %Y",
        "%a %b %d %H:%M:%S %Y %Z",
        "%Y-%m-%d %H:%M:%S"
    ]
    for time_format in time_formats:
        try:
            return datetime.strptime(scrub_time, time_format).timestamp()
        except ValueError:
            continue
    return None

def check_skipped(skipped):
    """-d skips the scrub of a recently scrubbed filesystem, never the check: a Status (rows, notes, verdicts) of
    those of skipped with a problem or a failure (device errors, errors the last scrub found, forced read-only,
    an unreadable status or device stats), or None. A healthy one stays out of the table, as -d documents."""
    if not skipped:
        return None
    # Each is read again as a one-shot read is (reread_unclear), or a lock collision with another reader would
    # fail a filesystem that is fine.
    statuses = [reread_unclear([polled[0]], build_status([polled])) for polled in poll_filesystems(skipped)]
    unhealthy = [status for status in statuses if status.problems or status.failures]
    if not unhealthy:
        return None
    return Status([row for st in unhealthy for row in st.rows], [],
                  unique([m for st in unhealthy for m in st.problems]),
                  unique([m for st in unhealthy for m in st.failures]),
                  unique([note for st in unhealthy for note in st.notes]),
                  {mount: scrub for st in unhealthy for mount, scrub in st.scrubs.items()})

def recheck_skipped(skipped_filesystems, before):
    """check_skipped() again, at the end of a run that may have lasted hours: (status, changed from before)."""
    now = check_skipped(skipped_filesystems)
    unchanged = (now is None and before is None) or (
        now is not None and before is not None and (now.rows, now.notes) == (before.rows, before.notes))
    return now, not unchanged

def read_scrubs(filesystems):
    """parse_scrub_status() of each filesystem's scrub record, as btrfs tells it of its first mount. A record that btrfs says
    it could not read, or `interrupted`, is read again, as reread_unclear() does: -d and -s's first look decide on this one
    read. Any other reply that tells nothing can be sudo's refusal, which is not asked for again (as in _unclear)."""
    def read(some):
        return execute_commands([["btrfs", "scrub", "status", fs['mounts'][0]] for fs in some])
    replies = read(filesystems)
    for _ in range(REREAD_COUNT):
        again = [i for i, reply in enumerate(replies) if any(map(_SCRUB_READ_FAILED_RX.match, reply))
                 or parse_scrub_status(reply)["scrub_status"] == "interrupted"]
        if not again:
            break
        time.sleep(REREAD_SECONDS)
        for i, reply in zip(again, read([filesystems[i] for i in again])):
            replies[i] = reply
    return [parse_scrub_status(reply) for reply in replies]

def filter_recently_scrubbed(filesystems, exclude_recent_days):
    """Split filesystems into (kept, skipped): skipped finished a scrub within exclude_recent_days."""
    if exclude_recent_days <= 0:
        return filesystems, []

    now = time.time()
    cutoff_seconds = exclude_recent_days * 24 * 3600
    kept = []
    skipped = []

    for fs, scrub_data in zip(filesystems, read_scrubs(filesystems)):
        scrub_status = scrub_data.get("scrub_status", "").strip().lower()
        scrub_time_epoch = parse_scrub_time_to_epoch(scrub_data["scrub_time"])

        if scrub_status != "finished" or scrub_time_epoch is None:
            kept.append(fs)
            continue

        # One dated in the future ran while the clock was wrong: it says nothing. (Not one of up to a day: sudo's btrfs writes the
        # time of the system's zone, and this process can have another.)
        if -24 * 3600 < now - scrub_time_epoch < cutoff_seconds:
            skipped.append(fs)
        else:
            kept.append(fs)

    return kept, skipped

def poll_filesystems(filesystems):
    """poll_once(), with each filesystem whose reading says a device is missing, has no filesystem in it (a `btrfs
    filesystem show` reply), or not every device's counters only, or whose kernel count (kernel_devices()) says a
    device is not open, polled again once (one batch for all of them), and the second reading kept (see _unclear).
    While a device is added, removed or replaced, the kernel and btrfs's own commands answer for a moment as if a
    device were gone: the kernel lists a device it has not opened yet, `filesystem show` marks one MISSING, `device
    stats` answers "No such device" (btrfs-progs 6 then stops), btrfs-progs 4.9.1 aborts (in `device stats` and in
    `filesystem show`, under back-to-back device adds on EL7). Each moment is inside one
    run of the command, so the next run is mostly past it: asked again at once, 624 of 624 "No such device" replies were
    whole on kernel 6.1, and 154 of 167 `filesystem show` aborts of btrfs-progs 4.9.1 on EL7 (as root; the other 13
    aborted again, and are counted); a reading from the kernel needed it in 5 of 25,538 runs on EL7 and 5 of 9,740 on
    6.1 (the 0.53 design check's loops). EL7's count (kernel_devices(), not flagged) has a device before its list does:
    there the second reading waits KERNEL_SETTLE_SECONDS first. A state that stays reads the same twice (an EL7
    sprout's seed keeps no counters for good: each of its reads is two); a healthy filesystem is read once."""
    polled = poll_once(filesystems)
    again = [i for i, entry in enumerate(polled) if _unclear(entry)]
    if again:
        if any(_kernel_counts_more(polled[i]) for i in again):
            time.sleep(KERNEL_SETTLE_SECONDS)
        for i, entry in zip(again, poll_once([polled[i][0] for i in again])):
            polled[i] = entry
    return polled

# Measured on EL7 through `btrfs replace start`, 40 to 100 starts per setup: the kernel's count stays above its list
# for a median of 1.2 ms, at most 7.3 ms idle and 85 ms under write load, 150 ms with 10 ms of delay on every write, and
# 218 ms with three statbtrfs loops beside it on 2 CPUs. 0.5 s is over twice the longest.
KERNEL_SETTLE_SECONDS = 0.5

def _unclear(entry):
    """Whether a poll_once() entry may be read again: its reading says a device is missing (or the kernel's count does),
    has no filesystem in it, or not every device's counters only; and the reading is not one sudo may have refused
    (Reading.answered: a kernel reading always, as it is read as root; a command reading where both replies are
    btrfs's). Behind the per-command sudo fallback a reply with no line of btrfs's can be sudo's refusal, and each
    refusal can count as a failed login, as a second read runs every command again: with such a reply nothing is asked
    again, whatever the other reply or the kernel says. Run as root, every reply is btrfs's, and a reading from the
    kernel needs no command."""
    reading, kernel = entry.reading, entry.kernel
    return bool(reading.answered and (
        not reading.shown or reading.missing or (kernel is not None and kernel[0]) or not reading.counters_only))

def _kernel_counts_more(entry):
    """Whether EL7's count (num_devices less its list; not where the kernel has devinfo/) has more devices missing than
    the reading."""
    kernel = entry.kernel
    return kernel is not None and not kernel[2] and kernel[0] > entry.reading.missing

Polled = namedtuple('Polled', 'fs mounted reading scrub forced kernel')

def poll_once(filesystems):
    """A Polled for every filesystem. mounted: fs as still_mounted() finds it now. reading: a Reading from the kernel where
    statbtrfs runs as root and a mount of the filesystem answers (read_kernel_reading: no btrfs command for it), else
    from `btrfs filesystem show` and `btrfs device stats` of its first mount (command_reading). scrub: the reply of `btrfs
    scrub status`, which runs for every filesystem; the commands run in one parallel batch. forced: whether btrfs forced it
    read-only after an error (UNTOLD: it looks so in mountinfo and the check could not confirm it). kernel:
    read_kernel_devices(). Nothing is asked of a mount point that no longer holds the filesystem, and with none left the
    reading is NOT_MOUNTED."""
    mounts = find_btrfs_mounts()
    asked = [still_mounted(fs, mounts) for fs in filesystems]
    readings = [read_kernel_reading(fs) if fs['mounts'] else NOT_MOUNTED for fs in asked]
    commands = []
    for fs, reading in zip(asked, readings):
        if reading is NOT_MOUNTED:
            continue
        mount = fs['mounts'][0]
        if reading is None:
            commands += [["btrfs", "filesystem", "show", mount], ["btrfs", "device", "stats", mount]]
        commands.append(["btrfs", "scrub", "status", mount])
    outputs = iter(execute_commands(commands))
    polled = []
    for fs, mounted, reading in zip(filesystems, asked, readings):
        if reading is NOT_MOUNTED:
            polled.append(Polled(fs, mounted, reading, [], False, None))
            continue
        if reading is None:
            reading = command_reading(next(outputs), next(outputs))
        polled.append(Polled(fs, mounted, reading, next(outputs), forced_state(mounted), read_kernel_devices(mounted)))
    return polled

TABLE_HEADER = ["Mount", "Path", "FS Used", "w_err", "r_err", "f_err", "bit_rot", "gen_err",
                "scrub_status", "scrub_time", "scrub_rate", "scrubbed_data", "error_summary"]

def status_table(rows):
    """The table of Status.rows, cut to the width of the terminal it goes to, or where a program that shows it on one says so by
    COLUMNS (watch), and whole in a pipe or a file (multiCMD would take stdin's width there: `statbtrfs | grep` in a narrow
    terminal then missed what was cut)."""
    return multiCMD.pretty_format_table([[one_line(str(cell)) for cell in row] for row in rows], header=TABLE_HEADER,
                                        full=not (sys.stdout.isatty() or os.environ.get('COLUMNS')))

Status = namedtuple('Status', 'rows running problems failures notes scrubs')

def _last_line(reply):
    """The last line of a command's reply that is not blank, stripped, or None. A reply is stdout then stderr, so
    that is what sudo or btrfs said last: on a failure, why."""
    return next((line.strip() for line in reversed(reply) if line.strip()), None)

def _said(reply):
    """The reason of a reply that could not be read, or None for an empty reply: its last line, but where btrfs was
    killed, that (its last line is then whatever it printed before), or glibc's abort line of EL7's btrfs-progs 4.9.1
    ("*** Error in `btrfs': ...", the first of them) where the reply has it."""
    return (next((line.strip() for line in reply if _ABORT_RX.match(line)), None)
            or (f"btrfs was killed by signal {reply.killed}" if reply.killed else _last_line(reply)))

def _because(said):
    """': <said>' for a note about what could not be read, or '' where nothing was said."""
    return f": {said.rstrip('.')}" if said else ""

def build_status(polled):
    """Status of poll_filesystems() output: table rows, running filesystems, the filesystems (by first mountpoint) with
    problems (device errors, scrub errors, missing devices, forced read-only) and those with failures (unreadable,
    a scrub status or device stats, of every device, that could not be read, a scrub that did not complete, a forced
    read-only state that could not be told), notes to show with the table, and the parsed scrub status per first
    mountpoint. A list of problems or failures is true when it holds one.
    A device is missing as the reading (a Reading: the kernel's, or `btrfs filesystem show`'s) or the kernel's count
    (polled's last element, read_kernel_devices()) says, whichever says more. A device kept no counters of (ENODEV,
    "No such device") has none to show: a note, not a failed read; a device stats query that failed otherwise is a
    failed read. When no device has counters, no counter was read at all: a failed read, exit 2 (a row of N/A and what
    was said as the reason), as in 0.46; but a missing device is a problem too, and exit_code puts a problem before a
    failure: exit 1, with its row."""
    rows, running, notes = [], [], []
    scrubs = {}
    problems, failures = [], []
    untold = []     # filesystems that look forced read-only, which the check could not confirm
    for fs, mounted, reading, scrub_output, forced, kernel in polled:
        missing = reading.missing
        mounts = ', '.join(fs['mounts'])
        first = fs['mounts'][0]
        # Whether it was forced read-only does not depend on the reading: apply it to every filesystem.
        if forced is True:
            problems.append(first)
            notes.append(f"{RED}{mounts}: read-only, and takes no writes: btrfs forced it so after an error (\"forced "
                         f"readonly\" in `dmesg`). Once the cause is fixed, unmount and mount it again, or reboot: "
                         f"btrfs refuses a remount read-write after an error.{RESET}")
        elif forced == UNTOLD:
            untold.append(mounts)
            failures.append(first)
        if not reading.shown:
            # sudo asks for a password before it says that it finds no btrfs ("sudo: a password is required")
            no_btrfs = " (no btrfs on PATH or in /usr/sbin: install btrfs-progs)" if USE_SUDO and btrfs_not_found() else ""
            notes.append(f"{RED}Could not fetch complete info for {mounts}{_because(reading.show_said)}{no_btrfs}. "
                         f"Skipping...{RESET}")
            failures.append(first)
            continue
        err_dict = reading.counters
        if kernel is not None and kernel[0] > missing:
            missing, opened = kernel[0], kernel[1]
            notes.append(f"{RED}{mounts}: btrfs does not have {missing} of its devices open (open: "
                         f"{', '.join(opened)}).{RESET}")
        elif missing:
            # "N missing" stands at the end of the Path cell, which the table cuts before any other
            notes.append(f"{RED}{mounts}: {missing} of its devices missing.{RESET}")
        # A device btrfs keeps no counters of, or does not know (ENODEV), is N/A, not a failed read. A missing device is
        # counted by `missing`, not by its stats.
        if reading.no_counters:
            notes.append(f"{mounts}: error counters N/A for {', '.join(reading.no_counters)} "
                         f"(btrfs answered \"No such device\").")
        scrub_data = parse_scrub_status(scrub_output)
        if not err_dict or reading.failed:
            # btrfs keeps counters per device, so a reading with none (sudo refused `device stats`, or btrfs failed)
            # says nothing about errors: not "0 errors". A query btrfs says failed otherwise has its own line, naming
            # the device (the counters shown are the others'): that line is the reason, not the reply's last line,
            # which can be a counter or an N/A one.
            notes.append(f"{YELLOW}Could not read the device stats of {mounts}{_because(reading.stats_said)}.{RESET}")
            failures.append(first)
        scrubs[first] = scrub_data
        if scrub_data["scrub_status"] == "running":
            running.append(fs)
        if missing or any(err_dict.values()) or scrub_data["has_errors"]:
            problems.append(first)
        if scrub_data["scrub_status"] == "unknown":
            notes.append(f"{YELLOW}Could not read the scrub status of {mounts}{_because(_said(scrub_output))}.{RESET}")
            failures.append(first)
        elif scrub_data["incomplete"]:
            notes.append(f"{YELLOW}The last scrub of {mounts} did not complete: continue it with "
                         f"`{' '.join(scrub_command('resume', scrub_mount(mounted)))}`.{RESET}")
            failures.append(first)
        rows.append([
            f"{RED}forced read-only{RESET}: {mounts}" if forced is True else mounts,
            format_device_path(', '.join(reading.paths), missing),
            reading.used,
            *[color_error_count(err_dict.get(key, 0)) if err_dict else "N/A" for key in DEVICE_COUNTERS],
            scrub_data["scrub_status"],
            scrub_data["scrub_time"],
            scrub_data["scrub_rate"],
            scrub_data["scrubbed_data"],
            scrub_data["error_summary"]
        ])
    if untold:
        notes.append(f"{YELLOW}{'; '.join(untold)}: read-only, though mounted read-write, and btrfs could not be "
                     f"asked whether it was forced read-only after an error (check `dmesg`).{RESET}")
    return Status(rows, running, unique(problems), unique(failures), notes, scrubs)

def unique(items):
    """items without repeats, in order."""
    seen = set()
    return [item for item in items if not (item in seen or seen.add(item))]

def merge_status(status, extra):
    """status with the rows, notes and verdicts of extra (a Status or None) added."""
    if extra is None:
        return status
    return Status(status.rows + extra.rows, status.running, unique(status.problems + extra.problems),
                  unique(status.failures + extra.failures), unique(status.notes + extra.notes), status.scrubs)

def exit_code(problems, failures):
    # A health problem matters more than a filesystem we couldn't read.
    if problems:
        return EXIT_PROBLEMS
    return EXIT_FAILURE if failures else EXIT_OK

def run_detached(command):
    """Run command in a process group of its own; return (returncode, output) as soon as it exits.

    `btrfs scrub start` forks the scrub into a background process that keeps our stdout open, cancels the scrub on
    SIGINT and dies of SIGHUP, after which the scrub runs on unrecorded (measured on EL7: its status kept reading "no
    stats available"). So the output goes to a file (reading a pipe to EOF would wait for the whole scrub), and the
    group of its own keeps the terminal's Ctrl-C away from it. Run as root, or with no terminal, it also gets a
    session of its own, away from the terminal's hangup. Through sudo on a terminal it stays in the terminal's session
    instead, where sudo finds the password it remembers per terminal (asked by acquire_root's `sudo -l`), and it runs
    as `sudo -n`, as every command there: a hangup signals the session's leader and the terminal's foreground group,
    which it is not in."""
    in_terminal_session = USE_SUDO and _has_terminal()
    command = _as_root(command)
    if not in_terminal_session:
        group = {'start_new_session': True}
    elif sys.version_info >= (3, 11):
        group = {'process_group': 0}
    else:
        # Python 3.6 to 3.10 have no process_group: the child calls setpgrp before exec. preexec_fn is unsafe where
        # other threads run, and none does while -s starts a scrub.
        group = {'preexec_fn': os.setpgrp}
    try:
        output = tempfile.TemporaryFile()
    except OSError:
        # no folder to write it to (a full or read-only root, no tmpfs on /tmp): the command runs, and what it says is lost
        output = open(os.devnull, 'w+b')
    with output:
        try:
            returncode = subprocess.call(command, stdin=subprocess.DEVNULL, stdout=output,
                                         stderr=subprocess.STDOUT, **group)
        except OSError as e:
            return 127, str(e)
        output.seek(0)
        return returncode, output.read().decode('utf-8', 'replace').strip()

def is_read_only(mount):
    """Whether mount is mounted read-only. There btrfs aborts a read-write scrub at once, start and resume alike
    (the status file keeps no -r for a resume to reuse): only `-r` scrubs it. A mount that can't be asked is
    left to btrfs, which reports it."""
    try:
        return bool(os.statvfs(mount).f_flag & os.ST_RDONLY)
    except OSError:
        return False

def scrub_mount(mounted):
    """The mount of filesystem mounted (still_mounted) to run scrub start|resume through: the first that is not read-only, as a
    read-only scrub repairs nothing, and the first of all (so `-r`) only when every mount is read-only. The first
    mount stays the filesystem's identity for status, holds and the summary."""
    return next((mount for mount in mounted['mounts'] if not is_read_only(mount)), mounted['mounts'][0])

def scrub_command(verb, mount):
    """`btrfs scrub start|resume`, read-only (-r) on a read-only mount, where nothing could be repaired anyway."""
    return ['btrfs', 'scrub', verb] + (['-r'] if is_read_only(mount) else []) + [mount]

def start_scrub(mount):
    """Start a background scrub: ('started' | 'running' | 'failed', message).

    'running' means a scrub was already running on the filesystem (started elsewhere)."""
    returncode, output = run_detached(scrub_command('start', mount))
    if returncode == 0:
        return 'started', output
    if 'already running' in output.lower():
        return 'running', output
    return 'failed', output.splitlines()[0] if output else f'exit code {returncode}'

def _run_scrub_cancel(mount):
    """(exit code, reply lines) of `btrfs scrub cancel`: the exit code is what execute_command() does not return."""
    task = multiCMD.run_command(_as_root(['btrfs', 'scrub', 'cancel', mount]),quiet=True,return_object=True)
    return task.returncode, task.stdout + task.stderr

def cancel_scrub(mount):
    """None once btrfs cancelled the scrub, else the last line of its reply (btrfs's or sudo's words, or multiCMD's
    error when either could not be run), or its exit code."""
    returncode, reply = _run_scrub_cancel(mount)
    if returncode == 0:
        return None
    return _last_line(reply) or f'exit code {returncode}'

def describe_scrub(scrub_data):
    if scrub_data is None:
        return "status unknown"
    if scrub_data["error_summary"] == "N/A":
        return scrub_data["scrub_status"]
    return f"{scrub_data['scrub_status']}, {scrub_data['error_summary']}"

# Some readings don't show that no scrub is running: a reply with no record (old btrfs-progs say "no stats
# available" for about the first 5 s of a scrub; a reader can lose the status file's lock to another), and
# `interrupted`, which btrfs also prints for a moment as a scrub ends. They count only once they have held this long.
SCRUB_HOLD_SECONDS = 10

# A one-shot read can land on a reading that tells nothing: `unknown` (another reader holds btrfs scrub status's
# lock on the status file, flock LOCK_EX|LOCK_NB, so the loser gets no status, only btrfs's WARNING line) or
# `interrupted` (printed for about a millisecond as a scrub ends). Both measured on EL7 (btrfs-progs 4.9.1): a
# collision in 3.7-4% of pairs of statbtrfs runs started together, a lone `interrupted` once in ~20,000 reads. Both last
# about 1 ms, so the next read is clean; three reads cap the cost of a real failure (an unreadable status, a scrub that
# stays interrupted) at 1.5 s for each place that reads once.
REREAD_COUNT = 3
REREAD_SECONDS = 0.5
UNCLEAR_READINGS = ("unknown", "interrupted")

def reread_unclear(filesystems, status, unclear=UNCLEAR_READINGS):
    """status, read again while any scrub reading is one of unclear (up to REREAD_COUNT times)."""
    for _ in range(REREAD_COUNT):
        if not any(scrub["scrub_status"] in unclear for scrub in status.scrubs.values()):
            break
        time.sleep(REREAD_SECONDS)
        status = build_status(poll_filesystems(filesystems))
    return status

def held_scrubs(mounts, status, since, seen_running):
    """Those of mounts to treat as running: their reading is one of the above and has not held long enough.

    since is this run's memory of when each reading began. seen_running are the mounts this run knows had a
    scrub, as `interrupted` on any other is left from long ago."""
    now = time.monotonic()
    held = set()
    for mount in mounts:
        scrub_data = status.scrubs.get(mount)
        if (scrub_data is not None and not scrub_data["no_record"]
                and not (scrub_data["scrub_status"] == "interrupted" and mount in seen_running)):
            since.pop(mount, None)
        elif now - since.setdefault(mount, now) < SCRUB_HOLD_SECONDS:
            held.add(mount)
    return held

def scrub_filesystems(filesystems, args, screen, skipped=None, skipped_filesystems=()):
    """-s: start scrubs in mountpoint order, keeping at most -m running, until every filesystem
    has been scrubbed. Prints a per-filesystem summary and returns the exit code."""
    max_running = args.max_scrub_count if args.max_scrub_count >= 1 else os.cpu_count()
    queue = list(filesystems)
    started = []      # mounts this run started, or is starting
    adopted = []      # mounts that were already running when we tried
    failed = {}       # mount -> why the start failed
    via = {}          # mount -> the mount of that filesystem its scrub was started through, for scrub_interrupted()
    unconfirmed = set()  # started since the last poll, not seen running yet
    running = set()
    since = {}        # for held_scrubs()
    last_start = None
    status = None
    # The record each filesystem has before: it stays the last one where btrfs can't write another (/var/lib/btrfs full or
    # read-only: btrfs warns, scrubs, and exits 0).
    before = {fs['mounts'][0]: scrub for fs, scrub in zip(filesystems, read_scrubs(filesystems))}

    def start_next():
        nonlocal last_start
        while queue:
            fs = queue.pop(0)
            mount = fs['mounts'][0]
            # Both asked at the start, as they can happen while the run waits. Forced read-only after an error, it would
            # scrub read-only and could end "finished, OK": the error comes first.
            mounted = still_mounted(fs, find_btrfs_mounts())
            if not mounted['mounts']:
                state, message = 'failed', NOT_MOUNTED.show_said
            elif forced_state(mounted) is True:
                state, message = 'failed', "forced read-only after an error; not started by this run"
            else:
                via[mount] = scrub_mount(mounted)
                # Listed before the start: the command has a session or group of its own, so a Ctrl-C while it runs leaves
                # the scrub going. One that the last reading had running is somebody else's, not this run's to cancel.
                last = (status.scrubs if status else before).get(mount, SCRUB_UNKNOWN)
                listed = adopted if last["scrub_status"] == "running" else started
                listed.append(mount)
                unconfirmed.add(mount)
                state, message = start_scrub(via[mount])
                listed.remove(mount)
                unconfirmed.discard(mount)
            if state == 'failed':
                failed[mount] = message
                screen.event(f"{RED}Could not start scrub on {mount}: {message}{RESET}")
                continue
            if state == 'started':
                started.append(mount)
                unconfirmed.add(mount)
                kind = "read-only scrub (repairs nothing)" if is_read_only(via[mount]) else "scrub"
                through = f" (through {via[mount]})" if via[mount] != mount else ""
                screen.event(f"{YELLOW}Started {kind} on {mount}{through}{RESET}")
            else:
                adopted.append(mount)
                screen.event(f"{YELLOW}Scrub already running on {mount}; counting it as running{RESET}")
            last_start = time.monotonic()
            return

    try:
        for _ in range(min(max_running, len(queue))):
            start_next()
        time.sleep(args.interval)
        while True:
            kept = build_status(poll_filesystems(filesystems))
            status = merge_status(kept, skipped)
            ours = started + adopted
            running = {fs['mounts'][0] for fs in status.running} | held_scrubs(ours, status, since, ours)
            unconfirmed.clear()
            screen.show_status(status)
            # A scrub just started may not show as running yet: wait out the lockout before trusting the count.
            locked = last_start is not None and time.monotonic() - last_start <= args.scrub_command_lockout
            if queue and len(running) < max_running and not locked:
                start_next()
            elif not queue and not running and not locked:
                break
            time.sleep(args.interval)
    except KeyboardInterrupt:
        return scrub_interrupted(started, adopted, running | unconfirmed, queue, via)

    # The filesystems -d skipped are checked again: the run may have lasted hours.
    skipped, changed = recheck_skipped(skipped_filesystems, skipped)
    if changed:
        status = merge_status(kept, skipped)
        screen.show_status(status)
    mounts = [fs['mounts'][0] for fs in filesystems]
    unrecorded = [m for m in started if m in status.scrubs and (
        status.scrubs[m]["scrub_status"] == "Never" or status.scrubs[m]["scrub_time"] == before[m]["scrub_time"] != "N/A")]
    incomplete = [m for m in mounts if m not in failed and m not in unrecorded
                  and status.scrubs.get(m, SCRUB_UNKNOWN)["scrub_status"] in SCRUB_INCOMPLETE + ("unknown",)]
    # Filesystems -d skipped that have a problem or could not be checked (their rows and notes are in skipped): they
    # set the exit code too.
    attention = [] if skipped is None else [fs['mounts'][0] for fs in skipped_filesystems
                                            if fs['mounts'][0] in skipped.problems + skipped.failures]
    code = exit_code(status.problems, status.failures or failed or unrecorded)
    if code or failed or incomplete or attention:  # never a green line over a failing exit code
        counts = [f"{len(failed)} could not be started"] if failed else []
        counts += [f"{len(unrecorded)} left no record"] if unrecorded else []
        counts += [f"{len(incomplete)} did not complete or could not be read"] if incomplete else []
        counts += [f"{len(attention)} skipped by -d {'needs' if len(attention) == 1 else 'need'} attention"] if attention else []
        counts = counts or (["problems found: see the table and notes above"] if code == EXIT_PROBLEMS
                            else ["some checks could not be made: see the notes above"])
        print(f"{RED}Scrubs ended; {', '.join(counts)}.{RESET}")
    else:
        print(f"{GREEN}All scrubs finished.{RESET}")
    for fs in filesystems:
        mount = fs['mounts'][0]
        if mount in failed:
            print(one_line(f"  {mount}: {RED}failed to start: {failed[mount]}{RESET}"))
        elif mount in unrecorded:
            print(one_line(f"  {mount}: {YELLOW}btrfs kept no record of this scrub, so whether it finished and what it found is "
                           f"not known (is /var/lib/btrfs full or read-only?){RESET}"))
        else:
            prefix = "was already running; " if mount in adopted else ""
            print(one_line(f"  {mount}: {prefix}{describe_scrub(status.scrubs.get(mount))}"))
    for mount in attention:
        if mount in skipped.problems:
            print(one_line(f"  {mount}: {RED}skipped by -d, but it has a problem: see the table above{RESET}"))
        else:
            print(one_line(f"  {mount}: {YELLOW}skipped by -d, but it could not be checked: see the notes above{RESET}"))
    return code

def watch_filesystems(filesystems, args, screen, skipped=None, skipped_filesystems=()):
    """-w: refresh the table until no scrub is running; never starts one. Returns the exit code."""
    mounts = [fs['mounts'][0] for fs in filesystems]
    seen_running = set()
    since = {}
    try:
        kept = reread_unclear(filesystems, build_status(poll_filesystems(filesystems)), ("interrupted",))
        status = merge_status(kept, skipped)
        while True:
            seen_running.update(fs['mounts'][0] for fs in status.running)
            held = held_scrubs(mounts, status, since, seen_running)
            screen.show_status(status)
            if not status.running and not held:
                # The filesystems -d skipped are checked again: the run may have lasted hours.
                skipped, changed = recheck_skipped(skipped_filesystems, skipped)
                if changed:
                    status = merge_status(kept, skipped)
                    screen.show_status(status)
                return exit_code(status.problems, status.failures)
            time.sleep(args.interval)
            kept = build_status(poll_filesystems(filesystems))
            status = merge_status(kept, skipped)
    except KeyboardInterrupt:
        print()
        return EXIT_INTERRUPTED

def scrub_interrupted(started, adopted, running, queue, via):
    """Ctrl-C during -s. Scrubs keep running (each runs in a process group of its own: see run_detached) unless the
    user, asked on a terminal, cancels the ones this run started. via maps a mount to the mount of its filesystem
    the scrub was started through (the resume advice names that one)."""
    ours = [mount for mount in started if mount in running]
    elsewhere = [mount for mount in adopted if mount in running]
    print()
    print(f"{YELLOW}Interrupted.{RESET}")
    if ours:
        print(one_line(f"Still running (started by this run): {', '.join(ours)}"))
    if elsewhere:
        print(one_line(f"Still running (started elsewhere): {', '.join(elsewhere)}"))
    if queue:
        print(one_line(f"Never started: {', '.join(fs['mounts'][0] for fs in queue)}"))
    if ours and _stdin_is_terminal() and sys.stdout.isatty():
        noun = "scrub" if len(ours) == 1 else "scrubs"
        try:
            answer = input(f"Cancel {len(ours)} running {noun} started by this run? [y/N] ")
        except (EOFError, KeyboardInterrupt):
            print()
            answer = ""
        if answer.strip().lower() in ("y", "yes"):
            for mount in ours:
                failed = cancel_scrub(via[mount])  # the scrub holds it: the first mount may be gone by now
                if failed:
                    print(one_line(f"{RED}Could not cancel the scrub on {mount}: {failed.rstrip('.')}.{RESET} "
                          f"See where it stands with `btrfs scrub status {via[mount]}`."))
                else:
                    print(one_line(f"Cancelled scrub on {mount}: it keeps its progress, continue it with "
                          f"`{' '.join(scrub_command('resume', via[mount]))}`."))
            return EXIT_INTERRUPTED
    if ours or elsewhere:
        print("Scrubs keep running in the background. Stop one with `btrfs scrub cancel <mount>`; "
              "continue a cancelled one with `btrfs scrub resume <mount>` (`-r` on a read-only mount).")
    return EXIT_INTERRUPTED


def build_parser():
    parser = argparse.ArgumentParser(
        description="Check Btrfs filesystem status.",
        epilog="Exit status: 0 healthy; 1 problems found (device errors, scrub errors, missing devices, or a "
               "filesystem forced read-only after an error); "
               "2 the check failed (no btrfs mount, a pattern that matches none, a btrfs that another mount hides, an "
               "unreadable filesystem, a scrub status or device stats that could not be read, a scrub that did not "
               "complete or left no record, an unreadable /proc/self/mountinfo, a filesystem that could not be asked "
               "whether it was forced read-only, output that could not be written, no root); 130 interrupted; "
               "141 the reader of stdout went away (| head).")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("-s", "--scrub", help="Issue scrub to all pools", action="store_true")
    mode.add_argument("-w", "--watch", action="store_true",
                      help="Refresh every -i seconds while any scrub is running, then exit (never starts scrubs)")
    parser.add_argument("-i", "--interval", help="Interval for status check in seconds", default=2, type=int)
    parser.add_argument("-m", "--max-scrub-count", dest="max_scrub_count", default=32, type=int,
                        help="Maximum number of scrubs running at the same time (0: one per CPU)")
    parser.add_argument(
        "-d",
        "--exclude-recent-scrubbed-days",
        help="Leave out of the scrub, and of the table when healthy, mounts scrubbed within this many days; "
             "they are still checked, and a problem in one is shown and counts in the exit code",
        default=0,
        type=int
    )
    parser.add_argument("--scrub-command-lockout", dest="scrub_command_lockout", default=10, type=int,
                        help="Seconds to wait after starting a scrub before starting another")
    # Old underscore spellings, still accepted.
    parser.add_argument("--max_scrub_count", dest="max_scrub_count", type=int, default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    parser.add_argument("--scrub_command_lockout", dest="scrub_command_lockout", type=int, default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    parser.add_argument("--color", choices=["auto", "always", "never"], default="auto",
                        help="Colour output: auto (default) on a terminal unless NO_COLOR is set")
    parser.add_argument('pattern',nargs='*',help='Mount points, each for its filesystem alone; anything else is a pattern, '
                        'for every btrfs mount it is found in. Default="*"')
    parser.add_argument('-V', '--version', action='version', version=f"%(prog)s {version} stat btrfs by pan@zopyr.us")
    return parser

def main():
    # Where the program that started statbtrfs ignores SIGCHLD, so does statbtrfs, and the kernel drops each command's exit
    # status: all of them would count as ones that worked.
    signal.signal(signal.SIGCHLD, signal.SIG_DFL)
    del _unwritten[:]
    try:
        code = run()
    except KeyboardInterrupt:  # outside -s / -w, whose own handlers catch first
        return EXIT_INTERRUPTED
    except BrokenPipeError:
        code = EXIT_PIPE_CLOSED  # the reader went away (e.g. `statbtrfs | head`)
    else:
        if not _unwritten:
            return code
        code = code or EXIT_FAILURE
        try:
            _print(f"statbtrfs: not all of the output could be written: {_unwritten[0]}", file=sys.stderr)
        except OSError:  # 2>&1 onto the same full disk
            pass
    # Point both at devnull so the interpreter's exit-time flush doesn't raise a second error.
    for stream in (sys.stdout, sys.stderr):
        try:
            os.dup2(os.open(os.devnull, os.O_WRONLY), stream.fileno())
        except (AttributeError, OSError, ValueError):  # closed, or none
            pass
    return code

def run():
    parser = build_parser()
    try:
        import argcomplete
        argcomplete.autocomplete(parser,always_complete_options='long')
    except ImportError:
        pass
    args = parser.parse_args()
    use_color = resolve_color(args.color)
    set_color(use_color)
    # Every btrfs command is found by its name on this PATH, by sudo too where it has no secure_path.
    os.environ['PATH'] = os.pathsep.join([os.environ.get('PATH') or os.defpath, SBIN_PATH])
    # sudo drops NO_COLOR and may give us its own pty: pass the decision on to a re-exec.
    acquire_root([f"--color={'always' if use_color else 'never'}"] + sys.argv[1:])
    screen = Screen(redraw=(args.scrub or args.watch) and sys.stdout.isatty())

    mounts = find_btrfs_mounts()
    if mounts and not USE_SUDO and btrfs_not_found():
        print(f"{RED}btrfs not found on PATH: install btrfs-progs, or add its directory to PATH.{RESET}")
        return EXIT_FAILURE
    discovered = discover_filesystems(mounts)
    if not discovered:
        print(f"{RED}No Btrfs mounts found.{RESET}")
        return EXIT_FAILURE
    selected = select_filesystems(discovered, args.pattern)
    filesystems = [fs for fs in selected if not fs['hidden']]
    # What was asked for and is not checked, which is not "healthy": a pattern for one that is not mounted, or a typo; and a
    # filesystem that is mounted where no path leads, so that whatever answers there is another.
    unmatched = [pattern for pattern in args.pattern if not select_filesystems(discovered, [pattern])]
    notes = [f"no btrfs mount matches {', '.join(unmatched)}"] if unmatched else []
    notes += [f"another mount hides {', '.join(fs['mounts'])} (the btrfs on {fs['source']})" for fs in selected if fs['hidden']]
    notes = [one_line(f"{RED}Not checked: {note}.{RESET}") for note in notes]
    if filesystems and (args.scrub or args.watch):
        for note in notes:
            screen.event(note)  # hours before the end
    code = run_on(filesystems, args, screen) if filesystems else EXIT_FAILURE
    for note in notes:
        print(note)
    return code or (EXIT_FAILURE if notes else EXIT_OK)

def run_on(filesystems, args, screen):
    """The run, on the filesystems the patterns select. Returns the exit code."""
    filesystems, skipped = filter_recently_scrubbed(filesystems, args.exclude_recent_scrubbed_days)
    if skipped:
        screen.event(
            f"{YELLOW}Skipping mounts scrubbed within the last "
            f"{args.exclude_recent_scrubbed_days}d: {'; '.join(sorted(', '.join(fs['mounts']) for fs in skipped))}{RESET}"
        )
    skipped_status = check_skipped(skipped)
    if not filesystems:
        if skipped_status is not None:
            screen.show_status(skipped_status)
            return exit_code(skipped_status.problems, skipped_status.failures)
        screen.flush()
        print(f"{GREEN}Every matching filesystem was scrubbed within the last "
              f"{args.exclude_recent_scrubbed_days}d; nothing to do.{RESET}")
        return EXIT_OK

    if args.scrub:
        return scrub_filesystems(filesystems, args, screen, skipped_status, skipped)
    if args.watch:
        return watch_filesystems(filesystems, args, screen, skipped_status, skipped)

    status = merge_status(reread_unclear(filesystems, build_status(poll_filesystems(filesystems))), skipped_status)
    screen.show_status(status)
    return exit_code(status.problems, status.failures)

if __name__ == "__main__":
    sys.exit(main())
