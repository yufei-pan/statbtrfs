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
	if tuple(int(x) for x in multiCMD.version.split('.')) < (1, 85):
		raise ImportError('multiCMD too old')
except Exception:
	import sys,types,base64,zlib   # noqa: E401
	multiCMD = types.ModuleType("multiCMD")
	sys.modules["multiCMD"] = multiCMD
	_SRC_B85=r'''
GhUEUl[%;VZ68pHI"hM$X1B4"#h#MR[f[POj-!DBg9N#c-23DY_4aCr_O)P#"DM!jCVIL,c9=PohDa+(fU%tSP)W]&!0FLe]6B:I9*>lQNJrgTN/YprN
ukK_jl;8Hp,JPTpD16=X82*R,JRR/QRa^p>qNDA3#XD&(W0gH7Di.!+^[[5q/i'b<r%,Df[&sD`@/lpbLo##iW#rp\XLjB7<C[t>t+?R[N)I4b@k3Mb:
G+u//8n$e*I27?*Eg5<90CP+oJErn6r`KB9uK#^/urLUT>l<ijOZQ5PSZP?Y@c$3?2TH_pQ*9A3%Eu((2Osntbl8aa=CH2q$0]kASX@doXlqR/[*\d91
Lu>\B%Di^&:cpXuj&Y,D)314L3)M7R&J_qCD@/Z-E#<mc[$/6Beb^:F[LBg,aNnADc@ZWc5*$;@5Fm34',o%P3]@B_Q3HuV.bV+&"`\%@+AfZ?=9ZGjs
JU`X7cWhF_g?(B/@hRmN_k-G?o,4H+<e";ZXVD"!Z3(SOCpu_54jOb!6Na4t],A]^c$(e=#Jf!`QG.:cYe5&j8pNOO>RZkU50eA3:5ToU/mI.d_)el<;
Os]bL3&l3VlKBdInbh`-nb5-BhmBulXaS@)>gI"9*J,\.Ed-D3s6#T@@iEM9c]<QJlCe&.d<FPs=daehr+(m73"):U'/n8\hE4$tjmXgLo7pkE!ALYmq
(rKWoCIFXs0qUk_4V[_?Pmn]r8h^-m-Uj,dAB(P0Cr2kPdb'Ub4B_DXT0RRadaEcpd9'\MK9<j367jlR*WE][_>3^blV0\#QoC"I!Bu,r:T$,o\efla`
4jU_=p_IS\r2rL9@&\I;tFaIX_!3_FWLs\]RDr5K.q2LX0m7%o^]8r&C2^=X-'j9jaN_*rR75fq&YVZR#&Wo-427Yl4AXI!]pTE-M_Rs5rD0lO#&4&Zi
PtrkmdRV8%BV-LoPdDdT(V*P?\a8PmTG.[hFXiU@uC<@\/ULf1Y9DMrS7D!B2,!(#P8*rYa-kk1VkiR8lt4T,qdqt]T+"Y8_M=:>54!`a=X`q%dETAVJ
/Q#`gHg/)#Mil@DEq2F$G(YNPCR?%H?lgrek7L+V/rV6k*)YWn+(&YJCRT?g]"4EE6n'UZ.paEBd3r8*Ngbh$?9t/DL.W*#cN3CjNigj?hOPtt]-O7CS
jn_<B@?_2t:Bp!gpW;rQQH;D'K1CdUidp#sa5?L=qdc4X<WRgS88l54ch\HSq>54!J!gi$`F>:>JdXg5UMbn_lK(!*bMheC$\74?fLQk-&7kJ6P200j4
1C/f/llJTe*WVN&F%!F?;FW_Zl)65Lt/_-1/IagSH20u-GNfWT?mEg7puoY^hk4XmXG=UNjFT:+dcpgH10jKLZ=G,E$)C5qd:$;B]9'cd7Va7LZlENFf
DB-==pl0H9(R"@0!^n,Q+Fjo5XKYcFj$k#Q?"U4Q/ZJ!^Id>PM0^7S^5ej5aVGi4p#g?IgAO!_o/)`cQ8F>6$_pILq!_sJrAH_;G3GOF5/^e0eK<Zjt^
-l"'FD6\-6]%@<36#>I_'mi:@3Y'd.Ihh?d!oG[+e[In0eo(5*82&K&S8d&3r^%2YESL4U@nm&T@k-Y!ZjpY.mH:Qf^=KIr3m0Orcf*r@+i4)VoVF2V4
&$i9W_KFlG1H5Fs-#^ne+YC<"FB4D-$]KLb,04@5?05mu;`@^;qS9VrgbMm*=`-r?/QGX^=6LU2^KDe>8s"`Vf0Z$tmWt[(bi-0]UBGPp")A?A84F6oJ
jb'YZS4f^uJl]amkp+o;Wa`gADm?U\aCg$eZV_KK;5N.O?sY(iNV)T(O"$0Jj6&'kP<2,mcH_H1,Q%/pm6-Uo[4t3B!RlSC:\4<`MYn$(Zt"V*m_8=61
L,pBeB@/6A0g"O+21Pj%<``+o'9rrZf@SWD$(OV='Z.P9"mpH!;Ni+n9!:6^]oKI^:!&SOl%3+nleAE-)B]l!;h/W9)8Yg$@pX09N7SLo*'>/]`UK_,%
kP"!i.CqV9o*>$8!j&0e7O4!u1@AA7N7"FKrE"hJ$l`'Hu,oo`H=I3>'Y!SH+EYKT\)q&Q#$eeh\4RJ"WJB/;HJJN,S<(3qeY8%0Bn0ksmXj_^P!`AEB
:P^s<F!q8=qL$j/<-n.LJU(J'."08'[-G'A-B!<P-lGJZ$=:5A84L,IM*V%,Xl_KVF@L0K4NNP?\V<52obkrYQSS]1r61PEKA^;F\:G?r`d4",N.Oo?l
4$TMUsDRgn@jHedC9!M3]'(,BIP980T@L`*iC^J<gWKQI.DBm6rml8ki\V`[>hr-*R'DRADGGauZ]0n;GC6Emrh]O.m`a&S4IG-=tlan^`A=:!@8;F_;
CBhY6aY*#/_8Ue;ldAesN7Yl,!ZNR'F2pph:iB1OWS8q#n*f$R-u=*$j_C'\':O!XGf;L@+,%L71:.,TKJVM524W)m2"7CraYYYO!BmG?aa*^N1umP7j
q%_fl0c8Y8Nf&`AOY%>lq6^RD__HA55'T?;D%Y"I,`sZWV\C+Klt+^HTchrmG?o7"Ftf^afah"QQmm^l.4S!+*`"oT@`[7QHE[3Z'^fcgI"#gf[MOm)C
_.F,5<!bC,>BicYqgTC)Zm3"WTqN!PVrm@LY:.KP_01i">n\J"GgZb#6k+A%Wjojb8K1>>C#+TL9R^6^d*/?oX\Y$t0$/kGnXoP<L[`b<.<5>Z#%`p_Q
010-WRW+H@"AoDcJK1]/7HDt/2]:[92l1@Ea;#uh[;<=r7G8Mq)[&kNh#<$3-KoH^\1(ZXl.lV,]LW&'#)j97&0kV";k3sknKD2hanjHgOZq1S`fK(L=
N?VZi'-1\*k#Q;gq6k<XHL(@noHb]m6Bi##Cbbj't^nKEI/sfPpW$%bM2/HVJ%1/:B6BI'h)1hpoE!V_$1l^HT^tj47lS,QD.>l5J:RU]di._[ZVP/_g
DS]tt8`9[,XChfc+t5(l&0-(K%G'Hr5\`%p?95\W9ro*b[9l7AHFLq5mGS=_FK*Y5Q+i3>k>DGp:fQ9pf@ZDU.JgY#B%.?]L>Ff9Mtt>A#,EN+.PU.BE
-Hn+L2^N.r/4cD_@e$-(OoqqV\YN$d@4RY&t1<&MN\WHkAZ"U'%?8HDoOJM,$@;UO^N4l'$5gFp@TD;F?[l<6.hE,:r1Bk:edBo4YT2-36*Q_BoJ&rdZ
@]'23K-.'WE(SEbgR#@?jWP:@'18"Ys`-&@rGh#r_iUD.+\/A8rS^ijt-Ai;)p5aVcHQ2R5cTZ>4U@@?b&0'3r_u,%X>\MFXfLJLg:\5S2mPksuW^aiC
P@fGtE6rlQ/\)T"4VQJHekf+.n*8/W2if*qB6X#7+`2mZdm0"f`sZh,`:,+08#m2.4>[kkFP%#UZ3Va*\IJ6>r<!,V9;c0$U[7r9cdVl3UVc*[;6,--d
j%a'cJg?P$?*hf5E3GdFFA]q:D=e%@S9AlFU4G;CT0g4jeh'p0)6@toFKSY4d^l*T!OuK<FT%%4XB\8i;Lc7%qRZE"^#N6nc:gCmm9X6oR.>(t)dX/,1
&T&2AoW3n,GR@G`U])CQ,6^d_ItE=:$E)g.\-Q(&(]aVFPh8/Jj$X%I2T+:hM?o6Qe9[V*KTRFi(n_-r<u%2+eoIJ78N=tFit_d@q5)u2_\)6e#08bZ"
Y9LYD^]r&"MZ!eNHs"k0u-`ipG#C,W$8$2ApYaZW8[jJ72;Q]E6DASO^/U=W2c[d57GI-G>hZnif8h,6G?Y59s_r62mS#$%R1)em0"5lJ0WU*WST7.MG
H*O*)`Q7c#YY,$-AW$r%MAf9G:Z#1$,5@Hs_a=)`^3_)h)I3@5<AeJ!c*A=tcjqC<(6n5!p5J"1;Ph]MBgf)jdt3p!_KnD"tfQiaSb'.7:3i(i+B4Sf-
Fh>W`hoq(se]r?j6;VkgJZM<>)Mk'_,,]9V6rV%Zm(LG1_$cfD'e-7d-qf\Yt=*"G;Yn_k\2jo`8(HjB:g"H7rRN3K\s2O'Zn;K.e'g]jJ,$Q_A,;</E
7/Di:Cj3\h`Jf.,oG2sm!<H17Q+.<N3ap6:V0YmNsaU@kmY(!0l,1PW?0BNY]7*l?W;";*N)5PL$kUIOb;fqJ,k6Lm#a\ns,i?(C%+G:_(qG:aoHsiML
2M@?1mNR:lJ`KZol'\_hd#5P=9S^)]:'i2aWBV*4+aH)\).#umq\V'K;`[9sq0J@*9liDNBK@eO8L5WAdR4]fg#>n;p_)mLQ]BWI,:IR+5g8Q9!Y4LX"
".C]0aZ!pcfI\^=No&R!?0!+)\rd<0OA[$f$Lg0$-,anPclQB;?p,EH'Cf%qpZI3&U*7fCfp:KG"CU-4q=UIP=/\MEWqT/55:)ko;,6l`."o<6CY8mJL
V9-W,YW6rW"JLGt+2DWnSJXLQ<l^eRZ6DXt7#]mV[olCK]H<]n5>,$(B,$2N9N*cA6<g@S-h6!-0KpKnE)H,ahtPIPSX-YpKRHDd[DnOV!kWQ:9rPAG=
Ba*aOhT1QOQ`q"b'>^Q1N\JlL*$c./m"G>u\4(rK6&4;MSg>`Y4m3)-VZ*-b+YWcL;N:qmlgem]=mo6iJMPZesKK0oX___QcO&cFqQA;]<p[8a1W_OW^
+Mm.:K7,:%G!#4@E29A'N[":#V6Ik&r(CGGV/3'@6>)i5B`/b:*d%K\)OqS$[0+^Y(J3$HMo'@_qLDHi;F0k0NU(^Jml7h@m0E!5A]La,^@`;(:e:_`^
\ek<PI(DhGq+,S>aTo[WoB.pD1A[5MSSb<j0t]mYD91:*6V#iS;oq*?[Am?"l`;LhQPN/lcKd]/_PXgRqAR8BhD;;:5^F7<nSM`GV[e)F((4E@9697(@
4sr.,$20sSJXCA^daeqB9PN.hWCQ/8ulZ<fYc.ICMT/tYZ%K;5\S)P9T9kq(%"+MA*fBa$03'D97$AgUGMd4==*!(JSN#B=A3@DnZUSR'hTV\b:IU(G*
n;8j%g?o&-rMNO]Y%%9-forGOWLjr[s\Rc5.Z33ge6*/5(GU_.57IY3.W]^ug(^5sTS`rH".K:]'YFpik%kdT<bcJU(L2JX6&?W?U+p>QASam8I]\a.j
_P;#Ocgl4[boDPN**C`\75TgDD$5"0\>iL84SLX0<I^.J@RgS6R2e$=_#s8(g<bJQ8Wr2:9XXS___gXl3paaA[&OeF57)8]$\*iXaLq/ko&drlH?$L*q
3i^.K5"0<H<!@h=U(CS\s"-LYGO-ZP>3IO-m$qUKgSPCZ1_MtfGR&oEm(5ShhV,7=05-9Pi9-00XnYK3H7bN-5/TA=A)duQb6G4Ehhf%mja/,pc%LSOd
.YO<F$AY?2PDSOq>`u':EdW)IaE:2JCO!B2IRpTY"8'r48Wq2;%]JaWZ\bkilBKo"<?e.=`'RV+GT]D"l6V<8@_2Y?WNs./LY_LUXuu*W`'`dt[e&03q
r!e%K?!NBFuDDZOMRLj>\Tbq_X9Z*Dmb=X.lb$am<2\UUcWt+7<>0j[Y02TrEOV#Y-R:kV:49H0;J>bc:U]ker#9JU-n#,4[bUUK@pRt?<Y[4T9N*g4@
$AcR`qR>:4$St#*Vh_>!N8\_Nl5[`,[b92c!=T5P;*n@BFJ=lS%B;Re0[P]b%"3=)p!"q+"2%"C:jSGlYkR?OoEE^eNm?$jcq]_C=QZ+!ClZB%NE>K\)
?W9?de(<KDS3gY2Q0[]3JBMn@N`H*kJTeC>[-Np;e\R;=@I;VZl"A3o*\c/.93$:'1_dT?)_W!C<#CcO\s_U$fdk$(q31.nV3n%,F'[$0hJEb'=UZlPO
GrpADqcAK'8>?"b,Pl&NQ%Ai9_hVjsf:nKbeh*f?'\:&#dLM;A!G;d0&3[=Hk6$Pq!G^a:84esm6h\if9&%Cf['WYCS_8]X'=jig:3Dmq$c>"Vc.W7mc
`J$dPbTCD>JX2P[Mj)8GkrC.(dJAu7,gqiCLYPliRJZnD&4%2!=jJ-=<?k"D:(nD.@Fus+368rX,R&J5>%Am<)o6jPg*OCHB]mrm%.IOO2./IP_b'tdR
/Gb.%,h/m+ie\TP'$%7MWTO&550;o7a`DT%]Rf+]WODjp@VG#dMXg>H9JP622lgbQ,]:m;\WDu;99IZ9[p<]o;QP*=aU8>I92#e'T+KP!T/)aJ"Ps4e8
iPiA6ou#WB3eMePi84Uo\WJQ%7!H8Y(HXN\HSkrcN'+XPdX+(I"b_@;C*L#:Vs$9ghs3W`i-0l0>q;%=>NWH3Z0W&*4CT18/H/;J+,i.9[sLe!E)!R#/
PRf3kh*"q7i:7\f7,.i%C<.2(;$)UR]*ipE]2%V`tKK(%?9/50>qP!`Ml,6^dtf`G%Q$*h5J')JA:1;C%g&j7_`,QgB0%)ekL]lOd*&\?Ds09)Vd$reP
MgSpPVH!75X@pMB"eT!DXdi&5YcW&es%U/]iGa1o(k4)2i7I%p6&esiW/VA86h=!h$21D^a<Yj,ASJmHX[a`66]p(.QSILBnh+c(aU(m&'8+!k6r&4-&
p<J]e]XQmag/7C.G>W`Sh(eaPNfh%1X,)h\,#TV(Hh`N/8A?'!\N40&i.\B3Udoh)$1.WI]fq/PqX,3hb^^[V_VY3&`b`00ZjS'CM:0Me`XjBbd<.E]V
)#6lq$BT4$=JB%?A*A*n0F%rV9PKK4p%hH@NZUb7@uX%40.c%gm-s9WDIl-Ok2_/ZpI]eRc4(JfR1t4P:(X#+q<9[eZ<Xg*AG1l%+((Fo=]Oh8QH83I'
Zpnb+Xs6jjb):(caEP"BQS_*:Nkc*P\6W4dhnm=L_sl^I.nu#q;PKH[i<GVdioq7A/7fFZbP_P7\tE53u,Gc1seP;a!OFP8B<Cd^7eU,4%Fga/@!`>5\
m&)%gTZBY@[1/\X+)7nL1F"IA3[k]nnT^6dH%r^NbmfMdZq3[;9?8=Y%PIUF0C&WXfL>.rAYD"<V!QbIGaR[T>0Ck0<VnoX51>un9D5G6EX;e.LbRetj
o>-]Q0([jX^]Qpj<Z[#*<W5->7V*-<$K$?FC#X+s!)43i2\m[!G*Oq*>2]^J&=XmUd4o9TDg<1eeiT&(>i!sO#=O8aW$81?'1YCH7<[i-+LonhLQLC,^
GA38sSeXokMsj^uA_30S?+9-(RAqaB6%#q@W[]"!gUl!%XIB?9ZF"JqpQP`G-,c!cQ(?CW3<,c@S+Zm1g$S\-1l+aZU1f1,/$`3%R;TRbO>Y'!Wp#7r,
"kNBM1Fg]k[pbNkVd,I>#9F.:TPR$<gd'V6cnFJ-u]GhE=Ud4AkllJX@6\>eL\;\1K>T]k0outo(KI\8%B]i%G;b=V7o\#FXW:4Uo0dNb'&)IEXs9Z!7
02/WKGkYQI8QS@1KBt85EA?;mc$DF,9RL)4gu!P*A_&8.(L(h:de(iXVM^Qcj)Y1f@\Nde0I`]D2&&K^,pN_*m6HUe/-60H+8\MHh]"!$Ff>Ka7tMUYR
;!bGE^LB8OcG*S.(PojWllPcD0.!`m]\X"4S"X-M67fh8$eZg\Xnf%oXP`akHrX$t:=fm;,/[?7%DbW7ptS(NT^,-,]V7b8F9&Q:0a8PBci>=AZp,OZG
oJ99gfSc80klP1-$,o;[g&[<&#"u?2u3m(+>V)<Gns*R57^n\=W`qFBcjem0a/tgU"K5I.0I3cXf2Vj@n;B2I7AcrsR)I(a*d9L$.>nV#0(Q0T2n,W2h
nLd<@UmT^oWZi=G6(,OE8=L6JE.g6^cY*D-@]IB!Q0PZS)Qtk+A@9Jr&63%bT@'#C0@IEG>f.K?WX7\\m$+Zej7CqV.\CsWW3ch4ab1HpS<C9tN7pO>g
!Go6*RohOLUYoTVHQbs,'+o=+fO@=C$F7/oNNDH[I]h^26E1XH7VGJ3DEG[o]?d`O'!_t+M$)5rUMd^W_+i8cl*aEQ'AA%KC$Kb)8-8M0nl_Bpd+[n2T
dk5+]6$akrACIoBG1"l,J:l]jKWJYU-<ahi1jr6$.=s%9`>@cjj%[Z8WWtXR<$j<1L%UWS@1Q<C@6d\NC<8StMG7,0r`_KAp6PS[>6P25.eK>9V%N1Fp
JqGh*HY.EWYD7.@;#g0mRY:MZQYE*pZo;L$813SiXmMgb8@OAs$AT=P-TNOJ''ThhB7O3ieSc0R,fp(Y8L&#WSP]Bm"SA>1a_X2:T3>"X*T_*YPhGdHm
=4qq\4E\bakdWdf"h'TdOX,MYrA+549XL0r*Hr-4Lk'ROj,NhV!Et<Oi6G+.q'/n^7E?enFO/VEC\_kNs>on4X+RB"$I^d<5N>0<$/D0<DKDDfKK,e"l
^d?$SP?_"Fh,LfCZnnS.4t*gP1A@d%6"HfWKnGBPWtt4AAM>?4_!Ec?.f7"&UhFno(KBh?&]O&>g1DeQ`DK>NA<TL`f\ppl2+.nS]V%TEpn%OrG&NI4P
?iq8Sc8po8YeCL$h8k!^Dh'BIan<c:B3SF?pNpQZT,$d>?7Vp*9`S\P<heY#WZiP;'3(54a$0UG)gXtF0L38EC"WP0Q<rt%1gau6X[0>fSYK<k,9"sB\
&Cf01_gL!_bMbq(K$HoO^K"j'l=?*B$R#B!j-S4QC@]%K+;7oDtmR[3ngP-.$oAFi::T-'.=ir]YdO1(OT!#Y.tfI$>B.B"(lL@*>)5E]FBE];pAV6ql
Wb(^esk28Tl[VF,-m"p5<WaDsqld]=(f\R1%M8=mtS,TUqLbdaSG+Z'2$)*EjZ@C*#n94SR*E89/9@!f/KO4PV^@cBEL"l/?<C9XCo^3kBUQN$mEc&:&
HgG[3"W4A!!Y64c$G%'O]daf[Ud>m?PhIY@a.;SN0A!!B,SQ*m?[;nd2>TX\QI'(eK7=FX#O7ap-!IqeO[(c-7424=$$k-r`@d8Nk1@2+U'KUZ"H-E(3
5\M>09%6I*kN6f?J7*UqeuQ8ZlF.0]&sgjA6Or-Sc!":RL5KkGQ#,f[og(VQa$*+[IrW)P;r&)ZFF2*lk,Xcu8JHGo8LB%gUT=(S?,B.Z7_IphhgGCqP
Ab94&]]Bc3gaGhA_`L%gmTb`W#?he@_VFFD&5Y&".3*>5c7@7FQ<1Q]Z1SN1p'\aX#+0E@G%2U;WsOVN_0be\u)"?lm0"&7=dqRotc#uPq=6Og41GK42
54[ZSno[CGpuMa#kiEeO%YIc#2-QM*q(ld*R?i7KRk8M]#,Zd/NT(%t(;!7<W0,X!SX%o`,^+82sZRl;":WdVEfb9dXPQkls#2`^D^5$bI>*%YrQHW1*
+DUit^-/C[\6=Xo]A4mQ9o^d2@)D:)WPcHp9(lkP%_F?r=!$&u4tI"$qp\JqmAL+J]0jLAPP`6hd.?>_?':V&*,?HQnk>,;;[PpH+Q%a+f4:XuqPl3#3
HeXKmAZglL>BeF]*Z#j5c4sOF5Vhn;+"n88Hl6Bt=nQcr4_uT5;a>'X;(XHn(#qDc$Z_K(]lkqG)4-ck\8uL^NhI]VYUOc?6=V1\]@&PS<_:B41%B2'a
MB-N:8$nUr>#9P[-&4([^9WtOi?;9*AC3MDV5q/^k?c!Ma\4;_7nGA"q;p-62RENt\3j=[<mptr8%YQNah]aDN%X`;&pc6L(OlWaY.aigs0B,hgY6YT^
]*ZU]h<\:G/)bCJ1&h\:JC*#SoqgDmJb^EpF`#TmjRS?9&g''VeS_X_6n;/SbNi[N)\=0GE>OCJDoO:/aUG#OoA:Zo9if8/k3`mQFMd4c!ueqQ7VbY?Z
[a3(]5d]"dAnagIXFBEs#0`[/iB@!I,f&.#_-BAN<&F<XoKe0WaL?TNuZ)-gaY3gnVq@;fe\e(DDXr<<B\]]ZL8BMJtQJ2ck@YL"8#<0%KQ)(gX*'Mm1
Y+FIoSX>)#f!RfF1lZ78g,<24cM0P1V07&YbT/40LP::[I%>_p3S&=O:r'*ic/Nt45,bN\q63;&N:ih!eucc4\-72:\cYJsaDP*7GVluqM[jMQ&IcGtA
j*F<*3LN,7@;jL1XZs\o3c$X-g-[4d?>q5YNV@JG<j35DmOYT@2UB=63de<7Tfc1OtE:@PMgO@d*2(_;VW7Cj$gc:=YX_nu")X5AuZh3>!oYoeR_4.4O
B.%Um'n?#Da.nuVOh;[o$_Kk\$K.,76U(E`ARrjVMp<4UB@$4,<>`gE-n6+o),G$&BN(p8!:=;Ws%>9!Xpk,T#ful+$J<L4J]7mBhH=,1BF8?3[B6bK@
)o_8f2a6IEaVPsC['Gj@#M1)L%Bo/pf_29kmA>0V<Hc^XE97Blk\>k-6;1jJ?3D-l=3s$E[$m=NDO9s;El6RnQVVX%\O/NR_E)pReC14e3Fbj$g^MO^"
%H/=?+/C]qX^WLp!0`P`+MF/3rCJOk>`$jOpu4JWZ"X2pektN,l1[2'<.G(bncXpsH\j0!iL8%d5mfd8LH,=%#\S.Ub_rJp`HS!HePZ_L?^eH;UVeh,U
t4Ed2sI@4.<6?2I!&6.tOc>j5^q8j[9IA1B512aC=EZUX\_Z2*0e3jA,k\,X@n:GQBlOk9F.Q%>'#\lK+i>NaW56@Op.o*Y-;Y&-E_4/u[c,b0BI>iF+
\oX,]d?P`X-V6qCV+nm@bS3o(j?6$Oo4(VYBgo:u?O0fdSeS)<>m=T@7*OA%g2cT+>q"."f9I`TeULf9K3qm$#<bo"'Y#$0^-#&JkI7U7Ec(t5\@AfN\
"<7/QD#H54(;#e0O%!u,fX5$t't]'Qn>+&+GSmJaB)C1Xec/Ig@s(S9WF2m9=%ZNH"[_LV!iJL.\pnHtG1M78T_.A]\4RPS*[E&$(O`d,\k(H\4ABrtP
;H:\^UgAmr<lXBmF=Wd=TSr<-ZiME*mIW?,E^tKjqVEtAqa#^j\B^Ul:=s91B5-X>(N)ohJd?h3["d@4c#A=0t0n;O$T$o>Q]EPh"U>.e/oO:b:"V*dr
G)1[[p7mW7;>GO=Al9\M]nr9m>;.N?X*<S#XoarW7d@rZKYX`"2\H-!-]M(H>h>6\KjI7nKa#,C;[Gd>=<X:Kd7r>J.B?lc`qth2nP>3uh-^o4)Pu0+N
JUr:]6q8<#N.5&%rjG:Y>0FXV!_h`#AZn!L0Dq^MW^A[K0CqQG5-9URAB5!qX-@VjO/s'^9lR]2sq2?]ki4g$JL5&"X3:IEZ5fip6<XuW?%&*Qh[pj['
0*s$4\U!nIe/C3o!/+^56GrH9f4n$67#0LW5Blk4-]SkXQ3q@VDKcK_A9E<KCNl[=uZf.XgR]e8;q4_>n)nJJ'mT<jUX.ln-(n)S&1Do@4M0:^?46k3K
Se1!@3+=GYGCu(8fU5OU.7PRS2?YM7ifnDH&j,Hqa#bYXah>Zu&IWO?%CK<oRL>Y[UgN+Qr76u@InoO[aH,\<1D,Tk_Wu/#C>*Obl;V9P$dH(DBT`i?2
F=lIJ/HB1W7T\/]p??$PcBT<'HQgS&QgnaR[8I?D^*W*d)$a*Ft3(@"IpO)]m>/(9;KRAcKj,L#lh7J3SbESN-!68d+H+FIQuJ9:W`!ZnReIM1cD@`=>
'&I5NFm)6[<`Q>aBLGCsF=(mOR*9$LQB@MCAT3bSZ`PGjo+3AV:PO1:?6%*#^1*o/7]T%<L!1T4Hb.%';Xj/X,d/<\:9Wjir10)joO*!@Rd<0IFDUn*Z
COpO)_<-qZP365pe!f;FXEnfkpX?/OB-Rs&rClrm#0<L)3fBAh^(<P^loE2ObU:(;B>O`IacE4FBG7nn^3hAnrKITP<Ge@D<7f[+<HUCZq\VK/)5\>j@
]X-7fImV"2kWn3OP)0$EOm;tQB\h_,H(p.(>h&IPc,[Wu9'?aM]VY&R?7-hsfl(bIQj/4O97oh3hR^gJ[aM1pdqP:S'XK17YEc4)0i$cTjpgdea`n5]?
_qZ(o=WO@@\59bHDMVE@&Q2P%Hi)]JrRFtF^AdhqmVf_pI/E<?qq\H`Zkgh\G5nK>POEhp]t<BSn*Uhf]=>W4NS'q+kLs!=hHS6mGSr%'21t,$of\@>@
tQ49E^@W#74g4"7C(/$pk0?lhY<f0R!@:mP'<;r9sLGFo^OSR09@gWZC+WXHHr=L]_@Y]"'Us%Db9?#Q+[I>J7Rl`1!kq)QuY7#bf=;7Q9N4-hW<5Ni\
JjaHU_LM.-bU)<*ml5n(%lis8:/s?;hJ[8RdJ6G#?r2\-hLa0h"\LhE\;RpY;@^C6OXg_/rA?2'^aO='\<:cfrHJJQ/XAp9YEkV_G[tg(!U"j,;bR6RQ
1,:8d]+=V-,%c2bh".%9>&NW;"?mK6tl#5BYsJZ\2c=)Z:K>%0+$1j*Jf159>@EDk,86A[ffmHmD)GLZ$\!MCp#BpL>1LEJD,8#O_mq94AtUqNLRP*R7
h!Jj3jlO%m[En[256$9b9F]*5b3P$90*6BFa95Z"L]K,&&mM%$j0@kF%%/iYiOegV%@&>:7mJ[Tj&cQhCntf]MNo_L'#9c.#SBX3S+L"g/Ga3>tb[TqR
2"X>.7E$`-JPp&geUI0,2XK1,!j6\%iLZZX,Y^K46Y#L(J\J6_=u!q4JS5)6/O8-2Fl@=FLMa`Wed^(=L9T]LT[\baS_/n4iFX34Fp"jIhUo./b9Yu:@
Q`2.V:G!U_p>=(MUH\Ck#L'gr;GR7(gZ+P_*W&#nQ[e=js]IuX`*P6Z8rr'eY$L[](R^c^pR^7flU5\/^Kp^TI0)jk7*b#X["Xbc7_V%dp6B?m;]Of69
Z:PG^&8q]hQ])SM?1$U$fT/mD-l6EdD`KIP;ciFt.ZAku]*`g^U^_;3CTFr\(Z[,5"c$b>msgXkQn,85Db@1WjR7+'aSO2B)l?6?UdqN`7tW4&,<0[O,
&diegW8HAH<=e=rO:(p-$Wq'`ET5%eYu3F0)lO)IB%A`(\2g%%gC&F2&!fA6l]1DubJD2b]-@*bT*#Im^6=);_+c<ukWUI#B81#3:cS,&X2r[=Yae5^/
3pf&1i3og`PM8g#-;-Apj/<jIk>DZ0f*Wu_tV'LO31j1?1ULL#YLGlBTZLtTb;jT6Pf30.4Th-Fu.5rkCCDWVSR\$9XCq@30aVj)`V_F*cZ!*Z]EJe1+
HOeK/SRKi2.[?_TbG5t<8<ooH`?bEWK'#0YI=Ch*Ue9BALNiO420lPq1o%pA!WW]J`q^*(Z$F_LVZt(I@?;=h@jKeo&iPOIfSsjhLm9I?"DRU/Y$2g"8
^lRu0@n4G<)Lam$0dXl!c@R/>EKRVB)Be1G%qsjh"KOP[IO?-&T&1o<UZ`FU[%`a,#`.6Xu9Wc9l,T&Xh%oL68bP1jI5E<ZO@\(TuRQr#7Z^+Fb.I4h;
K,u=;U%M`1&_3(gaXu%j[n03n:AP,D,o@LtE@Ue)C04<AC_PKe6uni''--KX2V'gm>3$8XCd4+pr0:)3ddW8rce<8B4jf>3:anHs*8/AX3L*I5.o-!8F
M92><.'+`qTqX7Ne`k!G?R#ToFQqlh>,!sih4DOgab0"VXb\_a`109$SPc'nicT8[B_.11%GUK'_FMg<^fF^$-^em=?CEY2&eaIi@c_/GP;U@OfS\t/L
fM8Cm=l><.6S3B/$q0bXGi4[-PI6B*TjntuHBQ<V=At#H#E=hj(rBZK*fZrZTe[/T9dE05hmuNK)s!7P]0@6hXs"jTEWDZ^`%&B/S6L8C#'1NgM^.oC1
a=qG[DSW'<*W2H,nGM42P959J\ll**D(.2&4FVjuM69H8rV?8Y_rR:^7jjfI^/!Bff=<bTcGRgV_COL=A.n,D9jp_Hnk_#jj&"VVmpj!/0X</eLAXkiF
$(fI)KGBq?MuFm7BXB:/",B_GM=FT<o[GScNI^"6T_p0Xlsr]q)58YCWG1-)7fu93k!NcN9>2)_M5DO5b(m\:>(]ZgWseFLLktfNZ2d\/&Yc`]$q?C$T
&!eU`OOpE0OVNUU;T&(XJn>VDXo&"6[o!K<8'Mr$fW5b,ru;GL435L(5qU,nS23GJ.p$f./N',L$ma8bITYWiDhS=Xlj7PN3P'N*^GuR`cnAX'!RY"b1
i`16d^`E]?^0k3o<tH;E+(imIqJ?e:p3nld."*'kK,cfR1:Fu4%IUGD9)1H&3?%1H!H"]2ooKfVm]A:<1Z&tc;9:+"P]7.**2Y8EI:d30ET?l'A\gt=I
=H6tn(Q;jhsXGR\<)\OoJ)oWMJUa/+*WR=sB'`(a&g0V)BOJD0>+JCb#eQQN^U=,hV<h:Q:S+uZ2k1;%$TCGaejYZe5iUHjA?1+X`>RTrhM-ZF#^10&M
Q"uAB&j)?b;1V1Ss.M2!`CVH_52C7MY11n\bdU;(c.sZsK+M*?Va_J8Gg"B$=MP&.MBPGmdfFH(-.%Zs`]Z\SUZGs-LsPi8DiAOD)h(iJ)m/7Di"K_3b
_P0&<Q%@%LY_-l8#Y'3r`@ahXWV-FJ6C/Thc7*Ud#D?cYL27K&9p:pCI9DS*g04B_?!uG)E?lHl&rY"K"jp11"GiR?7*E*46<$pXH%-D6!M^JjO77)P:
QcjBXgX4`r>/Vq(D?EUmkM<L/#gM.+rD?n$53$f!S0)ZqXX-lI#o\RRdpUaXGq*H*\KIXE[S6A7(XAi23O)&uBN8j6ET8:@ssDOB.bIXBEqA-"p][*kZ
7>?ce1'c$>":Q/^YfK9E*rjX[Tq\6MH8Ma=YWLC,t-0N0ejI!E-)2@$@fM;e[nL">k3p<XSY>bX\ffN(-/paq!!gZ^OB]B:u\J>MS7)P9/mQT_riONl?
r-M"LTQWmbGY!Rht:%T&fo/RLnp5i]Zei+?)_(mb,T^clq8qLq<pf4'kY8-!CpCcc,gX3-E"pmc_$TIWO)L[F6eAu3pY*-,&%tgeSd$490Uu%j!NR4tQ
\K=g^&iF!r[%K[@/8153V3&=!UD_<pRRHCnVKYM"=NC<mIf.>`h>Z85`%Jn<hq%45O7M/qDXeFnZNHf)><u`@X=NK>,._ZN%kjA`6h+CrE<)`-p9_kLG
N4QWnqNdPaWmFqfi\W=$ApW.I\U]X&ki7mVaf(WH%:sZ)aKgRf,-j+F3=4r]3MMV%q].V@gD,K'__2Al;j&sT[MN,*\J3VH+*?f21n5^4iAaY\)(]*lq
F2$V:=:h_O@PnDHfngjCq_enq%E<L.J?/_t,"XU_gdV[l(H!.PH6gB(&Z?[NU*C;#do&HWfmT_k(uh@buiCs,ReB[N]#W9"BJr[o'=(HFUP4RD6q^Z3N
,4>o&JHm"WOhiTtaHb$TsrlVur;Z.Ja,obpBY"Yd82q737kMUK%g3_0*ijABhX2V:qKo'[fTp"]tTPod;211s/,qct5KpMfj*<6_lm4D8soC;2M[Bh&j
Z%p)+_WXHFm?^0GMHqs0lb'9>VE0aI0R+G6c)9be'rFp8*./t[6b].^T6m2%@0RUD>d9951N3&c6odD?"@i(/?aq7kDPT\e,]5(H[B@M</$P-mnN_dX6
'",mpr@(U;9$#n):hWl-`qcc'8F24nOK,_!E>@SDScV\rbe`$>W/-%XJidWUK$L/_eJ?^uUFDdj\'Z>i8;drb->(Y826+9ngU1=&dmJ^E?i&q-3ZW;q-
a/@hpRP;"%g4"EE#P)jneq'\+1k6mG>QJXjh5Dl#$/d3R)pXt8%a\D8=4.n0=;:5Rt:#3b0.I7,%3/_H$1%YI%gj;Q#.S"Y2-^Y:[&MYq!C^mF>[;58$
M3#NUa3GN`s>a"B^]K#V9m?+KLGbFpptWFkds^ReacqkdfL6>bL==QBmmec92g@Q`*S%'Ye5pPKfm?FB9fhCdP?TAm=%=`L!fqAPb+hdubVH&fpKHUYU
c[F_alVD-!Jn8OTf;H7\FAF-*sK^]=n4NY8qKd1J$<EgjtILZ#>d%K2!5#+gIt/Vd*q\OA`AX3iC8B%(C@--OH;Z:Y%V*k?te#QjA"3MDnRkV@<rPHrn
8ANYcgS<9)loMEflaGoY5-K>6$%Fqc"NunZ"[^#lZ)Ruie.J;no+g]`X7Sg3jCYE=E]>N?1]j\OO,tc$91BBb/@*s8YDY\V12Cok=W8nV@@REIDltNo-
\Q^dTAIHq&Y?$a\%Y%H9'6KJG^#,%DeilG1ao:u`X<+@pO:-`p*\PJSP+f\Wi*O%aKm_f[W`d,M'c\"g#&apjq(,E`j!jCV]D4lM.dr1fe'9+r-f[pEe
t:]$ICkNlT^Vn2BRu?=iHWQUX37mC!lJs&ak\nY7O?qr/>fnr$n$"g4<V3K"-VS[ck[Fk1%+DZ#mCc'laUV>8mc0u.Q0N6+HBQpZE45qRgFKd\Ui9?/]
je/FR!%$N3au,Wt4HI`hjc?WpO"j%MF"8E>OiQ4"JSAB%b.g]CF#*AQrA-MrA5Z\W4B@()"_IdFMT#aV]mU*t8V0bai76Q;,H!HCHXsbJh+QD`/TCGsG
ZM!`5gY'OVR["&Y/,rVWS22i0a;Y5IL]UU/Hr&&g[)iQb=k76YSDZsmsE%rMX=$PR:*O1<kLq5`qMb0eReXQ%K,D\`aVK+;CaNVe\*WM>DZ;@9e='aKk
2=K:GDi]d(b7"5Df[#K:3AY9?=mDR.IT6mY'_K&.%?c=)WX1DI%%sfFTZ#B!U[kDsEeZLZ">3#hlqqUWK_T;;,`qaCEQo'm;EF<:G:3$a5[sh%k0OjG;
6B(Uhh\KDlW3>bo?c[K.<;+aPr'<LoNNk_Ql7Xf<*ftD$5Hs+F#f-UQELd84hTH\')[BsIPAR_[1>hM+Uq`R^^2:G@&?Fo9aT*Y;-'FQ7J&003SX!Gud
tPk4$+g\6THfG6O*t.D61aIVrkYYP#IR)2(8jA*Q^J>>BmfA=)kHH?)@\8u+jOT^$Oo"O;>Jh$WW`^JI$QmjT<^mgIQOWH<g^mNrY?FDWldY=CO`)ljd
Q*O!b_$UoSd$n.TrmDjQ*_@&)-+6^?Sa=B.Fu+FOK_c-1gP.7dX`iL/@MIFd97TUcCeYYaj/FO-KQ20A<`&lr@jhHDUM@`6pd4WN#h!OaUpTH4I*5bBK
cJS>_O#C:X&HK</Jc:bmaZg>sfWQ%7VC0H\EKG/&U9;_n/NX^A,omf$:nphOF:f"`OFNAXU6)8EW=i/oTg9I5dWr%i6aO_-8h5qZELY[_TR0j*qYhm/t
,fO6<@<m.Id!*o7*%Op'jnd](7>\:=iX`k-$!):M!!C-B\OoP!M<`__heff>X4@V01h*B;n&*:a^Whsqj4$kW[hPRHs^?O9tL^s@&DjABi<S-4Fr^&pt
?.W@+4[?3Q@!m)O:u$jUY$F1re*T\n)tD=s0k(dm!`d<4h=^e4kuQCC"REu/.X<7?pZ=>.,0H$irba,IcisFY>EPkZC[ClAD%8&^bPL'B70)L?hpRhce
9cU$Zc$SVh%83Y79XYbR^pS]YS3GWVcE(seG.4fGl'h".jP,6H0(`CpV2]8$#RW;gU(`l5KY0ffN=oZT#jUm]cu3<='4502l8<&'[%kZC4k_sZkWEVI@
D@OCh9uK>Amq&e3p>;<4-7Ok93U'TcLV95Q(h/(cK?6g4V+*.sN"3=K0m"TgS?7"h>eslRY[EIl)h(V+VjnU7_Tu.Yo:L`+5d'0Rh,S\h:,unM4IT^<^
8>d`e09K'lPt[R/ZegYN_--C:Tn*S=@MHLoc;d>=#=+l.j<ic;lWm9ZdcPu($86%'hh-54Lq@Y5eVHZnjH[?E@)<QGX:8Zp;]A^X6Q/g/h%O&MLLEBb7
oG'd56e83%9LN_YD#EfGfDZ_eRqNb]Mlpa@+aCYJcJr^PiiE!fGID3(#@t?II[3=u/6[QH\Vp82V'ON>![>&L,Q1=X&AmMBiUArAu*DBG'#:J7f'Y+\4
.5``B.Q/%]V5HX&3@;?NhVQAlUZHpclABqC;/fJ+gf8AGj`jCrb/GB6;p'g^##A6&mC;UL^;srJM_"<fVBYss*bq?[\/[H!N9o]*]n2]jF;(CP7hc@kD
A6I$$tne_C5l),8@ueJbWUgdU'HFFP[)6W#e/a$X6!jiZ=f_\P?4Zc%hDLjG!/=pCOga1@s`aj_=Q-noZ\J.8g3aYd*Js=I/ih9s8;fW2m#A*JogDVGn
GEG#N'$#d2PVSfFFD._f%_k5OCUY]Z>uh#_%/oU[?O7OWGO@Vf,pBWlM]c)!lsm3W/cg^O,AZ5)/7`GN\/`kND^C[)G$hE`r`/^JBI\DuP1SI2E"rQl_
lqa)>>`JFZFg$msg`?U<IPc1,ClI=77:rE/%7h#f0a!T1Q]oA9\%(P[%"Z^SddNUCi5@AS=_^Zk04c[NL`A,d_A/,Dt>?-:][Dl\]L7O]]pQFA=#4%Fi
LB>r7nf$c(e4[O,-6,1nFQU*G*,5aXg2d:q'nU9'dbOa;W+OuOWme0PYqTZeP<fjl(H_4M"WpJMu]!3Qr<NU.$T\*]B/MNX(,hV7XA-nU^J5M$+VnicU
%tGqTJABuZJD9Z[i&s,fCJX+P.#01ImlOt^Z*X-YXlK$)D?j[ujd3<l#7d)Y_ZiThaOTn+Dmic?a7!.XLT4ZC$:5d6!ILatZ:@KqUV/;(a=ZE@U7f#->
\f#'_Q]%I.6(ED"Vr9^(?N1!^gmVb/63,CK9"b9mnKDc`?.JrKI-43p<eU$4eaXC-QrQnT1'TR+*6J)3.FOE"fq/63;OHWl\'%Er#hZ;S&Nig4Aoab>S
o4Ka.D9),GHsdErb9mqhf@+%fs50>Z/TPCZ=R6`$_BT?bss\Im@_&FY,osR,k""??TQj4Rl))DIc@)k<+^*]'bBjo*MkQY.kqQkO`f_qtELu#V_D@RkA
^pGr+-_gHiN4`!fQa$;cjT$.d[(+^6'20U_+*l.53%kJ8dMB#3!Pljf]d/u>9G+d80TV)#Ih.80dI!Q'44_rHu;Z_A$"0<i.s2&JV5fM8b+"2nl%"#t0
89_)/4W'XZE]50fFJ^<sBcC=]`.YK]T"jfUo(YQ*^f_pU-"@2#M[2%2'*aKC!<5<7IeL0HZWM"=iUpcaB8olYmAu+Yua8POJC[q)nNFu0Y@[)%J'Y$<C
:8/0(g,`7[2;*%d!sR:o/os9Fk&0F6BNFFQlf]aMT*\^'Kfm!B79r=!02a[KoG`;70O6A:;_P(_\"kL%KU(hLh$CT&GE4F)1f15>"LA0fE5hX)GaMGK.
=JGiZLQ:C$U$0S@7SrE;IlpKmmZk?J]J-2<2S4_CV5&R5h4S\#P!m"2cF]a..fFFG3*5epg1Ci$F[-L="*gbiCd.6!()Y(Xa?^5\XA]7gB8hu7g1$_%>
u@SN`aup6X)H4cu*#TGM."NUOB8/1TM0tR`a<e`%jh&:,/H!&?+&b/%DG_/1I$KQGP$+l&tYuMJqRIR4UM88q^+-dC1u%\ZDCVNCms2eAMJPNaX0"&D"
W+^Ge)2"Y/[VYZLltS`,]-Hcgi2<)<G7,`Y%Ijs)!<]$hbKqk#kgEpPkNgFBcka%eRkB_\c45"Y(<SpRfCp"4SNo;Y3-HZmcLKRXoK0NFFEo%+FTp.o8
W-4Qfe-,)YHs7&'qs*1r_ohk\c,^o:DpMW7De+(Prg"@IJ*\cu=N,gtiV-$tT(T;VC@.if5;[m:We/FNL)f[csWNTD&!4fiQ_mC7_&>PbTdsRHP<?r/&
-!Q>398uas*>I&RLYOY6Eeq9/OP"-.)pYfH?T_39<U]]@e^Y9HC:q*PXK5A[r-8fhZ.pU)S^rS)p]js\SPQ1"C93Z#e(6(+GDN9A-rCI+,#4FYoW!X/%
hLeY;XEf4=%*_XiXi_1"lD2_mHUD_X("ib?4sU`QX!"#6%W)&[gn4",?!4!0+<eMA:o\OF$[juPNoHWN#Yr(ZP^u<gAM2:<CpkGE8sN]:$jFj8m]J>fT
mma.P.Q*@[aE1m$P'IM%[D@74fh/nl5634W#TWRkH6RZ5HKp%!%]Yr&Fk^2UaI1Yhb/%JR93)H"4n3Ii)qaUkU,]YH4\>i'F<-(&pD;5gU-4Z\[OS?EE
etIF=s:N+*ZjW;BV9`UM5s/,,4DSttu2o[Z`KF]_W\D,t(!.=^FT-0#?(@87sbZQS?*Pp9%_C7NNMOmM$9b;;k3,`-O3AK`Ucd2$!(`(tQur8`lQ^\>=
r*G)k?*B4d;@I>0dHbYJ;Mbc=9<80YP$;*[D/&:.VQ<CJaY):/\7McfSc-"(_1KE#49U[32<]d!2Dq8uPp<!]<M0.T('3]\m2aCe2.rImnaXC`Ypg'^)
f!qDq<^G^r1O1GS4mdZRC1FfA22,:pHkeDOI9+NaWe9=!ZBKB'4d+,doTpkiCpOrYHaOirk"F4J,Xm#Q`+V=HkD]m5=_<S.#fea,;6BZ0;,+oe*2h18d
oRn)FEpG\pj/[=FXKfU(H/^$Zm(`70=@[%5MR+&V$^AOd>1ZZ@Q+PJm8;NgMPh2p@=o6W44:%0`WdeJ$nQ-5QWgZQaj5Srms$QU7?o)S`NXr-kkj$<ms
L@'k'!;ZcaieT1be;LnB%5)@2K\E58=Vj:'aKF@`7;oSfsp[KchEj/iefs=ET`,Bn(+$/`-YT`^us4jP3[3A]#(P)pUaNlc'ECRB=9Eo`_Pm_slne[FK
@W_R*'2d(0h<9M6_hcE,<I=O9?3>A$Ps3Ci;>l5",jXt2"d.id]X\28W"OsQiVh'gJY/*e#o$qsB#5`&]k)M24;nI*be4fbSOq/tiV]h;nLL(sG-'ec@
\@Y;g7Q)Ii#F/kh8*EU%Kckpk#Y(Gb%S'MJ<`eoq-OrUG'TjsEA[4,&f'K$f+15PS\q=4!3Gis5I4Xbd_Umn@^2"7?O*Ec0aU]'3?fNhHo-"QF7nPBOH
WW',7B/b2Cm8mOXH!,.oGZiif?f\MZU7hXB3$ZRIGfCrVQX*fA_=kX(k8ZOmeS0fi?Ig&[QD,D^h3"QbG<EN.gGVZdfmjdu00o7Y'N[7+d?:M:Y0SFIA
PB>D."V+BSgN)Efa(DsX5b(69Y7SI"*E8X`.n1DZ8XP*!hdE3m1uDO<@6;.-.EL"C<`&9Ud>i-Qg`FhNZ"f`f@fVeNXZ?=OgfNe&Z5A?rP<`([+l0QOf
$MPKCu@d4f.F)C4T4UQ$6j!?o7m-:.&S1=.'e'Y`<.#mNJsEl5W=@<[;4&@o0(*`S#DST!nN!lCNLoq#g=<(2#`"D^$9t:a<f0.FaHl:n/ShJh%o-F(O
K[MJKbO,C0%pbl?GL#7m=.#gUL!BJ?Il#M.J4K")g4.cI<u#]ode3UVbU2QDnVf#35Ag[4\JfDeWk\IFMtUN$u.7K\7,4Nc;]._>aL?qmM>+:-+C%Zn4
2/"8i(/U(!<nPM`4?Tkf.e.4,dXa;)CK/.g4arFC!/M$X"QSqjEbbLt,QUVDDLE_6@-u'W"W1lj5^:qYcC!tlU$&u,'F_-\Q2QR59hR*h&c#,N).F,Na
5$^MZp#$FsbRT&i_6.`7?Y7SG2bIiE<<fA&[p=m@_-ApkomVlu\a'oL?>*>EY#o[XU8.Rh^+K]pPdb%9acS.fe@8&3@0faOZG9k\+HAY33QI_)_n!h?/
^!K0#9iCmU^q4AL&MDARXo$-;"*O<R%N[.R+.kRK2]dnBM7)L%Dm>BD5"U>Z"&mlB$:k$bdTgT\_FcD.U4F.HK=#"nF:Xl-!bEK^^>K[)BRXl]?G#bNB
;XPCQ'[J%W*/ddrqb3V$DP0H:b/tlk>+`cQ-N$P>G:Fhl6G_e)rZ,HX-"m;(X=5a(UNeg4n.8B1e'>[O6kl'87G:G`?f>q61)b^VX1_g(.,S#=rl6cAL
O)AsD\=d2)i("&jkI4rg19r=n81"L>B_e./8UWbauM4&]jUC0eOMPP&`;NCTdlX\-'$As-(r;WRghR:4=siG:r"q.pfaA>m_HUuREj84ZR0aUS>HU0rN
RKit+1m#BgLK\m39n']`TOHh];2;YCQ9bIb,NLt@R:DWpaIAmhW=iM/J01m_I=,:[hd$A>K"n*$q(N2?fBV4N)rUlE=W*J"&Z&R0Mra@g:Qd&k"b&`?J
HR.?U+)R[hN-.<]DCr**fZ[RD'^]dSA4%O]YHl](29'pClkjg]\H\'W#kq,Z'MQIB$r0(ZeSo9.)NMmDo8[!qZIEK_A*UYPiA+n5K0W[Z=):\/Rr"AT)
_&(]EclYib9jM?fV_7RZ*7dmR!L,V/i$6T8FpP+;5lH^d7b.X)AkBOQB#t&*/%/;6tpb$.C.E^8f+L\S)$&WUo8u8:NhEFc,"JiW.a"8-P786Q$,02ae
39b6%(h]gCX'e?jlQ[Td7b7$CLBPHk$9C_:PK6s&M&$6ub;8H^aq]q!rReP<(`#RopQtq98Fk*rWtVa1'%s?p,E>fbht<TeiedYa-l>*:k7nI[%``6P\
_QL?bXI'hC#1n)@@LVL,5GfA6J0H0U)a2$LDr+1:g/G;[-D\)aj-@HX;Fikq&5m<#Vs4r7KLf?;#m9^P$;OcY^fEkTg`Ls]P<FT<HA`]4=&$DdD5T727
dRNMOXgS6Rm?2(BPoo>@aZcZ+`^S>Fa&*D=;kZn4BruK?*[**PZXTeDX_olm:3Rin]',sHZMr2EL@t%@$Ts*6t!7g520R%!cTUOcW3OP](U1q/T_IX"E
D<.e.AL@ADX\RA'2s(++Q<i(El)A@,gML'pZsnG(FFOa6&#4#4ajt,CUJmCk0#9,<[HRq_[<84R!9.hGf+INR-Djp_^qlT_V@a/P'!JRG*cbocMF\opB
I\-%)!7VJG3cuj044K_/Bj?8J#ktK_Iq&W9D[YgQa3L13?\C=([Uam3l!q.5jT.a'^@rX@i'.>jH.f1kJ4VXEpGLTVoJ`bYr[%"drEV4!47WMiuY6J?l
M'eqdTsZO.X0LXY8qi/sEo7A#Sl?]%MNs>N97UQNKmo90R#048>'df!5,NS!2m!J$aT7NRs*e5\2Buh6C*4XWf-<9iS;7^MB/2-*gYi[jeM+#o??m\0:
ES_e/AbJ5NZI)aZ@^TJ1%JH$Xl^(;?5ISmopD't@XFga]m>W6><T/Rr*_,%_(SA=/E43"b>MO/\-4PhJ[c*1jilF*qrti\5fVr.i1VVo`4gs/T6`F[0H
sfU)3&=;YQ-\$9j&SF:T&6<(TPUd-L!)eGbp0%m&O3,K44D7M"Q@.fi=VBToAh)ig)]I1^m];8[kL^_QLGp?7,URra787G-Xb%a:';9?q_CiFSMgUk.m
YiYkgj31,NBUMjc^M-MgeZ=1_@6iB/J6L.3)NN5^KjAJ>.qb+KG$QAZ<r?gnhH;ltd;h+54id4'f?asKB'=RU0!/0u7bV5)#MsL2rS@n-Vhr`@NQ$`dT
R5^JhuCRF-L^Hr`WR7Mfb90+:`=^N`eRQ-WE@!SCNTlqnX?j/(`1_,&"?I+Ys&5P$A?f-<sb@X54VpVLSZJEQ$$JdeVCZJ5IiFj#OLm^!J"K(<k#)88d
iSBZ8j,f2L5bpG\8.GD_Y9nEXNu"'P+J9]fYBZ5O::ml]SC#j36bVFtK8#k\HC)WZ[Nne-B<]dIHGc8im\0lJM-QMqdMH8UNG<UUOp&h2lcSn+/\[Onc
m6*\dFX<WIm\;be$RJp%-pX%-83]kL5NZH5TQ1!-692l=uVJ,UU\S:A&YJH$sF>:FBsa`/oOq^g>?.eE>0Z!:XbIm3JOa7%5"'>4pX0*NHq#iGJWnd`)
2C,[8^V[k<TRZbChgC!_Momj"Zp.c,/BM_'Apaq5%TrY_83*9jpV1S%h$i?)R3A;S>h,!R3g);a0ghLhsOpb8`o0Y%0]N4Kf51g'tZsFPo2M+,tC#VUO
8)6ZTDkLT(L-8K:e[B*;9A*3J=!VRQIIIV0Q%Xik9M+Bb[\kO*hI'6>Q/J-F<j8/Ee\[lFM:$+4eJgBB.+rJWj5;8Q%'luI6Nr8IKkk/]oVKPcOdUaAA
rYX65bu9*DWRb8ICm1if]c;`@SDS;5tT(-Wh^TY^@)S!h*l.+?qejB?ADh/a\JAO!VjjAn&&n\+Lu)8V/cY_;_(q"T::8ZMmC?@qSV9Q-Z9LDK9KB?%Z
er9#3><bhuC0,J$=.bJ)&"Ept,Mts0l9](kd7J+"?<0]oSP?;SO&r,f=]lr-U@-^BjR]V9Aq;'n,<QrM$'VX'^q`=Jser$S[.a5=(JS5n#W[fh2A!:H2
)LkTg!k>!PDaVGLH5SQsGo<3:P4anE%!fo)[nSqR_)='2gUWO8:1463[r&iHX!`b".+Jr6C'rX`5-H>*hD(!U3a<W6rEFO$>h1od39YeaJR5DVssV/@s
HYW3K;'ZHoUBq7c!0Ds2-mP'9PdIOT#f4(^OX%07][I&Gcb7%&dlt4>;;su%GpWte''6#A[r_5:s'q`p_q1oroZAjr#fBb=6RRH_''\OD<RG0c4JB]+-
+`8usZYTig"9]Mll6->#?2g4eUjQA=De&j.1CuT9difGD@<2_hR@;>?&]SS2<p9co*he-N3N0$nQe`RO\pCO8Ylb#!Ch?2Lb/C4=e#o3T8MZS#`U#Dl9
#9[i%H]^Pk'D<jEOqB[MTY!;_?(0!dOM#H;?g<4a`DDtljKsQ._aB\V]Zt=0MbG<nO#hA>)C)8mZO>3M=C'S8N5AY?P3rh58Sf!S?Be7XBA)V=l_>&FH
m=b>_t07,k_Y`-8=GD]Dt.g53=nVad3@]YY5G4p+:,oRRh+YqQijp&![fJ49;-k301Ed(XpTa2du5A+di7F$BtZOebNcSOY95[9=1`D&0uScDh^2(9Hu
c7e&@@t.iQT?0@1S^Wa*gP^1u=+W2t`X0.&0jVi/Ruc)>5F0+rc\O+9PJFH/]PJ-Nm6%V*D?7c].)S_"E+6DE1MLe<Cmb*fntre=ae(<BRbkaNY'7gu\
42.'s+TV4D5J7Y:7YuJrm\JKWZ61G/PP8-?$Cj8AXCE\W@b3@m$amk9f!=J'&7H3/bkt#_h#%Y:?&Lf[UA-cTp!HO<\P'/t3To]'RR/cpE[Kc4"Us:Qb
\Y^EOpS:hCSQ+l'$t&b8/,b-+q=XSf]9AY-jU%41U=)3g./DA\%*A.i`$:gbUnIcbhV?p&W_%&s6Y5_(D^#@l9PLX'*_Esm$>'h']&aD;npQ6Js.Q@7C
[!=&9j(JA5%&<niL^FLFD\[mT<*m"rgdNe$69MRH'T<WB`:E\"-a@Z!Q?Y0QDVcW<aGW>CRi$XnbQ+P0RIqm?eh7;_KhlhS)JM[`qc:6jd*=d^33.o4#
UGQ??pSPnQI.S/-QB@]O'Y^UG[fC"U-?qD]*I_j!@oYNO-[O?QCK.HiEU'U$38`79#%M^\0>t@OGaJ.m&]@6U%]pGnu@q]j;(/f);FA-t/0P(f'U#\]h
5>mnj(h),(_/.<5Sm="tiXVG>Q>U>^XMW>T</kRqfr#t#YV/W\SMEB`]6(Xq@0SOb!0cX0KX(j6s&ZqS#Vg]GhGFV>BOX/hKl<p'ZjoX_@/;B>ne/g0=
8/P#S;LI>F523:pG^0\"oaOHkY6.kr'pDH&H%Wq+W\j>REOKW,IU*t;0&U-&:lpng&1X(OK0/?(=VWM?@`gUm_5/@u3=)4JmDX=&<K;'6)S/5s/Ps3LU
^T*de_*[fnI"CbgYOC?1[1)H/p>raUXBQf)9qbUHF#:0#0*Xs&%?k[J!F+;*rQ\2PRe"!@,Eh:I8InQEkqtKArZm_*fdhJSXRnp-j5uq=6@EI]6Z5h4Y
[=ce52m;uhJ@FCd$hip#t%ARXXS.I/f+:fHAAi7[=`"5>2M\LGfUgJd5=jS#8uc)&ZA^m1\1C<:!LPgqAK2Od108%kQ'4V746/D1>2U=rL%#IKm+nYpY
NZ2GBd-m`q77AZbq-c#f(N[lX/e4gLY_;m#jcA;"I7CfQL[,Ap7ejl9MDH!O7m6Pc&0s$j=i!50>@kMd)*'8\6jfL5uec<.\2=j,E!e)O1\)(:ba(=-s
/oYQBmE<k@]'I4I6<!CDXn[YF:E]Ecb3K(Es*jHEiKCNW4**!jau?@L9SVo0l$\;d=2FD%0C)&>l]EIAHu!$T,"abQphpm/5g/ECtnZJ3MCe)kIUr`Li
1R:d9/:\V5W[7T!kPTOsZX>k5^LoKH\KI%/u"D>o[=pb&rg;pCrnj"uP4kHj?-'YCKSrGhUiVNC#?m"Z1g?1!n>hs^0.YuF%h*6h9[>@*QeKm8<k,?1:
CID$!hUPr/,Z,[#PCr7G*E8]WS;'4,D/(,*;k"adM7-!3mHHl05:B)32KXYZH0Ud/OCUUD%DFU:2\*t]X4]Q*#SlTDX#*)@mFFfnPSS#eMNDH-nGooQY
i>"Ub_OC3O]#d@U!EK#aJ_*:I-EiZ(qQL/%-1WjUferI)1qHJSfc)B?fS>=_elYa3aidO1m7YQr?d[pcs\o1\J55kHW]hE0qMlG*'l*Jm+2WtNa<t/6g
b$eXgdop&qebUn5L$kQ:4ZaZ57;ZkhbX_>n:"<m890F<?pIN0o3MKp2T9=da#$4o-GBTMYEn-9$bWlV=MkqIhE&$+;L#0jn1^-fd^*-cU3,>Hq"R;onp
ZD7%(W]L,)b6$&GFH5^-2=+tKT7XR?;Up3^J?dn[pE+>26tLb4u14YChB9$j*Hm]!/.PB#6)1AJ!JE-1UIpuFF$X]Dof)`td8j.\nXDi2![6OCOfd6T[
Qf`nOH#p<J3#B2$Lpa+&%pt<>)!sY'nq#W@o\muY#PhHgaA6gX5I[![`1&!pGb=H`h[*VA7P];I'g?V44J`LUOJqLF(Uo2Zd/]!)f8ZWG=9m)F#:)"b_
7g_Ga<>FV4^Uq"]9^m=qd8^:*ht=D5U`'PpQW'B'K)T;>mUPee3$'pKF3QF?[p.Qom>Q>,QgKuVoMt']d!r5hR&6UsnGG3k8@8TIJ7n/m"^\0dk?CV:2
D,oT:D43o:BV--$D1`gQ7iX$SW2f.;AI&rFT4dS=%GWfc_j7-/rnMsMH@q$260hn$])e<*&lHL8aAH&Wln%=$RR5&C]m7U#BGb8m`N]8mC0E2]i\*!`f
l+"g*,4.lq)s[5<>,2@I-ro!hJAJJMP6PTSdHL/]]PJ0/O&j.uOngPRa<K>c)%P(Q>NXqIF^@eGk$u(Z2[dB%"$J(rJK/kQ9/E,@>ga]u55IGWO`4hn>
Pt/d.eCNUdgAW*Z1Qk$Wet<W2ss?iP'EB`dZKrdXrds,V)8I;4Q19$JMdSIUR*3&A7gWdbPErhqqMZcAsQ)E;\F,+54sXF*G@')[^f[^F@0MKRR^,]Y$
nlWIYqB/!_Z=\g&S]']H602:M-T1`iT.$pcA?VT#jEn-uG^FN+<)"k\$\A0RnHq-`LH5N?(_hm'25t&70Zu6>Q2hC%3L4%fR#<3]K&;Hl-TLQi'M?RO=
s'9g6&"9:8^Tj(_=jsVnS`kW5>YQh>fhCO#6rBsWJr+5tC%\kr=BO<AQJmF<a:qHn7Sg(L'.AhB`%"<"H.:b1"':[f&;[K[!UE:r>G_lL2L*YWc>RH[!
7J!,"AFN&3d05/S:bR5Os_t&'"9C/]93GEV7%<q0Q\#ufr\5J/!.U>1qoaVl3;"si#6+3A1>qGcALCW#WY-Ld(MD'n+SoGmg"2fYOrb3rbLi7$rBi2-s
C(W2nlJB&&X"lT9;(;basl\Ob$^FB-:jqpu2[?Y$mq*$QKP;f-5<M,?JFQTY(b>P"HN%UlnQ1=/Z;hXp(:TlRfkbqOYG<:h%W8V3Dn7G-+F-nWFm0-_3
fmN<FMp>!T6V-P)&GWX/8IcG//Dh556Ra5sbo3.9kir$HDRVflb?:%RKbV8j#B<k"utbd]j,alb@^&2tMF[MNT+:RcA4705HSViZMl()Edi2170iaWnZ
=BAATR+02[L*r,VH@KVr(WSkVAB;XKK<&ob-n&bGUorUbdo9?]f;VC"\]!=ok'*)nsEOf?"R^nPu_sP*NR`mqF>EZdj;,in50\92C]dt4pBi4$cgb,8f
NWJa2<-5IK)]NRm>IKM3IaCgAJELK0aMk^FhV^`4M6:`PPgb75\X?-R;gW2NJuaeLd2C$Rd+fnG:Ips49Ge0n$5ELfKt>Xa,nnWk/cP;,=O;jI_ZOr^3
OXLf:`UgOR$m9Y:i3eAEj;V#\/#s8hB8d7!X.+ANk.Y!0EUS$W#=15+TlWl`hS-S=5%]\iM'@1<[h6IIE!<]MmUQ%(L]1.-GK6%o6XR1Ac<Jg42\&rWR
Yh\4XC(Egddu/3iRZ+"7fthe</BE7@"@F5`LS<L<Lie2Nus]msF,]_YVXE$IrE+O1eM;Ji`+XN'gbsO"..KO)!PTJa/TFEO)[:g.F=0,(W#[Hh'n/_It
U$Y9.E!6=Lp13!^rm'al(5<3bsr/N<o+:;pZ:1iXnc30CRV7i[gpf;AY0#]9rc5&N]UVD9^u&(>gHSrWEaKSc/#U1KNA3/pYbFc*id+$Y>KOWAQOUglD
N=8':14pq]L(C1K/-EuME&XeZ`JY?I`>[[cjD)*,<?]9csLUd#Nh]6BcK/NVE1TY$n.$W%gJk6a<Z-:5R;3kPD->9B7)5=^"_Oa-+>)=k5$P2R8:lOL^
L?DG[]F6*CTOh6,]YlMPGJG%#;)f;-s7!gYU+oD?!LUb#MD/\R.UihJRrh"$916kg.k9!@qoiPQmZXn,Z&$sR>5PP2gML<L,q"9/cp)fn"H)1)QK>H*h
M2&j2X33^J)mV?*dh+$B1<Ye(bQ'mCCEP:(lkn4?fWBFm\I!'+Hfs."4)Skk%4o@@SVRE@g[@%)Ld`5aj/4j4.ft[krulc7e\"`_qo;u^IR"qRFn3C=K
m02VPCTL)HeYH/1O1F0?j6"cr7dhiFH>E;gg9:,#*`<8N';b:lZ02J1"8K*c;]o06o:$r=EAY7>rH2"J^WAdS6D,<F.'tP3q]NfbaQ=nl=qd%X"P8Ml6
p%]P6_s"X&&g[#X@YEjnDUOA/VcW1'1Jri1rT0NO8ei8knUdc.-5Urr)IDi:&h:)5t9bOAVS+n>\d[**'T8/`$t2A6)n9nZ,#M(WrM!#&s^H#uMZ&]Jj
?R87_2D$c(D!k4&sb7_bdGYj4'Wn2KVAJ^\QgX81.+pS&:O1u\0OXb._Blj7i.R0DN6/o*cjgcK/'\k$fFXXP&q%09S#M+_i@!K3Ms4dAF%BQS\J:_I?
oLVBuKne5Njqd"t1f:MD2_8aYQ&8^9%;uU3@fP1dR#@:6Jk3gP9)Ock_&E2\pBG:dR]XY_H9GG#l8iTEmOT"If$<HReMQKgO6s9KPCoKVIrp)7-RmWdm
",0mr:?ZnrsqV;(u-<tSElT6Q^\<Ync#3L&kS@biH9Gb!-5Q&TL(6=e5ER[BXLP7A^LI<p86%IL4T.mE@<9J:Y1jNA+Y&H3jV+e4T]qSeksGe.N]bnYk
-)"n2Mngoaaf(^3t-Ol:9`oaeKat=1A30-e&@(,d'Ws<%E6>FF4?om!i$;ip2V-Tm3Esi'q+L%mV99iVAu8LR0@n^RQYMhu<Jerp?ohgY`#,^]3])s2X
$rqHs9rfDkG\J,O;8qs4:D2q$le#=h:O)(2h?4a`TiDl4e`b"$nBDC*Q@0>Gl";V?.q:h4+k6TQ,YMCa]M<Q&=1g9:`ikh=/l`K?"R^407gMKC6IQud[
P,:gtX_jl"daAIPZSKlOK<Ykj;;TQj#,U4U,KbCYo.\Gd"0t0gI^tY(JRmcj66etQgKn3Z)VdMZd<]?cQj5JhD-&sn=XBJ$D["XUiq13@<pg$:"b!WM<
eHJ@)Un^"5UtV6tj?T:h=t/E5a&n*Xn>*6r9Kt+fR:`2BA$u48`<*%X((*mr*XmIsD-ZsXDTluPTom&OI"$B2.+R]AdY!bDZSs6b:D;?(*]#8KRO@u@f
X0Ki`d7BK%b`=[mi,dK'p([;5r:BhCP:b%(#G?V)a!M=*[ET4Fq(R%R;4RrdBQQ^O%'9T$T9^C>/Fp'KgI%5P#?66eUCc>'/kf9ccrW,@7_(^?/jA_*(
^Z^Q;(9'3=3OhFAgHfZc(u)RRh[H?Vs8X'>(8*.W&Cj:8RHkqWRrHqPg>acZl^di/I8'h2Lrlb/'!6)`t^*l!24'a@;at^oe;H^fpaXCSCkHP42rc=Qc
5/Z78j>dZZ&$bN,?+E5G2Z>*ZoH5Z43]4Lq:(-rGZO\4"D;,/IL?d8Ee7!J.\u1]b"$IIo?[j)^FR\:i0SCq7c%aS2U2Mn.&h,/"iA\Vr2Bq;eY7[I?q
ERS?n'838)7H"`J]\1HP5X\G8nfnsPH&PAACDrN9JWc#('EV:#8=5Rt[RI#72GO_5Q]_Cj(hYUTeW206mdK.04X=C=06PGXe!GtO4qeekQ:hH#OCcOh3
\Wbj1GQ(kqDKdK&^)25$h+hV/_"+c*#fbhV@<hgK[gW,br)sVT^L`49O*f-R$-;lfEQMVLXqBl@OY,I'UeO3lS3+g%m!j[@[6%`A^A-Eg>A;fn1o6dVf
L%\-Y#c34QDB7-A#>Pt]HtPEUIKqWak2d(RZLGP!,pgPH)<?ELJNtGl.H0rhH`9!^+ZO(95.<sd.igE8>Nn1A'k4$SHcV6]oXY+/=%1u8<(.pTHB).G%
iN=pNt(PKU+dsXX?_rn<,):7M0&qcJDHu)VJtVgbX3PQr1;i8H^e*J;8l'lqNeIkRDp>b*>rkTk[b+K7$fp/eb2NRX/'on$\5Hq61*gMI$tjA)GeXQZG
o[c_Oq<7C=6A\`V5_Xu_MZaQHOV<*a57WNW=@7k/ff$5eVk"Bg@OfH(NWe'T(),"`C#D9pg4f'GRn]&,1FpO'$&$BIi,/,#kiPHT"G#l8,X$8BC>)OFc
&+j.='U/)Lu.=DV$kr,$R#@);8,3O"6Q).CG#,S>k;k9HHhQe9^OQtn**pY;upQtLI]Cj$$rgE1V=Bb,m\?,q9+ec/C)jNTVKaonD)6PVN9h#\&g;FGd
]KU?=Y^u!dTgeP8m_NMmD'm-1)Oh_)BgBt&GQ48!L$d$!QqG>KpLW+L!:gdCg/,"ICX;T$1p+BRlaa*I_)[cuCr7Lh;$`fedFa,Y5%e7YP>:<(YV+?A`
O(<m]66hUO62'%aB;,:o8Jmp[R/Ir")Aq+BCa6H-5JSR8":R=jY;R%GfS)\<N,aG",AotOA/0Xr#4h@AiT_r&;<#MRbV23g9CDnX'ajSP;D9;BE'JWA%
fG'*!i`/?*@)R<CLPN-W.]Qr:^-.=+42LJ4EIa[#giY\&+Q!5=#TsUC.AXK(u2mG"B]5_EY]jA/?46IigW.:E+cW_XBjVYm8,>EW=kfj_BqVjn>$B5Fo
JOr6l_mrVU?uIJA6jiWo70jTee$V^fCQ/757&i<@G/Ep*=>-h?0jEB!HlrHLQt0E(Z;jKJLVX2nZCn^g&&r:lc&s,.tK)u6slr8#&0E"1X/r>S1>KU(<
/pEJN";)Z!`nk+<1]C:e@%Xp>>+9ukPVTX,?m=*P[1J24HL^3rR-WK-:55]E-#sB,sAB7c>Z&2i+OdHC4G<r\rT`-,SXk5K>,fH9-p>p^=IGdV%f"Prj
T&4C7mJW:Li$0`1$U13/I[Xah.BLq&f'"rtcB:&rG_+dHp@n9l*A+PZZu0Mpmg70Bk0jb$7Bn9JGK.(H_MIL0*h]o+%J^nlfMoi,4fW^EcU&Zocf<'u(
:eHaGoLl[XK9F[BsYH1h,h!<3P()NQf^$0,XkJIl=NN]4jhF5/*]R*B7*@?QZ.pgY?US-Y%s3bgpDnRkVZ+q5SPJ#>5mGAl[u'(K!eE=[>$4[8K.mWLg
+.;W9mj)JES7fn>\E?3^%f@,bl$jNo#co?ZJBbO8W/Lo-F$ZJtK5UrsX@jNr@T!o1eQn_U#]rs!RU;0)#=4qtEPiLjaW9:t7*)Umj9S.H$U#5*%^*Dq9
"5K'8F%^;b@$$gutM%IE6USR"s>2RqX%^;)kWO&3c',DNU>[LJVEbJWGhnmHaE4B*BdJ#n4$EE`/+/4Y=u@;-a:S'>hooHM,8,@*R3Bp/7*8g34m5Lr#
,f[3RkrrIh<hVe'''
	exec(zlib.decompress(base64.a85decode(_SRC_B85)).decode("utf-8"), multiCMD.__dict__)

version='0.55'
__version__ = version

# -s runs for hours, often into a log: don't let output sit in a buffer.
print = functools.partial(print, flush=True)

EXIT_OK = 0        # healthy
EXIT_PROBLEMS = 1  # device errors, scrub errors, missing devices, or a filesystem forced read-only after an error
EXIT_FAILURE = 2   # could not check: no mounts, unreadable filesystem, a scrub status or device stats that could not
                   # be read, a scrub that did not complete, an unreadable /proc/self/mountinfo or a filesystem that could
                   # not be asked whether it was forced read-only, no root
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
    character that is not printable (a line break, one that is not UTF-8) is written as \\n, \\x1b or \\udcff. The colours
    stay."""
    return ''.join(part if i % 2 else ''.join(c if c.isprintable() else c.encode('unicode_escape').decode() for c in part)
                   for i, part in enumerate(_COLOR_RX.split(text)))

CLEAR_SCREEN = "\033[H\033[J"
EVENT_LINES = 10

class Screen:
    """Prints status tables. With redraw (-s on a terminal) each table replaces the previous one and
    recent messages stay listed under it; otherwise everything is appended, which suits logs."""

    def __init__(self, redraw):
        self.redraw = redraw
        self.events = []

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
        # --version asks nothing of a mount: `filesystem show` also fails where another filesystem lies over the first one.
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
    mounts = find_btrfs_mounts()
    return bool(mounts) and subprocess.call([sudo, 'btrfs', 'filesystem', 'show', mounts[0]],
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

PROC_MOUNTS = '/proc/self/mounts'
_MOUNT_ESCAPE_RX = re.compile(r'\\([0-7]{3})')

def read_proc_mounts(path=PROC_MOUNTS):
    try:
        with open(path, encoding='utf-8', errors='surrogateescape', newline='\n') as f:
            return [line.rstrip('\n') for line in f]
    except OSError as e:
        print(f"{RED}Could not read {path}: {e}{RESET}")
        return []

def parse_proc_mounts(lines):
    # The kernel octal-escapes space, tab, newline and backslash in mountpoints (e.g. \040), and no other white space or
    # line end (U+00A0, U+3000, U+0085, a carriage return): a line is split at ' ' and the file at '\n' only.
    mounts = []
    for line in lines:
        fields = line.split(' ')
        if len(fields) >= 3 and fields[2] == 'btrfs':
            mounts.append(_MOUNT_ESCAPE_RX.sub(lambda m: chr(int(m.group(1), 8)), fields[1]))
    return mounts

def find_btrfs_mounts():
    """Sorted btrfs mountpoints."""
    return sorted(set(parse_proc_mounts(read_proc_mounts())))

# mountinfo keeps apart what /proc/self/mounts and statvfs() merge: a mount's own ro/rw (MNT_READONLY), before
# the " - ", and its filesystem's (the superblock's), after the type and source. btrfs sets only the superblock
# read-only when it aborts a transaction after an error ("forced readonly"), so its mounts keep rw. A mount -o ro
# is ro in both. fs/proc_namespace.c show_mountinfo, the same in 3.10 (EL7) and 4.18 (EL8).
PROC_MOUNTINFO = '/proc/self/mountinfo'

def read_mountinfo(path=PROC_MOUNTINFO):
    """The lines of mountinfo, or None if it can't be read."""
    try:
        with open(path, encoding='utf-8', errors='surrogateescape', newline='\n') as f:
            return [line.rstrip('\n') for line in f]
    except OSError:
        return None

def parse_forced_read_only(lines):
    """btrfs mountpoints mounted read-write on a filesystem that is read-only."""
    forced = set()
    for line in lines:
        fields = line.split(' ')
        try:
            # Fields 7 on are optional tags (shared:1, master:2, ...) up to "-": then type, source, its options.
            dash = fields.index('-', 6)
            fstype, super_options = fields[dash + 1], fields[dash + 3].split(',')
        except (ValueError, IndexError):
            continue
        if fstype == 'btrfs' and fields[5].split(',')[0] == 'rw' and super_options[0] == 'ro':
            forced.add(_MOUNT_ESCAPE_RX.sub(lambda m: chr(int(m.group(1), 8)), fields[4]))
    return forced

def forced_read_only_mounts():
    """parse_forced_read_only() of this process's mountinfo, or None if it could not be read."""
    lines = read_mountinfo()
    return None if lines is None else parse_forced_read_only(lines)

# A mount that is read-write on a read-only filesystem is forced only if btrfs says so: `mount -o remount,ro` of
# one mount of several leaves the others looking the same in mountinfo. BTRFS_IOC_START_SYNC (_IOR(0x94, 24, __u64))
# starts a commit of the running transaction without waiting for it. A filesystem in btrfs's error state refuses
# every transaction with EROFS (join_transaction, v3.10 and master); a filesystem read-only by a remount has no
# transaction to commit and returns success. Measured on EL7 (3.10.0-1160.119.1): forced EROFS; a mount beside a remount,
# and `-o ro`, success. Decided by the errno only. Never asked of a filesystem that only reads mounted read-only: from
# kernel 6.5 on the call first deletes the inodes a crash left orphaned (btrfs_orphan_cleanup, which does not look whether
# the filesystem is read-only; from the source, v6.5 to v6.12), so there it would write to one mounted `-o ro`.
BTRFS_IOC_START_SYNC = 0x80089418
UNTOLD = "untold"  # a forced-state value: a candidate that the ioctl could not tell about

def start_sync_errno(mount):
    """0 if BTRFS_IOC_START_SYNC on mount succeeds, else its errno (that of open() if mount can't be opened)."""
    try:
        fd = os.open(mount, os.O_RDONLY | os.O_DIRECTORY)
    except OSError as e:
        return e.errno or errno.EIO
    try:
        fcntl.ioctl(fd, BTRFS_IOC_START_SYNC, bytearray(8))
        return 0
    except OSError as e:
        return e.errno or errno.EIO
    finally:
        os.close(fd)

def forced_state(fs, candidates):
    """Whether filesystem fs is forced read-only: True, False, or UNTOLD. candidates: the mountpoints that read
    read-write on a read-only filesystem. The ioctl answers for the whole filesystem, so the first definite answer
    decides: the candidates are asked first, then its other mounts (one may not open for this user: a mode 700
    root gives EACCES while another mount answers)."""
    asked = [m for m in fs['mounts'] if m in candidates]
    if not asked:
        return False
    for mount in asked + [m for m in fs['mounts'] if m not in candidates]:
        error = start_sync_errno(mount)
        if error == errno.EROFS:
            return True
        if error == 0:
            return False
    return UNTOLD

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

def still_mounted(fs):
    """fs with those of its mounts that still hold it: mounted, and not another filesystem by now. -w and -s can run for
    hours: at a mount point unmounted meanwhile, a btrfs it lies in (the root filesystem) would answer in fs's name, and be
    scrubbed for it. Where the kernel can't be asked which filesystem a mount holds, it is kept: the commands tell."""
    mounted = find_btrfs_mounts()
    def holds_it(mount):
        info = kernel_fs_info(mount)
        return info is None or fs['uuid'] in (None, info[0])
    return dict(fs, mounts=[mount for mount in fs['mounts'] if mount in mounted and holds_it(mount)])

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
NOT_MOUNTED = Reading(False, None, [], 0, {}, [], [], False, True, 'no longer mounted', None)  # see still_mounted()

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
    """Group mountpoints into filesystems by UUID: [{'uuid': str | None, 'mounts': [...]}].

    Subvolume mounts of one filesystem share its UUID, and status and scrub are per filesystem. The UUID is the kernel's
    own fsid (kernel_fs_info: no btrfs command, so nothing there can abort or be refused). `btrfs filesystem show` is
    asked only for a mount the kernel can't be asked about (it does not open for this user, or what opens there is not
    btrfs), in one batch, and a reply with no filesystem in it is read again once where it is btrfs's (_show_answered:
    as root any, behind the per-command sudo fallback one of a btrfs that was killed), the second reply kept: on EL7,
    btrfs-progs 4.9.1 aborts in some while devices are added and removed with no pause between, and the mount would
    make a filesystem of its own, a second row and a second scrub of it. A mount whose UUID can't be read stays on its
    own (uuid None)."""
    mounts = list(mounts)
    uuids = [(kernel_fs_info(mount) or (None,))[0] for mount in mounts]
    asked = [i for i, uuid in enumerate(uuids) if uuid is None]
    if asked:
        shows = list(execute_commands([["btrfs", "filesystem", "show", mounts[i]] for i in asked]))
        again = [n for n, show in enumerate(shows) if _show_answered(show) and not _has_filesystem(show)]
        if again:
            for n, show in zip(again, execute_commands([["btrfs", "filesystem", "show", mounts[asked[n]]] for n in again])):
                shows[n] = show
        for i, show in zip(asked, shows):
            uuid = parse_show_uuid(show)
            uuids[i] = uuid
    filesystems = []
    by_uuid = {}
    for mount, uuid in zip(mounts, uuids):
        if uuid is not None and uuid in by_uuid:
            by_uuid[uuid]['mounts'].append(mount)
            continue
        fs = {'uuid': uuid, 'mounts': [mount]}
        filesystems.append(fs)
        if uuid is not None:
            by_uuid[uuid] = fs
    for fs in filesystems:
        fs['mounts'].sort()
    # Stable order for the table and the scrub queue.
    filesystems.sort(key=lambda fs: fs['mounts'][0])
    return filesystems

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
    One with no filesystem in it that is btrfs's is read again once, at discovery (discover_filesystems, which asks show
    only for a mount the kernel can't be asked about) and in each read (poll_filesystems: as root only for a filesystem
    no mount of which the kernel can be asked about; behind the per-command sudo fallback, always)."""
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

        if now - scrub_time_epoch < cutoff_seconds:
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
    _fs, reading, _scrub, _forced, kernel = entry
    return bool(reading.answered and (
        not reading.shown or reading.missing or (kernel is not None and kernel[0]) or not reading.counters_only))

def _kernel_counts_more(entry):
    """Whether EL7's count (num_devices less its list; not where the kernel has devinfo/) has more devices missing than
    the reading."""
    kernel = entry[4]
    return kernel is not None and not kernel[2] and kernel[0] > entry[1].missing

def poll_once(filesystems):
    """[(fs, reading, scrub_status, forced, kernel)] for every filesystem. reading: a Reading from the kernel where
    statbtrfs runs as root and a mount of the filesystem answers (read_kernel_reading: no btrfs command for it), else
    from `btrfs filesystem show` and `btrfs device stats` of its first mount (command_reading). `btrfs scrub status` runs
    for every filesystem; the commands run in one parallel batch. forced: whether btrfs forced it read-only after an
    error (None: mountinfo could not be read; UNTOLD: it looks so in mountinfo and the check could not confirm it).
    kernel: read_kernel_devices(). Nothing is asked of a mount point that no longer holds the filesystem, and with none
    left the reading is NOT_MOUNTED."""
    asked = [still_mounted(fs) for fs in filesystems]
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
    forced = forced_read_only_mounts()  # after the commands: as new as they are
    polled = []
    for fs, mounted, reading in zip(filesystems, asked, readings):
        if reading is NOT_MOUNTED:
            polled.append((fs, reading, [], False, None))
            continue
        if reading is None:
            reading = command_reading(next(outputs), next(outputs))
        polled.append((fs, reading, next(outputs), None if forced is None else forced_state(mounted, forced),
                       read_kernel_devices(mounted)))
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
    a scrub status or device stats, of every device, that could not be read, a scrub that did not complete, mountinfo
    unreadable, a forced read-only state that could not be told), notes to show with the table, and the parsed scrub
    status per first mountpoint. A list of problems or failures is true when it holds one.
    A device is missing as the reading (a Reading: the kernel's, or `btrfs filesystem show`'s) or the kernel's count
    (polled's last element, read_kernel_devices()) says, whichever says more. A device kept no counters of (ENODEV,
    "No such device") has none to show: a note, not a failed read; a device stats query that failed otherwise is a
    failed read. When no device has counters, no counter was read at all: a failed read, exit 2 (a row of N/A and what
    was said as the reason), as in 0.46; but a missing device is a problem too, and exit_code puts a problem before a
    failure: exit 1, with its row."""
    rows, running, notes = [], [], []
    scrubs = {}
    problems, failures = [], []
    unchecked = False  # mountinfo could not be read: no forced read-only state was checked
    untold = []     # filesystems that look forced read-only, which the check could not confirm
    for fs, reading, scrub_output, forced, kernel in polled:
        missing = reading.missing
        mounts = ', '.join(fs['mounts'])
        first = fs['mounts'][0]
        # Whether it was forced read-only does not depend on the reading: apply it to every filesystem.
        if forced is True:
            problems.append(first)
            notes.append(f"{RED}{mounts}: read-only, though mounted read-write, so it takes no writes: btrfs does this "
                         f"after an error (\"forced readonly\" in `dmesg`). Once the cause is fixed, unmount and mount "
                         f"it again, or reboot: btrfs refuses a remount read-write after an error.{RESET}")
        elif forced is None:
            unchecked = True
            failures.append(first)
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
                         f"`{' '.join(scrub_command('resume', scrub_mount(fs)))}`.{RESET}")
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
    if unchecked:
        # One text for the run (merge_status drops a repeat): the unreadable file is one fact, not one per filesystem.
        notes.append(f"{YELLOW}Could not read {PROC_MOUNTINFO}: not checked whether a filesystem was forced "
                     f"read-only.{RESET}")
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

def scrub_mount(fs):
    """The mount of filesystem fs to run scrub start|resume through: the first that is not read-only, as a
    read-only scrub repairs nothing, and the first of all (so `-r`) only when every mount is read-only. The first
    mount stays the filesystem's identity for status, holds and the summary."""
    return next((mount for mount in fs['mounts'] if not is_read_only(mount)), fs['mounts'][0])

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
            mounted = still_mounted(fs)
            if not mounted['mounts']:
                state, message = 'failed', NOT_MOUNTED.show_said
            elif forced_state(mounted, forced_read_only_mounts() or set()) is True:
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
            screen.show(status_table(status.rows), status.notes)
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
        screen.show(status_table(status.rows), status.notes)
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
            screen.show(status_table(status.rows), status.notes)
            if not status.running and not held:
                # The filesystems -d skipped are checked again: the run may have lasted hours.
                skipped, changed = recheck_skipped(skipped_filesystems, skipped)
                if changed:
                    status = merge_status(kept, skipped)
                    screen.show(status_table(status.rows), status.notes)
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
               "2 the check failed (no btrfs mount, or a pattern that matches none, an unreadable filesystem, a scrub status or device stats that "
               "could not be read, a scrub that did not complete or left no record, an unreadable /proc/self/mountinfo, or a filesystem that could "
               "not be asked whether it was forced read-only, no root); 130 interrupted; "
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
    try:
        return run()
    except KeyboardInterrupt:  # outside -s / -w, whose own handlers catch first
        return EXIT_INTERRUPTED
    except BrokenPipeError:
        # The reader went away (e.g. `statbtrfs | head`). Point stdout at devnull so the
        # interpreter's exit-time flush doesn't raise a second BrokenPipeError.
        try:
            devnull = os.open(os.devnull, os.O_WRONLY)
            os.dup2(devnull, sys.stdout.fileno())
        except (OSError, ValueError):
            pass
        return EXIT_PIPE_CLOSED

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
    filesystems = select_filesystems(discovered, args.pattern)
    if not discovered:
        print(f"{RED}No Btrfs mounts found.{RESET}")
        return EXIT_FAILURE
    unmatched = [pattern for pattern in args.pattern if not select_filesystems(discovered, [pattern])]
    if not unmatched:
        return run_on(filesystems, args, screen)
    # one that is not mounted, or a typo: it was asked for and nothing is checked for it, which is not "healthy"
    note = one_line(f"{RED}Not checked: no btrfs mount matches {', '.join(unmatched)}.{RESET}")
    if not filesystems:
        print(note)
        return EXIT_FAILURE
    if args.scrub or args.watch:
        screen.event(note)  # hours before the end
    code = run_on(filesystems, args, screen)
    print(note)
    return code or EXIT_FAILURE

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
            screen.show(status_table(skipped_status.rows), skipped_status.notes)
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
    screen.show(status_table(status.rows), status.notes)
    return exit_code(status.problems, status.failures)

if __name__ == "__main__":
    sys.exit(main())
