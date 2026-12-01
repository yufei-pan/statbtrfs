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
import subprocess
import tempfile
from collections import namedtuple
from datetime import datetime
try:
	import multiCMD  # type: ignore
	if tuple(int(x) for x in multiCMD.version.split('.')) < (1, 75):
		raise ImportError('multiCMD too old')
except Exception:
	import sys,types,base64,zlib   # noqa: E401
	multiCMD = types.ModuleType("multiCMD")
	sys.modules["multiCMD"] = multiCMD
	_SRC_B85=r'''
GhUEUl[%;VZ68qsHA2<M;P.\(-:F&tCP.B-\850QVd-[^ZMR+40GFgc(fM]L+>'WoRW%mT48T0ZHf&@@?sdC>8N*_s!C04VeMD:3+p*V66q0X87Rfj:r
8s1JgM6]FUg-#1(*A.YjlUBiph[,r?S0m!+Q&]kMt&VAY>86[F]B^I:%>LD,a7>;?;*9=E`'Bnh=8T4.G!h(1+D1s9sNP+Qh)[e+)fGfjf2FD2p6?LXH
I^g<!AR[Wj@!@&cQZ,jZKNbe&</Q2IlNd=dP&qUtVEAf#pW^<Cq=9,n(<5fTbPfZ<<59`Q<AqIW)Z$Sd2;2Ph?0@r+`ZF6d'fuMKK*LARW@NeJI1NSkD
DABC`G(jQ2Fe5'rJXIJi4U$P.T>?QSk:#D^(3bj4Y*!UU1?WpK"s0E65LT=r<qI/N1*pQ&[/T)i2&Xg23UQ4Kb:P2@Qma3/U%s"mD6)eBn7n+VuO]U+-
FqXKakNo&j#s-0XDmUUUW.d'57^3_etLB%8/]@!Pj_qu#G5(<J<)LM?k`d$`CbL:K1Fl[CE:!,5`(E5Vb-(4@;:]HYb:!tcs4@Ea9M9A=a/@O_$$q4]A
N1iUW?Q:(NH2QskC&[2To9V,qn3l.rr8\mr';kiQn_9rpo2h"1r''.<lX$*HPHu[=[aQOMIX?I,A!ZJnn[p@Fnn6#=X-^lQrff"8mUCQMA6HEG<oliem
I).7\(<:**$$-ahnOX9p/M3[NsJg8kl9%g5NI<=r&P5W+5]83oBaS[:FQTbGst0nUH]b^anBl@Z%XH)HFg376"T@i&HE04nG(]2YF`Eg$57g`ds&i^$0
1[6in^K%"_Zk1]\0A2/\6a:H0k)tFBWKq3OG>0e<W>tmWn_J61&ls@^A*IV\+s^]>^.`#;bV^]>[nWF;g-oLElS5P&YZ@YNRP%6P;Yi=Di_SPeZ9=l(\
19(T-K>Hs%33).u+SZBOc3e359?!3*d#!;Pp"S+r2kL%s?q0C!uXo=+A\h+#jo4>63sHsF@/MZQn,qu#Q>+-Lqu1"7o!`l$+lmhR"N(X#65h&$\"UJJ2
bJ31&>?deDTc%g+=:,W].*10^9?7ps[2+%([)LbkM]%(O*QoYP[&FbL/+-\bIlg`uAL`#=R;&iLNMN<s1[>B>\/s"S!i(JP:caO'@`mQUP=LFOu8*aK_
JXo6gq0'J$U!49d`T[D%Xp>0-o)a.I2YlV6h7H,Nkp.<X"Yt7.6CZG5(4;'QL>"foAJJVQAXn[>`T0BC9)pj6LgY>Q$iQ07OK)'`.`BlKfPK/t5U[.V'
L'BPI_M<f^[3WM?hN?L/;#<tkW&onH/.c$e4+NSh*T-`5RnlhLsS`i0q'eLR6NHXgTR9#o"g(uBb<f<\OK,dehZU\2MeRdc--(2\lc'Zi"OJJ'eC5BB-
1nnq6d?_o)q)h+`a:5)6bN6g_>9g8-a;T`<gK.kf>2,\tYXP=%*tH65s>OlL7QTB`P8jh2pN,fsEQO(8oNIBm!9jJ?:s?@r?MEJ`k=3Z^)*pnR'3GNi]
r&C;0l'?7\%m/[pWe,8o>Z5:tKkoI\[]K'_$tWr.I"N(G_+Jg+K5CP7nu[2tY7$b\JKNt)gDrcQ$`EIst8<[h)#T^N.Y7R\<<Cs6iVEprONP`L\SYOR<
\#[3)F:5EF&CW/X7?X[MW<A&eK(R$$mOp9]n@%JV?Hhj-iJ'NUF]QjAP34lJtj3='+0,"$PjkFQ]GIkWsTKm5]*fc#u0O/-aORS3,WEj(^7#QE7_Ql4X
%r49[9JA[`n!`k1N-kB5r(uH&`j#4lKgA+pJmMbLBE.c%oo#TC\mclCn127Kk!0s')lPCF]8*^VLR#."jEUk@e-r.VoCMK])Q3A]Q+'G9#F*;N)5dmcP
S7KXQeP4m*19kF8Ft"&n?O]K%$82af:*ak0IIN-RX.jAcu3r<Ba'JVag2Tk<rT4g\s;EYc)(/0[,n4,Jt]@i@7&HWEB<2;&CmLW;T9YBW`RYm6!YIj$s
#Z;'!0+;AQd6T!=G)h'FHb9`5Q_d7%qT$I'X.SR;jdMpdL@>@l>32i`Mm>(20?P/j.nGha[a(FEjuW[#I1uY*2"]W39q9IBnUr1?s48"TfTl7l"b,7i:
JPOMR3U#cKN`fG&Me#'J;#*a6DEMtFBXnhElI5J':1aRi=6,/t/LF2)ilBrLE+@:I((@WTX+:U_J'K)@#3n(kS\4JG<OAjJ]ph5+A_*]#oTfEFri*Rq*
Q3VnELJU-;gE>sEQDOn3T(f&`./2tFo#Z0q4I`^_`[>F*%*cS9-_-Q%/0m&<$rO%cN#4lk4<7u6!0+_."C^`FM)FRZ7>-<M>/@_EPf5\A4F5\1Ca7p75
A=F7K]8-&kZi)!`Xs[$QdN/1q*X,X@?an3QOUFGfr0BD<#KR9.QQtQn,@ue<IcqGo9JNr=KkV*An6MLfiH_h_0o5<&$WL=IpF,GJeA=6fG5pU.>Yp^nB
T5M/IkmVATaO,[oAuj$NF)ssg:AgbfE5*l3W?u.n9Zm=&!K#l@AULRrcME\pcDbgia*1f[T.mK.Vp&*W%=XB'!*LDC(dNlOX_!C5^9_&P.CJRC%9elU$
N0Pbi!tr_9+S1b6cfrL4=ktF,QIaE[!B5d9fW[82C#&6ieg%?gSoM=#B%s^6f<ND?'(B.SDi^l.d2#q;Vgoi_#G?;SQ'p(s-jWcu7K>SdW&Y$Vg+<b6%
_\/osQ@d5H_iN!mkbe7!@K;A><889;^]A<7c!;)]qD^7;i+n.7X.G+03Aiq7JG\7YgEQQi9BVq>Abbm:1YoC8fh5gd@cI7O#l1hRR\r72la?prV$9QG\
qMIM;1=HnQ/*#@;g/G?^H++aTM@;q7UI<kB*JLCi$MFQ&+DK);41$jaknDl>uYXAop`S]0reA2bUH8.$2_?P]t%1A[mDi)^M:I?JL3GN@?'"d="(rk[3
S4%?eE^9jFB>EbFJ5's<#%2qbb.<"am\LB-:4P@ip(RCL:iA]]'NXi[l_Qd.44s)C"qd82Oa%*pFFh8eHhm3$a04BN3;Di7en;;K<Mj$^B>kk$SLEQr!
-c:b?0Tb"ar=Y4WMgN8o_C'qC_eDT$?//N?'2P[m(m;F/5ZciF59^,Z!FEc)FS,c*hk>XMk1?"K6;7dbUnBqP3KK,6"%D\0^DSjItX(QI2Pa31D*[L'X
^Y3&NhMi0fE:15ZE&s0/'6=k+_VaB>U3lO=jZ9:s*/mO[.68i[?kJOmkmj9Z_7<TTD`T`1LFQZp@BXO&qGF_;i0V/l^pNeV?<hfoa\I%XnHuY5o(Gbpn
CCD4m.)E`K(ji/epU3:/@:5MSTJ4&15Bp-`/?7Dn*tH_r4-%kdl>@jGT,S++J3/kEpU'$0dkFJaq7:>=<L7_:\9,R(RH(c,)6q^68Qe.?@f%61F[poA\
)B_Q>(BI)ZNe'PapD+l09\CUFbe@V,_+f0Mml]gZ\<esOG2Me>(hj(EJVLi?r#@9c]5Y.J?Q1O>G&Lkc2MaA*,Mm%_+Hj!,u\+9r<Q]`iQ3;hq"gW9Gk
\Y%%\G0RusQ9>f8!&D:uQ`P7H<jZK!\`.]_\o7K>:RO.RG5V*(1gWaXV[Gf%K=H2()_Wh?,BBf9:!gmI[XJU0When![P)cic$S;NbTfuD=#i/\i=XIai
5u^8E^c=FXYkp.ei]:Nh95(=ML?li"n5$M.UlSq)-j)'--1Xq/]e4fOjL.L"MmGM,%#WE<SR.,hjf*L5GcVcXN<dYA+3RCPtDIdMGdFDrmL,.N6UFbR(
V%U]^,>8b`7]ZRM90RFuht5W82%6dc*mC;)fFHYVsFb2Kr%agVET_TX#3JM4U$`C-KAE6*s*QI>9)]/uIt)`V<tM\?bjrGG^<&(5>u@1,%I"F9po@YTU
d210ohtP;='jhF3NpQ)>Hi!R)ro.3lu;ZU?cI(d/&R:G7s9WNFNQ'6+o4,DocA%)7U;n.q;pfX)aJet)ObW]`<;:TbfHon1Y=L322f%N6p@.;KN0M'U$
Gfa>_*O:Qt#.Df2ppR6j@CT2&,hc=BM&CYe\5pE@',#>BnH&:>I`=dFr/5]9<\ksM#jquGF%$HbYLuO,m5^K-o.9JV!$jL1uin=l%&I8n!X":%!r`+2,
3M2%L*(sIBblL^eSH_FG<%urUF]>+dWoQ39J`Nk^<@'WUe+F>AFB2%d,R77W\_%_.)06;8$`SiRFpp5PQL[;HL2g=.O<L=ti^AMLT9X2giWRRnE]aWL-
P#a\[osTSnmb#X"7p&&)/d23CLAJ0%FY[T<2=.Qj\f&5ja2d1";02._jY."@XfFiG58GM2Po,MlOpp9LE2,O6a1^;iXUA$^pfC'PMm#q*KUo.o+KAqJb
.:)KM71q(U[E_4)/?TXmlu>ASpePgZ-Hon^9\)We0lUW2fBe_^cW-p9R4tNiPN\kg9Kh.2."f3*B!01TNt93_`d<BRu1'=V:lJNO)q$f'r/Vp,[qfG-K
7%IJe@Af-i%*o>4+"[;ND'\<g!:9uqErLh(LH\:W#o)AaQ7'7IK!^+U8*aqaN<jN2GI@,9W(![(r9dk6=3N4)5S8?u2B+.6[XrH+*l^%fM*kOd:;,KLV
#66WJ/asLIa52afD@qb#:BA^D@'@Rhipt@$iMl3;-AJCUi@&!aY*WpI::UV5,gMP!GHhm!&a%qb&kPsl&B5d.r^ud`;X-_/)+2*+D-GB2P[Vrp1q[1*;
%Ln^kkuo@R7sq;dKbdoFkOVNZ@nfoN$g-!)$[&]_XQl#S'QFH]%LdCd7M<0p7P@?pN9gfaP5fZ/H9`rW+YU$5J!rB2eY_<U1hr[,hmMYjZ<MD^XJ:jIV
"aqn'f&\%&Oo2BejYbnrRU@Z=p$YR8@\@j$$*SV=BD]>-c$JF"$&0a;`/ssdE$ISbB%oZ4_sK,PlRMAP%Cuq&kG#6(UMJqe>pnoVaNiTB[q<)EN`1k2T
7-5?W4E7ZiY550\u.#4t$s=]HpUr[;NOB(*EL\/;$-h/f0_HO2YW;fig7A/c^;^,oEi25c2f;h6,FHp%Xo)`^7uYA/Q`S4*e!SMYUN+M*]>.A3"#&>t&
34;A224:&Ld7`&T*N]2]Y>k?14r!?/rY^eSStZ^*<df^;m751[)s$K1^p4YVb)gS1-a.;bX\cH2G6UAj6Z*K3_h.u,U-;Yhn((pEi^_EMCpr^n6I1&O6
9PVR88ffMJdKS^g2Ig?]%g@F5CF-@4mEHCB35[JjI'A3=<04:b_'X$.g7h1@i/N#\n%4'"I:,70K9gpnX01b93oF9sLeTIr!'&jI)of^_.?06(X=i&$0
[`.Z5/RgKVY)K?t00T&K/2Q%@nn!!2ZlI_nc^PI#]c$38\"%n/.G'EI)L=<En*j'<8)JR1rC"`G[!cNE__e(V/!o*9SVd9e&j2s=SR8p,&*ZdQ=-i3Vj
-u(pX%b+)@,\3MX;rR%cBI@1?I+LCIbre@]oS.2jVFk;XHj<&]M+?sa!6Fok)U3$D23qrEb=9A*qJd@h6(Z4\!:]*Z*:#1PKHM"1UM:6)\lleA\j*KUf
3\sHoHiJ4DSWl2WqsH>n;cHSPQa@JH\_r*qi(m+"bP_*KirSJr%"m.#-%M?DioCaHOXo<+N5@8(>753`WKmRqh(1D\(lm454G]6T$0pUGS/sWSg0'>aS
<n;.\tui:hX/?W&:pn-3pjq=6m].a[F=Fi_'@f4iu:jCZ_Q[%.\jZ9/)59a2qJ"kCBW(h"WWC"q?<Wo.E^(Z'_3DB!tMl<GKp>te3peZ:+RF["LG`rfC
KGn2?V\!m\u18ARg;J+&c.AuZ'e#+LJR$frA2/$riA$)u6^!Z])7`>QoAV&[O7?+8p]pY,`0&?+6V"\+g4EHj?jNo,HjIgcA90c6#+n:mq6@Y4Io*a;t
d%_M*=;7cT"Wr>bQ&D#fn<JQOq>fG-;H7"61j?@6>Q/6BdnTE<_o0bj0`>L^*tWs_r<&Ya;2;]sZ[G\MZ*F@P;PJ[OY);QDUi?1V[CaEpB!P?fWRmFGr
/IV?osqD]n=@Hi=]<f[WU_Sd.jJu-m-UtBps*Y*53[r^cb,.p'ADHm01h,pNC?9`A.aq:6/'4`Udb,;Pf_I4GQfb_Cr)VbU26qS\gp#+>@&j_hKG`:)0
%'*gB+p]@+FnH%W>9F(MYoo@7*:hbZLQkEsS'WO5e@u69$&q:i\9KX[lp0(\4-aSQmmAEZiXb%nl7YGaDHE/@699(e:1\9JfA)LI]S2pJT8u;X8jQ<+1
8P<lP[@%7a>CF8=t>fTa:4\hB9u8sfqo<eMk`#ol`lGO;`0%PsK'3P.If_7iDIrCaHQ!BL-i>L'-'VlRm4"D8g@3*RN">-k7Qq!CPiJ>j&ND2SS1ND.i
>h"p[bdc3]Z+rrXQZPc0n4k[!i+<e8%r^kZ_+=H8j"3+Uuk9&bBU;)O:(_>,jc")Ko#eBH?A,N^ROc<b%p]FLD(7FRbm%Sc`2;^Z%;R*[NE0m[X9UI**
fkYVMVa#.^4gbu47\%qR&lHJ?RIl1,d"6#ESJVLKZ09q^amo&k%aH*$)Uk;TIEu&?--_Xal9a5g5!F1p@5e0k`4+uM=h1fBnnUdeb&hq&bPE`hc0gULA
$3^QI`KegB1p"/NG!'-%6YcH3%["i8,T49!>+QDjdOCg(\Im<`c2]1nu]1>H&LIm[5H7cb]t`1:nC-J9qRX9cp]7@MPnaGI"oXAZQ<WJe2iG]d7H`ooC
H'kCs8U,/K,9-lZ][Q6p3"I4m_"DN2Rm$UtR(9n>f#ra/QdcO+MdF!\NSt_O3A$>:5.u\.0;o1hpiKj,5s<bP"$ebm[d_,se"`Lu.-1RUf@->#3@=i;$
E)RkJ@Z[1+'q1mBP0CgL.[)C?!NEmj2o6g@<c3`^=O"i&iu9/jp$&eIW"RNtnG[C;8t4Bl5&!"R,l$PD?FFCF_L;JL/5au$0*5F/=YX!oYZ>-/]J/QZd
I7Q6KnB1"NF/rO*iXr/g+(>I@L""&)'`S)ND0?cB>AEY8@c'NMYdTNPJ8k&[dEt/#td''f)ZXkR3Rip<4\DG2J""fkL'=n5u2lDTlI05=\c"^+2G"IcR
Po-%X\.iB\TP+^NmWGANrArDgDokE%<--olBAVe58h/FdA<jY7WqRg.5bpe;BFA6cK7pf&b6F;7pn(D>n;OoX,59V'5iK3H>hIVA!HV3'p?kYr/K>rq)
.9O#D;M+7[lC6PbOjV"+4&5b5YgADR<2dD59//&X;!6#g9SiNZ<cOEViDl<Ds&(m,Epd^PWN'\efK>Ek<l9Ig4Iamg'cVK"gsmX,gFcL93<%99TH(Ae\
f<$i9[I9DQ8($caU]QEr7M`io=dEHiRk(#<iMN!W9^"'P>qCNc$.PUYH'f$;#K=FF-OQ3])$,Jn]%Xl6#`KKDm:0]&na;Q.2t2=pD;$1!M`:kZ96/pS\
C7r.@N9(8Y9-3XSX_A\KXP$*[e7/$5#o,J7X\(U*:n\,g%PSJEji@bO,YA&8N>=4g7ob785Udi5U(ZD%HdE`UVV/%%@dYG81MIf@h=.2Z?qp-J]pBpdg
Im?Z..Z5i(;j*%>'*^L8H6<o'r#@#rVV+aXm1=8_K7_2_+RLf'(S!%Y$6>>3uO];a[N\l'uoeCdQ!S5tn%6eI&4hJ`8S<5$,2PYsg2Bc@cV\r]K0=[-(
_+-=Ddd@WYqc@@_]7R-9e*HrJG6_"W+0f4OO-5Z?*qNQJ+``l&oi$"1)1NgIE`?hqAfajXUVo`T$:jc$[3>Ie?2'#L/%[Ps.mC7W':R,8"mq?^rcGchW
tfA'2/10b'%I-331d>!`b>BM<`Fmrr!jS*ql43_gLn0*KmuFi.B8"0V*9Xcqsc:D-iG\-]()3#:,L<Q".Z>n[r@u[kQT#r3_C:3SG1[\&4u9l_=Rb:d[
[pO%Hkc*n]9`-e/?onN'Wma@<!Ia=JBA,AL&_sn">ML$+JUW'XfJdd2</12lgMTp"4TcS5!CA\uaeY/k?CL3h)u>FM4BL\m^'kFei3=l5PJBIu'`0bbG
bFYfYS(S.q5OAZN6efJ7)&>q\K=ll29&$1mV4N.ka;$HE;eU;oct#)`qU^AS\D1ok@*s/Sh@aj]I8Ugl$q)+09'@Z/U!c9m)HG'uG=@VPUjrAMBW\uYL
E\t.3]"0N;.^`WQWKc9[UkDt\]jF;RQqWW"Nmoi(-4@LmBk7RaX/Im,Xj;OEVf%nC^=@[p79eoH9btgL?;kkS@M3ul\)9k[X+kEFN`Sktr48:jI/)Dak
0gp30(^U7P;'$]+GDK">BtMTmW[8ss<NB?%%U+^N9l:tegRJ''R6/E&X\tp)WoLlOVBu!)ThTPk(3^.d6p8*9^trO[VN:lo8B]8tR!jg[ZF1"XeB-Ben
NQ!<-3$C3kfYWnq!:Z*Phbj[U-!t$DX[?U[0Mo,n^eg[/+u&Kd<-F+hfLnj/U#jLmriSB9!\(Y1`7(+BPTG3gBtH_%]%GrB6r&GArF1KIF21Ked2K($/
.$'ejAjlc*CkL$-'FdRaRX"39"%)Q,2m-!WN.!"Yla).T.:48(1ZjKrq#)oM'smG#Fd?PU0a:1S357>?\A&PKoZ2N0TuC=orU6m8;c?"!m//ZULL`]ro
fk1oOgO8_["MM<u`TI"$kn)2q"(5oMdR3A+'cEV->b-O"9f!)DjPfCBfU5H01O&BXmTLK^)%6iH^T5Hq"ThoskY9HWtCA'(h/3S\QKN09JE-;)5kTSoC
k&8P+]#7"KG,C&Dca/C_!4L-ggBU!7jNo%3`8%?iu1fo$h*oLkdj7"d=HI0\#O9"b[5[P;b)ggp1Uj[2W[/"SKECBN;f".cSS,[SCDm@DC90&_-K*@'B
5J/M=T<-5bZOJGu'b"!$<8LBuiF1&;X1$-t3]To0N(P*r.s@u.K&kBDr8$i0YOC@5lu^#;qQ'Lko[N>ZIfBPBd)n5PXZq-]s73XS?[ORfob,$:ZkFgH'
.cgO5Y*#>Eb)lU'[TTe[ZTIhNo.\J_4f9<@?JM+WR^gc0:,_'n[us@`!?!U5_*G3qii`oQ/<8SPo[<Xrm1n5p5%LSQelNY[h=4_6lLpr9fT7&8CMl([t
2F4&7?5KcH<6C90h2D%:!fF)i%nZI;b<<o4@*d"D$fQpZh3`mNVuBlSpoTkL2CNdH?_'dJA6YD<u?I+QuO]$;EMql3l.@0.5>Hg7S]\Ln]$.;8Oc[NKb
*eLBtO:7urfFSn?sap@i[C4;lHIFYPn<GN4h6=Q4+ieFuFHZj,X9q!M<d8I3Y][[`)oI!gAu*N/iQc1$(fdR#sk2>`dZR%,Tdf>,HT-35BH=Gm.e-@59
!MuLjA9/e7p(JEQ_JtUufG/JQ$CKg-eU.+A5@KtqkH8R<MHRt.D,"Rp`0lM5pBr#qfKl/=rghtOf5,9L>D.rKn],YleCG'd8!jZG(jkgDI&;<"4jT+5H
P;A<9eeOW;U[hl8QJodsa"(PeeM;IU'ZY_Z4H9Y3ErSYESd.OQ%4L3IjMf`N=:$C#bp,_KUJj$l8.[>d+dM`m-7dd?g\Jd7G8(QAZWsWL5"PXbZ,1EH.
QN)1i"IX\OCk#enbgr^AVI?V"Kepq`ki$/R5mSPHo`3S<3F4WM[8-l-?9-Nor>/@5P0>tm`Z<Wm+u@*Y7AIS3gB0%4Jl8@=9^/5FclKq!keT0"tGdV75
T(]&uHQqaO58?hA]u;&,RUOmVgR0TkkQP]KCN1-:&d(Q_F:"G#7Tl,Y)2I<)"IXB[+M]n.,(/bSm"oDp-PshX:?'"_d(Bkj[>>h[9Y$3Sih#;*%=95)o
5ErU+HZVo`$(2Q9#E]&pTXmd&H*QeS%H$j1GOIe70>#+nrTV_uJU'J[L(2"ktohm46u:=ak;XN%.+<\2p9>t!Y&bB>K:#a#J##"];<7\YX[hu;>dRdFW
7PXeNn*%kg2ZBV&Hom[].>-qqpaKMJcjp7g_!<.%2<?0+sf1!TIq)56dnWb#j3i7;lY#b3[Q)cn&8M^f:Q1et7RU%VCD[ehr[1W.=bL0j>#*6q<`S+W2
>pgGqB$pK`^:YR'.+@nd@<Mq)h1b,9f!+.Ck37%(Xi1I`N2.0/PiD7'qjZ9g$?T*-\%Gm2'hZ*`!^s%gh2rujT6sjT-Xf55mb`MD62jXC3,2I7age:Ca
9spCo8K(dB>)=f>1k`P6t\1J"W"^p^o\#4SJ^<6gMBrq,kD6V4j6Fgm1OWM1u2*G.@OBMo\ETWe#!WX?"5TfJq!drF:'1in8>c#&P,bTe/!*[<<[a?"@
D22L6:HleHBZ;"Gl`[W&k@VE#SBD.K,ALAR4]*5]R7AC)'D^`l7Y92[Cmlbj5\-UR$flFccUpkRT?'5(B0&44R=/;MZFF<5>0mG%d.f^#tj9VCbbTX_U
L^Y@)\OdUMo+'XTOed]Z8;L:oODL8>[<_oMs(23g*bW61uZDEGW>af,IEVC*=G]&\pm+2I\1ke(%-PBgP6]i-b`/*#Wkj*f]KLZog<N=M/HpW3ZK)u\+
eE]^J!G[r-9@XH%bg%/r5?<(X]N?dqb1bLu3ISmK_MVMgobs03*Le?;>Or]OLZ1>56a"%%EE>E#EYo"SI8NQJc#9k,<"IS]:=U9M;n]rISg`QY)<CIPr
W'b`6=@6oFl:]gqH*!#2:E2UN*4*#8KTnAGd\W)fI%$6LC?&@PnZ"6+oqB\ZBX<@seb,<#+H,(1`C8I8L?jh+-%'PcD6<K//$I<BJcQ+DAabA9C9e9=:
09J]3io`klJnWu5<_:1+]3J)c?I=qX\@%7#ZC9&@%@R:L:s-Y*0([^h]&`ge6NkC<2Oc_HL60>ha99fTl;GdWgJ1A".mTV4+IQKT-iQKfYomhG+inRDr
9WTGL)kg\Qa7W=MpN6R1#^bE%nJk@Aapb2)+o9GYj-icHtsuD#`f!Fa!G/&(Qs.jHDC4Z%0<Z$#me4AFc/b[R&PcX*a<d;M.t"EC1GUVAQB!A9S%=QKk
i`,=>tIIDj$g)*Vdb^(.:W>M&c3'qrkqEl-El%XUZTTkBYV![FKT;qDd90R1XM.r733R"2#[ik1[S8B'YDQNkKN1XL1NjIkRDq-iF@dDqIphtfS4Ct&b
g:M&`G'S<(f$G:So.&X:REG_gLh?2.g*.E3`3XT8!aa&+QAaf)l5Ft#b?3+Vs6ZJ4)kr<ra1m4GZSSG`cpuN<aJ,\+;?[^W-D?%e_^A@-!s+O<,A,4gW
s"aN=lbVQ<C4/7T3edT0Y0ZhUp(5_8&+t&A`lfYjNV,&h-$8n01\]V^3*NoUq1X*O:,';9Z@r)6-.ueA%V#Z9S=?b$H!18FEC('BnLqsCO=lF,Ki^S`B
1\AYVUXFX3L/"V+19"QRml':/Aj<)+W6MQMX5UlqVnUu-UZ5:Qh1%<1bo4>enS;Hl73WkShHH![k#LYo"?&?;\F[-nJ[Md>Q-08@!`s4ifffu>7Br1OL
lajCiZ_]1HjK)9+Pp=WsqnO/$LmI-X3S(2+BbRP'[AED@6lM"hI(dp3OD*lC&4DDhNm.[L5W;S8U=uY1a?:p/$e=f#>1Q[b,<(Y!s1iZ,Mt`_huJ9oQ:
*e0tEKc&#M*^=j;k6`ArT&nUbHb6b?T*,h5R`G5&Dl<C=FE;=Y/0@u%T!eX>SK-Kf3Y)<Tu]DK7qcfsQ3tem-8K(dkfq][ACn[9T+L(?d7YSZW4rTF/[
pR+SX]J?\X_ZffZP7RWIPWAKL[iS7lK48ZuGj;6F/qgplQ@P?g[m#d]nL-_f4;D[i;'7Gf5gf%fOY&iabn!AJ0m@!;%oPK5,QN_70`1!?9.[c$\;lCe=
Fo*d>D?@_m_&2mKC"Hb&)2R+E)t-6oK<H4UDhlVp[s=fbbhF.IW54m*h-N>F3AigZH&c52Lr0%lmn[9(5\JQJ\/:mF#i#`:E9B'j'+C+,G-LU9$hU=i)
o0L.AEh`5C!,"^b^Rnn]CV-Cm%_ZmQVYe'Z*O!LQcjR)bE#8e0lKl_7%sJ?_603n%i-?$;Z'HO>"70k/-m[PQQ1\(Er`)2MJ@J?$+JqSYU.XuoJ,dXKZ
EM"G.,GXeMKnHd@[#Dn\!n+*QFp!)Pu923@\&8#:?G`l!8HcR.Zbe[5?gKhL^&e/jXar#SsJSHO-@ZC$)V4At3e8p"eX]ge%80gsg$+hG,CKd$Uk:=La
o(mn,\3*leDk55/4c-2*%-]nl'7PRW:WjrWSsHJ3-_gfX9sl"[7jh:Pn*+0A9h5MS)de(pUi!1#AMGkL-rE_3L;E84;`>(psc[qX?-:m[i%`VK[qG&LI
.SA8[flF72*+F7_VcATO7(bqCWoC3(<UY?;bCglET*[2tlRItqXa#lR*(Tu+.-\Btp?ikn<Y);Pt6c6WZWQ:Z<]:GEc()r4n]&$1?$*D\"C4JbV<@2Y?
c,A6L@"2\c4RA,XS,F_Zo+FOPc+oXDg_*e/pW\o^a"Lcu0qeqNiABG`0</Qr]Vs1cAM/#?4@_KJ-m#7@UB(DJ/XM[G]O'@!QVWYAq!>ui?NgAr$L_ed^
P@;*WY@%m,&-.(a#lBK`<h:qCf:gh;S>07Nakc>pX;fXA:*;^**01K*;$sC(=Fh#Pc^Mq6VIhM7jF(@Xc2V>@H.,S$><EX)%"VG/[)KWlLbpVn.>A&5I
KtSZU=/fHPa,>?1Z[f=Rb#1Y7LUfE*^!FeQe!siX#Ompo*'f4%;&LA%B%7Yhr,mIj[mN]uDRJi]@Q/WfB&#/!$X%>X[^5g/S#3ia@1($[d)k0`t2QO5B
,6^E@C2cMFH.#G(GPnk]9]]lD<N%mB8=+0S_T-Zon[bjL;<B0(?-Yhg1_I*80<V0(p;@3\0+DKjQ$9GOVWe%l;F,Z;kuSk$&,iigaGI?$\VjegA`6]P4
\jFYdufm(tF8N/7DnWfh30lKD=JPWRjYmJJ3?E@0[,+DauAq)\pS38O_(NKD&,TZa&<=QZuA@q?nE`I@4TL3a`MRlrDqDpUn<h&$CJ5lq!]cuXj2TR]T
8%[Y(+D:g7fM[7:l\'5*[=N&r!naD\ff[%+2o,ZX(*AQZ]PE)D]0G#3FG$6:?o8FX2CGa(76Q4[F,#0$,HOg'8t$R9[H7Q'1Xg=#c-%Ep^QSmm5A,m=b
g8_pVs>0/JkX;).6?9[ML%@%iM<:i8[Me1'.d$IEro:uJUgKX*%fcH.N^a]:.Mro7YMa8':R<![/-?Rh*R2/MG'&bg<s;n$SYA1\f2j&asB;a$6BN1_h
3*E:.HZC0^"itEC4[Y&$h6Ql(DEr-TtM*i2/\Oqp&B"$u<B`hgOkanFEZnB(A(VAm%/-KNJK=O_pgt!7^,[D^r8K>!?(rCQm7&n!I!(q<[%&b!iI1el\
:t2O%B8qjf,D,5't1`5id39nDWu^RU]e;J!JP@VQG!Q?1b*]Qj<9R%0/fisADjI;Aap\YE#LPA80#F,0"^qP?[M;stu<\`<,)*>0[pG0!+Z5=*b&/1hq
@4G,4N/od:Q3.B%%-Gqhuk\U`mA+&>MgSP57FKag0c(1.t_ZJ#k)oH13KGPJHa!5JkPGW(V/#Pfn=dQ/uCme\=%61d>qdWIknCXEho2-^`-$i\09q\&Y
V@3B>h#VH)fUtSHF`D?J6Z+W;e##dG4hKpa#08OdCFkYKZ[;*O&#'&T[^P=AY?n,%@uo*Ml,J-042]fdE$hYhY-OX_Ecs@cn@:CX&UkkP,:&.n9!iipa
XQnM!!.8Gm0l5.1=qJu;/h5s_0j.D;<:P7Bfc=1R:+GHYs7Vjp4h$!%hRb_2C,rQ*G1Y-q\:>VDBPC;WtcgmUE=>mL:>cPL3khl&S@sb41r*2#9p8ZV*
GmbnTl)r)iB4gY-j$NS<@0aW3>\C6cF%f0$nCLZs4jpG_^*FfSR]S_s?ZiK.I[D@lE.S>l/T92(BB;#%QNC+:BUS*D`T)%49g`<_IJpKsOXOWi]=n95C
(0H%*u!gdqLfE&Hj:98"!\G%ZS^eoP\+[+\I1"d+NgKPI,Me>XMj_n)8`(HO["^bBD7["?U%_rGGc8%=;852+c!@T'U$Vohj@0/`!GE[%a9]P3]#*Vp/
9/7,Ik9!TA-(62mpPAqmg'f':kP14;9paY%.nu\P;j*ogiL8oG$;n$#SC\)G%4')VCodbW'A#>8\+:^dAr9EhH8$B7<1>[]+pWq^Wc?h,9Ksq.WJ;S*q
qPQSl]am:,DX_%K2,(O562dj8969G;Dl`,?Wj`WGLV^n_0fDi$kf5d<XD,@R`V_.SN8X?87iZ38D5#VMe/X1jeUR6\C8f0TbI/<_foR[ij9GQ6RUX"a5
\A.E+ht%J/NO]CH`H.^6W>i9LaQBW@5p_J=g,:b29g7q3<\Qqf1R'*2r0h;hP!)PXI_L-CTI8d_.4n%S6WBVY$Ct7:HXZ0;88nO1X<]4?n;A=M)/q7X`
jfR8fb^!.&`@o$46rT;7Rt.4"d&^qBTVOh<KR7346>oB9!/kZWBYVpU[K]X^-&,A*Xr>Liu'WbSRXGG)a=-@bBP>)'VW(PW&--JN<\gE!J?JNnHeC!MO
N0Aj#,2m&OF_UYAjJFd)A*s.E`m>Q$iiig.*]OmAJ^g$,"pAh]dcH$Nlm7t`iCmF7j#YN&V`k7nREI'&]mCo;%JVL[IQ*lVX$64FF48]pOq5P!!b\^t^
92V:_(HfU4\L='n,i+AGJ\$uaZ\RNLSgktJ]p?fBokJ7"Cb,4<LP,>%;$$+!2l__s)q1sD^W'7eA(!Y[m(uIp1@6&'`nVs%4rp0=JRM?0,Uc0ni0Z31Q
!<]ALf+W_LlSB9T.rfhnC]"k<IkT@Q)<Wb`)U?ChpVg<A_mk)#9;KRj^pPA.giSYB((k_%PkqA]=8dCpYHcB4GBFnIXjQg1=22s>l`.e%98h*()pV;#'
hZZ6]+LaOW8FJ.59Fg[`\.;?hB95PBkmn#YYG"[[Q7$(]38mA<BY*e8W]3)I2:b0#h=(7)>a?kkH`19S1ZfM(Pg'1(c\^)R&%\>'rE`u8be%0rPSuQF_
?m:\Z4uUdWdP/GN?NYMkTGho#YK,&"^T9DZea*=N?%=@!&<c@WE>+"!'YUBqrS<IAIU[rop)Zd<ggrf0/OH>/0K-2iZjmbh,KH7.-NsdiR*9.W.%J0B4
msd''mLfRDLpjl]h&\qWGsVGj^R>V&'aceH`'Dil7A\:b=;UqRpLhb9VIC9+MgXFTA>FQA0GC9rY0\Q<W#<MP]loac`,'gTiUVjJ]_asmO4SkIn.4#(k
3gN'EKFihD0qmSC%^1NiUeYT'-fX^5j#nJq5LIO];iI,fm_qu36Ib`1ThjHRpak@a0GZUa]Nour0dbaQP\9JGZ8QNF_J2&2F_lo5">QjZ+ET8/E()sk:
1/IK08CoI4-go7<\@&FlD-N%oT+TOc&,hjEK)aaT,M[B$k,@FN<P+LJb'._64*D"rGn`&JEOm\jpGB-YS1HUI/FQg6CNXU/MtCbMmk3#@&FX(07<+gE.
i:9`j!,)F9h%NU4,`/o13u]iJuDhsCj)fah25+3mnCC7mIiZmTEa.r3qd4DLip=IGKghS"/5h1Ibt^]m,MDh#]&tWl,^U$&pr7M?)n9XNUC=bgL2AJMO
A!p_bUeJkf$+<AaZL89Jh,Mcl$A\4h^!3+tfT7%dp5ObE8:cg_@p&3;16qhdMKcgpTW.]IRl(_0;WA2:CeOTCs:fMc4W3#iS9raGlR"Z?&IKZe5ojkI)
\mEVZ3n2?t;1a;K28elT!lL+YF:@A)?B?b1GCl-^XaWP&9\PKKosG:NEBWH*A:4_)!bLJQLQN>#?I%)\4gGS@N//_%BQd6,/5Y)8Zp[I*]^D.JXq_+D1
^:n>^>B+;DWG?Y/$h;oJYA1P8[,:h\[HsgS^nIu5pcC%H=`s]PP\j^hLA-<W8p:*nMH3(53=E&Lkj5=k5W,[UcHZ;hfrcnA+kQr_mc_l#u)b;W0i-*J`
21Pr?"ptJ'^^(ISY1;j8IP?^dhE,/Ms"F?LE:4j*]>N$Hd*362[#SWg%VFhP:6L7BqbH4U_k`5i]MC'u2P_*:iYp>6m?YV=l'i3f=5%;fVKZ#!*R(rXf
uX_0J!Xi3OD2>EEhm#s+Vg<:G@\!J[=+5*L\kVte`k\9G<iJlV.Jh/e82;h29?c`*$?!T$r_m$PP3LW,XFf^WC81(\?cWS*bqfqDj`B$U>7rD7GJp7N4
0bk#gN`iFQ^0dra+a4ro^X[M<earcr,<><>/N=ErR[$Ei*8"STe@]%s[UpVGGD>">Np+l0DY[WFseI2:#hCXg+INrC==bQEr8I:YK:AFJn'M"$9[N5E,
=';6@O*8I9\/K[@ZGCZ5f<G8+gM%+]K\=M05`DfBDJrfV.J239m6R<RQN`g\hIDUf0J!O3MZ%@+cg>c]a`rt"B-M0U$7V\-pbA`2DDalI[(H9TXLB@#D
6MQj*=qN7k4D8'$De6W6C!]lSQ+&%S'%lTp#&?SZ6k-(EVnb#]Mo]"tr2fJ]N]Ede(A8P3..`1Im]u#Eq%'/"S>rCi"Pf?;D9V!h]KX89d6Sn>U:K)h)
pae$%W/3%%H"hl#;*ZM7WP^[se-M<p?Jo[K\?3SCrZQko8?7Zn%C3eoPU3Z<HLHTtWKsbrA1;l.KmSh`h=0Sp3"i,T=jt2_m#'3#Y26cX[8:A.>ap".9
hZn:._WdF5"F`I=`)MBcbG1]M'GK&H20m;'5hasZKFUpYdX_h_DZ'^02qsh=RBZU.fl*KW[>q[MeK\3>o6]NF,-^-]-'ZGC6tb>LMG;^``^i:!Se1Y4^
,%KjtJ<D\Q`Y!<5q`M7UDi6'eq+teU?f.LGmPCfeKP-O2eD$hOG,20,bJ?p8Mm?)0e5r?D!_3$nMhTD<s=_gO_]W">'PM;27a6_\G$U<Fn`FesXKA\&o
7=9@4;33a5W()reEsKoo>/2*!P/9i:;rSB@1Vq5'_-#&m`_D[8^C,Yf*+0,Z_<$tBXt9O'#hc8B=HWt0SuJCj/M7?0NNHqQJqc$a^.J2$K!I53dsU=uf
'IW.a/Y4kFmKoW4ngWFP%+ah.HV:nCZE)Z(+g-?E4,I,3C0B?aj%em/`q!!g.o@t>!H9uHk]sl"3f&#F-=HEi!Z)shI#Kqc.$5r+t6F.a9[PORHZ88-d
at6i_FmF.IQD?T3:H#XtV>c-OA3Xk6@?a&.oOC6k=Q*/gLHdYUN&t^4@iZpjTY6AeEAm(8$F-bKPq0&K3(>QePP:+"kW-:FEd?_TM8smXG?Bc165j5ND
Ae-E-S3LDmgn'lPkJo1cfLal%CG0FbLd9[Wl<EXkaN+-IZ>buZ"A#Bi;N5cG_%6mkBn`++CC2)d4l\P#YeeSE&&fZ22Ca-'/FuunjJ6]RSXc]a9W#O@8
c_FlEA1AGUMmHPBj\Sl,I&dH.6<`RC5L[2MWpZ=LDl`+Zlng6"XAX28B@@&al%6DbtebZZG\Qc\,o,6mE<kdrJ`8D01@BlV)<)=^jh(#c!bY`kM>QG+2
<<a:3hdP$ZlE9t+kdm0.BM0R?0R0+<2TNV<9O4Nc:<G,0[7DN(@FBqAJ7HZ?5fG0phTGA=U2H^J1IlY8!UKO>E+&\&n7\fT>3kH,HsT6:)0CKGY;.S[k
M.@(6WdJ.ckM)<I1*,(ek9?IlsXtn->LpjI_ffqEUp4&]7e^_k!ZGN'oh$2.#i8NC8^-c^T=,?eMEP?3ffcnK7&#.7:d.fhp7ec>].*1Xb[_"<bM&1o/
fr_bqX^Q;/J+<$YakQ[cE?In[_!UuTd^hL,F-7X<M&ABd50<YsEFh8hjudTJNXmoU7*.&sA\F*//GHr+]uuff/(dR-M.nkc$#J"5KE7$#3D]aOiJPT^"
`81>L9-V\>b$jVB?PGVNTFKkDPam#[`3#sKLV`uqX.B:\7tM$^"jZ5m5E,i'!Bb_e!Wl8(TqYVHj]\Dgj$32Zn19I6n;'u96Q/?:3<S+*=A2]P;TY2<7
*t>+V]tW>GZMX#9lVpV,jm\WV8i"KAbjS/tQ(W0.nagcT^4AN"rH6@bsh"hAld5(-p!m`-QJ)6,F5KCnL#k(gd!sc`H2K%9dqC>i'7R/[lk>pB8q2fc@
ZaNZ/Y6Qd?!bhfP`(j=$mAB?!.#Vg%"H0mU4ok[HaVXnpAUKjaAX+`^9[GA`3(.U`Ys:g<<_lp)_mN#a:bY8.=/$?f4FeW]K@f?<p-i`2tE-7*g<h;JX
e`_Z"./8':(&Bi7>-"m0&AkCa:N9gq)#3QD4NB8fI3Dj$;Hu`V*@o2+.Ol^1;G?-=lG@AFL]7a,7T^5'HSm[_-V`C:+(C#i-NSGR)h?iREP<]CR-NZk&
Fh^7tmo4<iCR0A=UXtm*I!&.thTK`%5rh`*l0`q\$$$9s1cO;!8XEYG#c*L3l2k<].+QJW'\i5rmRI-')e[\'GO>mq>^f$G_oUZD@=lC6DHn]o#JW39O
7V6N4b&`Nj<G5>eS_G[h'*,N!W@Z=XY6doa`]EgMCI7S"#L5f+;Gk]jd?&OkJs-u0m(j%]i6qQE$Sc[Js/iIHlj?+63$H?c>aCWePt0RHo.bX_:eA\\E
DjL-5iDcF53fjd-pY4kTLbu<YW^jV]DZ.5GOg[<n=()6=]M;-NF]:cAl,Z"60K2qYf/M$rd2t5/G0*0*,pbi'3`-cDL])D=CJC#'g(WBImXU@H&u807=
6Ob5I#DOZ?j6BWgqsO:@Nm<=jq3B+an_%tIXhMZ7UDa.T_-O&$!sL0M6DJ!Qq@G4U$6OdU"D*hN)mi;b"\^b+m'oWZAj]l%%LAAN#-*qb!ho8Jks3]A?
1d$2?cTCYt9TMg`:H*QMtba:s7.'CAZ4IN<+c;a**m=aPF^bI0D`P;M?7+Sbd[&$2*b&E,-aMTSW?'I9(mdSlf0"JH2/m`P#?-sY]?G#`WN@fXC3FNJj
IK(LV="dW!>n]3*M+->,IqUM"f,e^0+S<]<hSA:8_d\P6Tc6qUl*5Ui8,*ebO-98Ds,X?j^3KWikN;_b]/km-Md4%qT*)5ZZ8mK&][g(lM\cW=8eqjl:
G-^[AE&fD7Xg,6;=98ubO(HQDRA0a+!?GM(Y+7!Ph?r>)"S;Si#]R6a0"?dRDpX_<d,CPIeTA,qN*dJZ!f&Y;4L0`qO"l/8u[15l_?CW?b^jVo''$Nr:
.6dc]>E5ro*%>\X8"mjJdlk'B=(+r$i/XmJ=6Cna`BFSU2^Q7#d+HCSo!$(N77Y96@D3)d^DC-F<Y$a0%K8)rCNsXUfb.Z]]5/`>ebTOi)f\EdhCB9hR
BLEjdXeaOPiW:2X3<*?KCAdf>3$=Te?/3d&us3j]bo<4s2D!0K:t;0*FR-J"M-Q<1<#+n'GVUPhC[qLb3`4OE;;QSc7-IXJbd3Zns'XbmBF=_8M<a)h+
[NYa"h+0[`p%!7dn*/;37c#!Z0H>Te]6b^e[Nmp>0C-f'2CfOLgqJae'%Am>niaH$?[fJC`.YJs6+emm/ac6%"FqK-8*oIp><pnjsK)sO6C%lRi?1!^J
c5K.JK;phr=tc^@ihjsmrO?`N!]aRib[*C%Mj&O=O'E$t3&9$LpOOF[<SG-sH5nqDe%T>?"gE0KXLe<MUUece]9,pgHQ"Ol_['8M+?S\Zb9q"?P>0']j
>Rr&-sA='P&V5\bY2_&Ttt-=l#1-L=jc7TjDsp_H9$W%Omh;Dk[;V4h8',YWHg58ZnQ[Yj;X:EJ\a3(QCu^j+su&YYABjf%Tt4TST0qZI&rarQmuWeBI
"H^K"4-@Frh!nR0#8#E<\0);%O0CM^*RM$"RU&DD'&d4)i%L;$="5jcBm\#I)%)Krh!tl:e>8a;X9l/&9K%TgDVc2W6_O+P%Eq]`oMLc)r`BgR2/RI-]
_g%L,tdFc7]hQN5+.cEjdRO77o+M/"T5b$$T@m*J0Q+(]IGYlsLI25ZYWo$M6O`(H9,@-aaj=0pJO-I!$p:7jDF3-Id#bq,l]81JLZS#E12mBDtJ/[4S
!;28gPf)_YR7d+\Oa@&6jN9R.9[!CDChVWtr%ElNm=@B[hDA2;iWrUb_:Kpl#1MOITl*-pbaX;rlMeWL;D2)6+!?e8E_hQjLkA$JoBO2\G^=d+^ZF[Cb
?=4!X<IQBWaYec7B8?X!,F=>\9q0^mFc,cGo#"h')N84`G%e*In?6DpUUa+B[`3uRU[.U&:sL)@SEl$a.JC&GlP6I=NP("ZOVQ'?.D9T)dCQg?#qfMA(
XKOnOBGE\3FZ4Ka)XJ$drjiseck,s<Xr_ViG-G.X,&4##DqFML^]N\=t`[T;m$5@&ZGa^Cs>`Nd(+?i",S2<#_G_n<9IsDX5ONKJ1M^Ao>6=bZG6iM0`
8mP9Suh1?_1j=Ki>ibU4Fbe+>[;Q4hc/U)u4n:?[\hTn^[\,JPOj<]u(P<g2[I$fo0>ca>>>>n/<GSU4iJ,L,9A.LC)2DQ,un&,tK9_`&P/V!(^YPHlI
rD7FL00isG99?s_((ic#-%#:j&U&*R5bN$jRiC9q.]A>Z5S&7YH_E%2U/;mI/($-CL;!80X0cA":-Yh:WIU`:I>H26IaYomU9?]O[A27`D&H3+QD<h4S
IU))d@N$7he8</0ronHp'qY&)tikg5.FLb`C]E'nQ"JKn.iBZY(&u<m&"(u!!KO!X7p,mkRcj;5ulN7L@/V1;:GR3MNGRj4:qkc[-RlrAgY+TN%489AK
VMh2C$kNT/$pc2s(T?dA#C;M_Pc&?)YN8p<^B)3d'#ln#eI?Kg_(ORM9S9ZlC=a%8ZA8]UG+ZS8E3sWJ=5D4[>o$7:mnJejASI_Y\t8G'2#,%TNfJ0mj
ut=;`p=ZUP1X\d$h<PkKW=S(p@KmI#rsu45\DN.7M6,mi"8[5]HUC=;;;WZ/Z?F+CWR.LMoS%'AUet&r9]UMMT&m*VujVA/gN[(aN">Fgm;nMdWJ4H]r
t7nOLGp6%X8s(\;'Mn2\GB8I/*e]-gX=ON$(PTb5q:JB?tc'8Z)eoW5EDTQouV#rMgDH/IDuDc=mA?#YsOB`I$I5&/'I[2#mdKMBr,6,XqWKKT6@48GH
>\2?m8P@@G^N=?n<ZJX@,?CR80KrgR1;:h:,I%`mhfbnd,k]S-h'41b*Y=B:R+h82*!4Tta`D1DoaeL0.o&uZmj_CdOk(b(q98_7m/MD/!c4]p!K`gPK
u.:Z'S4=*suZ,CX%HIRIbZ2@$uia"^$;f4bh"E+N`pKWIHfi7+2q.s4WRi:6d9QN%p_r$E7ANHO)*$0T>gLQ7aLSd(VW7Nd;R1\lm&cel?,KXWm##)(W
)$kQD%2hVmZQ1(lX/^^Ci]u+XTN^nq_rH@*Qn4@R[PT+DjX`VY;g1N_UNIf3A6n(&+\Y!4r\u`u%LFi/>[XQUSTQ(hDb0#-ChqE^Jq"p"J`5Aa":L)YO
G@Y\s!bOp3fU2u9%'kpIgrQP]_q:iO?B.!IWKUj*!(_mJ,S,BFh-pX.hI,#.$U%^#MZC*COYA`K6;*G2Ro`N/_&+.70]JuiU.%QQf-J)2Pkjs#NH&TAZ
@d!`jcje)u#HEYXNF9<LacQgY%):Nn-c\@*lB/ZSQ!R=REpA*n3^)P.\8_Vp%?H6^KNUOcThkm%>Dk<]S\1YXa"?!7:7=nQ2)/'g!tlC]VKPVBi>e@2:
nJ]!.8,i,&FdGX.1n%;+P*HtAp-TRhZ9Lp`((@FWXY0TLe`HUt,Xa-&COn-#6$)c%a(3LWse1f[d4!T7^dcR.gR$3s`J@7,,3nIXt^iu;$:D(Ypcke^u
q(m:/EjsJPO_2YG,D[]0.@dPQ:Tf3qE;Lpb'B)9k2Ek\AE@ist^\i..fKeBXLV'N==2&.a0\S$Cc>CV:5Kg_oK"HYU?9l7>?)T(LRmCqU8['&Cb9=jt"
!?-CTY3Y&<'0tbl3F5LRWVJl?FP\U@=i1G:0E'4CQLCbLW-mp]X9uml<bS)Wo-^j?[s1!hEH($*c</#AXV/._[Xf,%[+ii>Ck[C[eF1i)\*4MGpBk%(B
0Tb>EqB_7+%dWb/%o2*f,0L&UVbC2I9kH(O/mKD'jV'^X7PlDX?.lR\Mb(-=/.V)B*V:Bm)@:4Y<GY2)`&s=[(hhiM$aQFMHFD$c;.^:$ZkC1+-VdX,@
k#jGVIUI6te&@'fS7'CD1s_hO`0JBF-B-1Z7$2Kl^I<ed)9DoM*4(EZp=)hM_b#S&W@l7_dIac^m7Jna]+2fPL2#iND57gOiqp(4Vd@kTM?j"'$rF:6g
$_ljaW0#?:d+/75T:ll_d\0uX>E"Y"(pZOMB_,bqeHL-QC;7.bBaOHJV'dggXFc:ju<OlSU^ZW:e.=ANj#(.-]u`&`+$3B]Fm>^2_q;Wr[+i$iU=rQ1J
n[?">TZ"gSh$'A"!Jd7f@?2f\8ZfrkUdXTmk]QrJ*f%PqQ/T'uC0i/5u#gT<hkIoc$M>W\g9q@@9pie"[QFL:TB*.6!*Fjpr+AB09b&5:@b"<'OX,8!-
43h+t>b-k(*&_u[Huu/OFB;%"EBH[L-@P6_nl%T'O8ruHZ^BbHT`7PHBnu)qFu)5T3_\8u+r+*9-R*@.>C6s&9G.9J.[Su#Me]k-;5f><.s!.;Q5*PdN
a@1tLETC*b1`W(b8iOckf1ic.:aco6c+gS7r^F57`0JAe,>)9U8Q1uZ\RN>pRagnge:hrQ@gRTd%do`qi5^e#sjF@!;#isJ\6?@KN/:ATcMaGW1s,#oe
oTX+X6TorKmO3I$d43=npnRli.nb9:rAk6*3/3X7L=2NY`IWXSRuSl$";Can5C<q[R*9fJ1b_)i4ZYS<<V%5L6e#jpnG7fSrWY;+mHIDaqs^)!Ju:h`^
<:nk<B7^4^*N3b#*r8LJK@7_/nB-fd^FniS"BCsBddDj5(L&\EgAQqbhblRh'YKt)E,7[JGc/hmCBERlgaUFi.P@9fX\Z=3OB\-tkI9m^M)?+Lcef-/'
X"TsKu.EZ6Y2aX?;>nSI&>QJcHjjq<2b"<[-=GI:c<G,#qC,pjoGXuYF`0<dX:"sY.]S]O-mWI08BY%X9Y[L0P_tESpPmAMgWCYB88IQuM/]]qeQDcf;
i&IXaY&s,+SG1XhhXck<_OE,0V%Q^XFCnqEIFq>hiPkL1k8<)"P9PYLU+0Sc7Lla+i?AW(GOI`h:Yrc(%XSH<N:%4/K*Uo??P!.b#W3ooULapZirch&c
n1Xb3F*Yhd0m37[(<26fE4ED+;^ZC5=TiE8.dP<]iMDY)n@0EgWk**ZW&u9TMtPVDV_L(FfkF6RLN0J$%q_r7#;.4PT&`tQ>9EV\!PQs02AMr6rYM6ZB
u??_&7HR7]M?j/1s.MFT'^/3S-"A4UX5tjJDbuo6[Ac1d][%GXUdF,QFE$YkQ7&cZJ5R%7H![K/_+8*A%53DP>4'7d_d(Yhm6j<&%@.-5U5[PjS,_1(I
57/"mG:bVL'G<(Nc.bobV^LJ[(\XhA?hjoenRDjEC:$Y4t.96=[+0KT8>9[\6tP)TSXdtSCGD&VM3o9NrAB9_`1*9LFn]pHin,H^M'I1XaF`M3/p._<+
rN1Di6:#!@.r*Yt4&^SpXLl6?Md,7=(8BriDQ.(B@MR&W_YP-UX"_SX*WjA(hY5(XeT<L5OS'W#e'Zad#%X"I@+(h1@<r1k(ENkQlL0MY%Enl=CbB8nd
@V2bV]f6s%j^;$E\/+=^ooXjF&0X"L9(Zf:IQ"H+NoTAG*A[-4@'@?1\C-PpNYga:$*'5dVEL]mQ-ZK4N=@ehFVY0G"l\BU\M!mdC^9"DgJ8'FK5b3"c
SOst`M2fm4C8`ePV$#^JJs[-/=T*%C^7Qshs]#7@ctWp?b#MBAaHhQ#t;%aIRjk>?6sIe0qj,WgYcMR*%/qbBs!&0+;%]WE!P8%'draNpA/cn*$WE%`1
r^T)7/<'=;>1*Bgnq-af@C]+(kL;=[+r"mRY38lFIqoLuHq+k,2KQdnq(YIl"l=p3^&hB$Aau'aHAgK&,(<n%$WRqsb/tO)?E/^cL%&FP=jCj_&#\^dl
858.u7g"`r[:M3`eII`3.>4.D;W:T!11@s[WafH2"*]e+3^*`g5]e/U^gR,eMo&dS<pOrX($L8:rGGi5j0K?TQq`J=%j36$9V^jRXe?H/0'>dbhW=VDY
:4&Cl+.%H/1aLGYGeJP3+f2b2a;A&&m=%._7HkS3`]foon:q9+U*3tObG_s>D,U,:?3&lSjh<fro0%gOf]7/oH'0(`U>1WEXAf:R_D6tn;s3+Wf1AJF1
hH4%`;RgQ<Ja+oth5&+%73D*DG3VNs,/'7ZGZJ>l\&`M%Eu]UlG40n_&+MSuoM,&I?$-m*E1^`MJ,r?HItA4*s!8-[k@jfra:2>*&^AJ;Pd]:DCZ;]<Z
`5.g]J/KCd6Ns5,0@XuVYY\n7%/r-ODI[CMDIlknj.QYW>@M&.b.2KQiea/&aRdDd3t$\9bXIRQ'WYA*')[uVPpNHAJHnrl_Z\&nV;Eq[3'Q,+LnCm[c
jm-ZH$r]9[Z('9?h's2<OnW_Um0+#q=FiUgaW+aOf<M/\/MF\=&]ORAf3Oe%V3'.VU$Xe.)V'1_VM/-2QEm,=\+Y3]3+`AjeN6SsH]UM$hSsT1._i:j4
pW\,gd\M,p<.n_tjao\7pQ)%eS1?[VUcP;(Ci%\@k,J#`=V''27r=-KouPE=RE(GH@gpF@=p]X333_OR=ErUA^ZHZoLsl<m"g(KgP;+JUa*fJ4DfHiQ/
s*AhRd%Ek8+a@#);/[?gu$b"ngV,?C7+b:1;M3?jI\R)N%.\qOq1n-$SFI@23fd(k`"Pi!"Sk@qMDRl9Rk#"o=G2GE/q;hE;5'q;I(FdqSlr!P)pa8a]
r%Id!$Fj(_3O]AT0/jOTe&,&;+d/.fme$bg!HPW&W'W#CgbH*mBXZ09A2$JDXF912_e:[1a9@ekUuTU`4,/'^8ZK*)Up2/;LIXM@2lHIr,DX(@4Mq&1!
#n+Iq>BW@093s2lQ2Tk9+SSE_p<\7\U-j3HGi1WP3:.t*'k<pT/WhGU1\*e*pIsW&\6s)(s'I?r&XlOq9(-M*,"4prr0\2j7!$F5Q:Y3r8[8Gk<JtF?i
KTis6CbVs0)Itqu7])jc>Ip4F;gNEDX:1j7gLsG'I$JPY]/6HB<:;J,5X2Ns:L;]V8LhXp7RD<F$GiC8f#uFjF'DSW?j7UP_\mLGlHo<;BW_p67IS'tf
,tQbb"''Ko&fZKi,!Jg'0sC0I4g\Ja58O]3`kL9\;)-5CU61_./\M$'ugjkSg4W0K[cfX5"hl-r!`U&T*'DX3HYp3p&;U?f<]8-+/RS+sct;45P;@VbW
Kd37o@]mF;DR?c@(+=0/8ffOC!53ZjQda%q`K!8+tYZh$VC&tGkPlg$@*&&UW_'j)5Dm3Wd?N0ldnaRPBWIAb=a$>E`?Tp^"Hlkm1W"<]-4,i3[o8\C7
qHj<Q8]#C49+582&r@oj&]RI2OSkpu4&bG$^%V]e!lTY6CH+;<YpR4d.[l./:Y#XN$[+3->/FpgKb>"4aiT=F[\#JAK^\-Ik>'p)Y[j/cNp^n/N!."\F
cuqg-R$&a+GDp393R,&`qOF\72)dbJf:,7\^\&DlSO=YePG-g"\p'f1ZHr.L*Ou.D'R>5)B1>%h7L]@ReBaOO07d]$+Nt:#rqOKkTFd$Kf&^p!TnY\:7
Ook8S7IfDAg*FjVg%+Pf0n.n%\rNc)r1N;ej,]Q5QPW7])#qDgBCe=)s--G[!cBd+[&HJY?_(mLUDjkda/7Vo8`!IZ0&.\h:!458hqaN";t7kH1%RGU>
c%Aumtf'bZiq]QV6#/Dp9*98a57__hiHQ7T/q`3Gq6IF-k->(hip^0rBFgCF^7l'6P,%^*=ulhpkO[qP]/HpB(eX,7kgd(s695hD174e%Q@oZ#mj=AR;
SiGAOlX73-UG5JW3:i:ADrEes,`T735^_9Rhi]+[O1tW%YCO'g/H[&qdl@>Sjec]R^P5/oJn`L1.>nuZ9"^0=$*+o8>QG]<pUi,YM+;@UPDCZa:Q&aAc
#U-"Wi"dR&_-G;i\27eYE/Pf/EP1)a?q8YSCpGAHPRbK5r(*EY%%lM-UJ<t]j#;U+"pQOU[aMUKOR\n<8?BI8@5)R7]`u"V1Qa)L9U6G@8<*E[5eSk)V
p=r(^E<6(E8V6*_.RLMGfgpaCPXYhpJ/7uNT)i\hR@V(J4Xol=9Jsf5_iB`*6cuMkRDR4k/nV8:c/JaK7$co:*QY(Q?lXln$e;Qq02n0MI&+=j3ZB!LN
?d[Ns)WXUfe7p\bjhR:1#rT47[Z^Fqg09R"nk!hc$d):h4*K&7c8o@!QuPSklf1&lF#.m097%Z;1Esf)LmnGRuni.NR-l<eR@qK<I:/FA5YZOa(QQ$`Q
FVos2IIk3J=2AfIE-Y*d?N>^XtJ\`QL&ea>,k)L0fSmd;YW!fj3ShW;#EU3qI)>e]*u]^;<pa.^pB<:N[7?k""H`EB.`2CeERiC8#Y\^P((&[kD=@*-`
!2C&NJ@\\TXNdpI8CtIK<-BbFCPN)oX.%0Vj5EN1T>hK9Z9cSC`G-C8-4@*4SWQ\Jjo.Dk<4-LWYU4B(#9t-J('DkWDTC^H:qIY*"aCZcgcCZ>m#V[a8
`7Om(9C[PPK*o\+b#ItgPNB/<bUt,Q*n+cmHDpuS'&G"+*2iHnLh?FRRouc<qOJ!(D0d=kMgY@)nr_aQq?8:)?,Uh%>gh?1q&Gl2i]r]Kd=1QRF&$5W\
]ka(YO8PPB^)PbZJeAKn?T9F37Di\>Tb.jrC4n(eN8>OlCX`&4jet:]k4WaYDR\&A4GZ&So<$b)%fS)n>?Z/pZ$1$e?MNk2sKi1q<;Kkr9a'1+2<<slK
BmN*Y$;*UMo.1L*tlq%no3dg@tslC_u1[T8ucUe?Z,/9RBA+5"tiFGTN`;8U)/NT-`GC9Ku=i<LA49X=m8^9Z"PukuUH$)5^bJX4]1Y`BjjfO\YHM.sI
9I<Q#?@DKMZM9!\O[$*?2tI^]`Y"E`7M97o8Zk5::[s$WuJ#'RM#cN9f"QY,j0Y/*hFG`X(MD8[@e.\=cT+T*kQecjK/'pB)R4+W&A#iu-`&6g618PjM
)]1ES-]3b]uQf!Ng9)+"amhXe60jY"6khObQm2;B>Vg%A4d?u$3^YeJtNBO34HhZuY`]BIJ]RY!!0dU=;h"snb3tg9MZ50O8>XJZV=tIB`p"mIP&.eNu
_#nM3]Llnp]f$igAn0u2=eD2_X%l?3GAlZ@I<;2t"CB&n18Ef"N%t-_TP+d2iY_8"X`<ZD;]b+E9/>n(G4>Via2uec@`"5g\"P`FBP?%^!YmY8aRT/6Z
NEP(c09i2cKu:$Fs<6T#)fQATQe:/H7>rZrA=GG%$SRcr"4BA9>g5WkOUNX"$^.gi@F^!1(B<&kGpH;$iGCCL4:hnCT@\.fH+U'2<t>.Us3``A7i^)"3
rc+F?G7"H6%R?l'8)sCY2U=\9WMa<\n!>Y4o'QW?;H[<,oF$iCo]03m@QamW*6VZeSXM.eiSm<_$Hqh/1Wg;HI+mL[jeJ2ttNA_4;ek5j!?XKm?E*8Fn
Mm:1)Xd;#L=qOpp8"'''
	exec(zlib.decompress(base64.a85decode(_SRC_B85)).decode("utf-8"), multiCMD.__dict__)

version='0.53'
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

CLEAR_SCREEN = "\033[H\033[J"
EVENT_LINES = 10

class Screen:
    """Prints status tables. With redraw (-s on a terminal) each table replaces the previous one and
    recent messages stay listed under it; otherwise everything is appended, which suits logs."""

    def __init__(self, redraw):
        self.redraw = redraw
        self.events = []

    def event(self, message):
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
        lines = list(notes)
        if not self.redraw:
            print("\n".join([table] + lines))
            return
        lines += self.events
        print(CLEAR_SCREEN + table + ("\n\n" + "\n".join(lines) if lines else ""))

# Prefix each btrfs command with sudo. Set by acquire_root() for the per-command fallback.
USE_SUDO = os.geteuid() != 0
# Whether that sudo runs plain (not `sudo -n`) where statbtrfs has no terminal: acquire_root's plain
# `sudo btrfs scrub status <first btrfs mount>` decides. Library callers that never call it keep plain sudo there.
_PLAIN_SUDO_WITHOUT_TERMINAL = True
MAX_PARALLEL_COMMANDS = 32

def _is_root():
    return os.geteuid() == 0

def acquire_root(argv):
    """Make the btrfs commands run as root.

    Non-root: if sudo allows re-running this script, re-exec under sudo once (one prompt, two where sudo
    remembers nothing, timestamp_timeout=0: the check below asks, and so does the re-exec; one sudo log
    entry per run instead of one per command). Otherwise, e.g. a sudoers rule that allows only
    btrfs, fall back to running each btrfs command through sudo."""
    global USE_SUDO, _PLAIN_SUDO_WITHOUT_TERMINAL
    if _is_root():
        USE_SUDO = False
        # glibc (EL7's 2.17) writes a program's abort, with its backtrace and memory map, to the controlling terminal
        # unless LIBC_FATAL_STDERR_ is set. btrfs-progs 4.9.1 aborts in some commands while devices are added back to
        # back: on a terminal the dump landed on the operator's screen (470 of 2,483 runs as root on a pty, measured on
        # EL7), and the reply statbtrfs reads held none of it, so a `device stats` cut short read as whole. Set, the dump
        # goes to stderr, into the reply, as with no terminal (0 of 2,469). sudo's env_reset drops it: root only.
        os.environ['LIBC_FATAL_STDERR_'] = '1'
        return
    sudo = shutil.which('sudo')
    if not sudo:
        print(f"{RED}statbtrfs needs root: run it as root or install sudo.{RESET}")
        sys.exit(EXIT_FAILURE)
    command = [sys.executable, os.path.abspath(__file__)] + list(argv)
    # -l: may the user run this exact command? sudo asks on the terminal, not on stdin. It may ask where stdin is the
    # terminal (a background job then stops at the prompt until `fg`, as in 0.45) or statbtrfs is in the terminal's
    # foreground (`statbtrfs </dev/null`, a pipe, nohup in the foreground); elsewhere (cron, ssh without -t,
    # `statbtrfs </dev/null &` in an interactive shell) never wait for a password.
    check = [sudo, '-l', '--'] if _stdin_is_terminal() or _in_foreground() else [sudo, '-n', '-l', '--']
    if subprocess.call(check + command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0:
        os.execv(sudo, [sudo, '--'] + command)
    USE_SUDO = True
    if not _has_terminal():
        # No terminal (cron, ssh without -t, mssh): plain sudo can't ask, and where it wants a password PAM counts each
        # refusal as a failed login (pam_faillock locks the account for it); `sudo -n` counts none, but also refuses a
        # sudo that signs in with no question (an ssh agent, Kerberos) or asks an askpass helper. One plain sudo of
        # `btrfs scrub status <first btrfs mount>`, a command the first poll makes too (where no pattern leaves that
        # mount out; where the kernel answers for a filesystem, the only one a read makes), decides: the same sudoers
        # rule judges it as the rest (a rule that lists btrfs's subcommands refuses `btrfs --version`). Where it runs
        # (NOPASSWD, a sign-in with no question, an askpass helper), every command runs as plain sudo, as before; where
        # it can't (one counted failure), as `sudo -n`. With no btrfs mount no command runs: no probe.
        mounts = find_btrfs_mounts()
        if mounts:
            _PLAIN_SUDO_WITHOUT_TERMINAL = subprocess.call([sudo, 'btrfs', 'scrub', 'status', mounts[0]],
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
    there it runs plain only where acquire_root's plain `sudo btrfs scrub status <first btrfs mount>` succeeded
    (_PLAIN_SUDO_WITHOUT_TERMINAL)."""
    if not USE_SUDO:
        return command
    return ['sudo'] + ([] if _PLAIN_SUDO_WITHOUT_TERMINAL and not _has_terminal() else ['-n']) + command

# Each reply is the command's stdout, then its stderr: btrfs reports some failures only there (`scrub
# status` that failed to read the status file part way still exits 0). The parsers skip lines they don't know.
def execute_command(command):
    return multiCMD.run_command(_as_root(command),quiet=True,with_stdErr=True)

def execute_commands(commands):
    return multiCMD.run_commands([_as_root(command) for command in commands],quiet=True,with_stdErr=True,
                                 max_threads=MAX_PARALLEL_COMMANDS)

def btrfs_not_found():
    """Whether btrfs is missing from PATH (multiCMD's quiet=True hides its own "Command path not found"
    line). Behind the per-command sudo fallback, sudo's own PATH decides: not checked. run() asks it before any btrfs
    command, wherever there is a btrfs mount: discovery reads the kernel's fsid, which needs no btrfs."""
    return not USE_SUDO and shutil.which('btrfs') is None

PROC_MOUNTS = '/proc/self/mounts'
_MOUNT_ESCAPE_RX = re.compile(r'\\([0-7]{3})')

def read_proc_mounts(path=PROC_MOUNTS):
    try:
        with open(path, encoding='utf-8', errors='surrogateescape') as f:
            return f.read().splitlines()
    except OSError as e:
        print(f"{RED}Could not read {path}: {e}{RESET}")
        return []

def parse_proc_mounts(lines):
    # The kernel octal-escapes space, tab, newline and backslash in mountpoints (e.g. \040).
    mounts = []
    for line in lines:
        fields = line.split()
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
        with open(path, encoding='utf-8', errors='surrogateescape') as f:
            return f.read().splitlines()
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
# transaction to commit and returns success, so the call changes nothing on a read-only filesystem. Measured on
# EL7 (3.10.0-1160.119.1): forced EROFS; a mount beside a remount, and `-o ro`, success. Decided by the errno only.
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
#   failed         device stats' own lines for a query that failed otherwise (from the kernel, none: no reading)
#   counters_only  every device's counters came back, and nothing else
#   answered       none of it can be sudo's refusal: the kernel's always, the commands' only where both replies are
#                  btrfs's (command_reading); _unclear asks for a second read only then
#   show_said, stats_said  what the source said, for the note where the filesystem or its counters could not be read
Reading = namedtuple('Reading', 'shown used paths missing counters no_counters failed counters_only answered '
                                'show_said stats_said')

# Where a mount of the filesystem opens, a read asks the kernel what `btrfs filesystem show` and `btrfs device stats`
# print, with the calls those two commands make themselves: no btrfs process that can abort (EL7's btrfs-progs 4.9.1
# does, in get_fs_info, while devices are added back to back) and no sudo that can refuse. The four answer a user who is
# not root (measured on EL7's 3.10.0-1160.119.1 and on 6.1). The last scrub's state is only in btrfs-progs' own status
# file (mode 0600, root), so `btrfs scrub status` stays a command. The numbers are x86's and ARM's encoding; where they
# fail (another architecture), the commands run.
BTRFS_IOC_DEV_INFO = 0xd000941e       # _IOWR(0x94, 30, 4096 bytes): devid at 0, path at 3072
BTRFS_IOC_GET_DEV_STATS = 0xc4089434  # _IOWR(0x94, 52, 1032 bytes): devid at 0, nr_items at 8, the counters from 24
BTRFS_IOC_SPACE_INFO = 0xc0109414     # _IOWR(0x94, 20, 16 bytes): space_slots at 0, total_spaces at 8, then 24 bytes a
                                      # slot (flags, total, used)
DEVICE_COUNTERS = ('write_io_errs', 'read_io_errs', 'flush_io_errs', 'corruption_errs', 'generation_errs')  # their order

def _u64(buf, at):
    return int.from_bytes(buf[at:at + 8], sys.byteorder)

def kernel_reading(mount):
    """The Reading of the filesystem mounted at mount from the kernel, or None where it can't be asked: the mount does
    not open for this user, what opens there is not btrfs, or a call fails other than below. BTRFS_IOC_FS_INFO gives the
    highest devid; each devid from 0 (a replace's target) to it is asked with BTRFS_IOC_DEV_INFO (ENODEV: no device
    there; devids are reused, and EL7's device count leaves a sprout's seeds out, so the loop runs to the highest, not
    to the count) and BTRFS_IOC_GET_DEV_STATS (ENODEV: no counters kept, as EL7 for a sprout's seed); the bytes used are
    BTRFS_IOC_SPACE_INFO's, summed as show sums them. A device is missing as show tells it (_device_gone)."""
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
    """kernel_reading() of the first of fs's mounts that answers, or None."""
    for mount in fs['mounts']:
        reading = kernel_reading(mount)
        if reading is not None:
            return reading
    return None

def _space_used(fd):
    """The bytes used of the filesystem open at fd, as `btrfs filesystem show` counts them: the used bytes of every slot
    BTRFS_IOC_SPACE_INFO gives, asked first for how many there are."""
    head = bytearray(16)
    fcntl.ioctl(fd, BTRFS_IOC_SPACE_INFO, head)
    slots = _u64(head, 8)
    spaces = bytearray(16 + 24 * slots)
    spaces[0:8] = slots.to_bytes(8, sys.byteorder)
    fcntl.ioctl(fd, BTRFS_IOC_SPACE_INFO, spaces)
    return sum(_u64(spaces, 32 + 24 * n) for n in range(min(slots, _u64(spaces, 8))))

def _show_size(num_bytes):
    """num_bytes as `btrfs filesystem show` prints FS bytes used (btrfs-progs' pretty_size): whole divisions by 1024,
    then the last one with two decimals. format_size divides exactly, which can differ in the last digit."""
    last, unit = num_bytes, 0
    while num_bytes >= 1024:
        last, num_bytes, unit = num_bytes, num_bytes // 1024, unit + 1
    return f"{last / 1024 if unit else last:.2f}{_SIZE_UNITS[unit]}"

def _device_gone(path):
    """Whether a device is missing as `btrfs filesystem show` tells it: the path the kernel remembers for it (none for a
    device the filesystem was mounted without) does not open. For a user who may not open it (EACCES, EPERM), whether
    it is not there; a path under a folder the user can't search counts as there."""
    if not path:
        return True
    try:
        os.close(os.open(path, os.O_RDONLY))
        return False
    except OSError as e:
        if e.errno not in (errno.EACCES, errno.EPERM):
            return True
    try:
        os.stat(path)
    except OSError as e:
        return e.errno in (errno.ENOENT, errno.ENOTDIR)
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
    as root any, behind the per-command sudo fallback one with glibc's abort line), the second reply kept: on EL7,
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
    """Filesystems with any mountpoint matching any pattern (substring glob); all if no patterns."""
    if not patterns:
        return list(filesystems)
    globs = [f'*{pattern}*' for pattern in patterns]
    return [fs for fs in filesystems if any(fnmatch.filter(fs['mounts'], glob) for glob in globs)]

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
    reply; behind the per-command sudo fallback, one with the filesystem in it or EL7's glibc abort line (lines btrfs
    wrote, which sudo never does). Any other reply there is never asked again, and nothing beside it is (_unclear), as
    each refusal of sudo can count as a failed login: sudo's refusal; an empty reply (on EL7 at a terminal glibc writes
    its abort to the terminal), which can't be told from it; and btrfs's own "ERROR:" line, which is btrfs's but not a
    shape this rule matches: it recognizes the two above, not btrfs's error texts, which statbtrfs does not control.
    One with no filesystem in it that is btrfs's is read again once, at discovery and in each read (discover_filesystems
    and poll_filesystems, which ask show only for a mount, or a filesystem, the kernel can't be asked about)."""
    return not USE_SUDO or _has_filesystem(show) or any(_ABORT_RX.match(line) for line in show)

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
# stats` or a `filesystem show` reply: a line the btrfs process wrote, which sudo never does. It only decides whether a
# reply is read once more and which line a note quotes, so a prefix test is enough. With a controlling terminal, EL7's
# glibc writes it to /dev/tty instead, unless LIBC_FATAL_STDERR_ is set (acquire_root sets it as root; sudo drops it):
# behind the per-command sudo fallback on a terminal, such a reply has no line btrfs wrote.
_ABORT_RX = re.compile(r"^\*\*\* Error in `btrfs'")

def parse_stats_enodev(stats):
    """The devices whose query a `btrfs device stats` reply says failed with ENODEV, in order."""
    return [match.group(1) for match in map(_STATS_ENODEV_RX.match, stats) if match]

def parse_stats_failures(stats):
    """The lines of a `btrfs device stats` reply that say a query failed with anything but ENODEV, in order: each names
    its device and why."""
    return [line for line in stats if _STATS_FAILED_RX.match(line) and not _STATS_ENODEV_RX.match(line)]

def command_reading(show, stats):
    """The Reading of a filesystem from its `btrfs filesystem show` and `btrfs device stats` replies, where none of its
    mounts opens for the kernel to be asked. answered: both replies are btrfs's. Behind the per-command sudo fallback a
    reply with no line of btrfs's can be sudo's refusal, and each refusal can count as a failed login: a show reply is
    btrfs's with the filesystem in it or EL7's glibc abort line (_show_answered), a device stats reply with a counter,
    its own line for a failed query or that abort line. Run as root, every reply is btrfs's (btrfs-progs 4.9.1's abort
    can leave glibc's lines only: acquire_root has glibc write them to stderr, into the reply, not to a terminal)."""
    _uuid, used, paths, missing = parse_show_info(show)
    lines = [line for line in stats if line.strip()]
    failed = parse_stats_failures(stats)
    answered = _show_answered(show) and (not USE_SUDO or any(
        _STATS_COUNTER_RX.match(line) or _STATS_FAILED_RX.match(line) or _ABORT_RX.match(line) for line in lines))
    return Reading(_has_filesystem(show), used, paths, missing, parse_device_stats(stats), parse_stats_enodev(stats),
                   failed, bool(lines) and all(_STATS_COUNTER_RX.match(line) for line in lines), answered,
                   _said(show), _said(failed or stats))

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
# its lock: rc 1, no reply) or read (at the very end of a `-B` scrub: rc 0, and a reply that says nothing).
_SCRUB_READ_FAILED_RX = re.compile(r'WARNING: failed to (?:open status file|read status)\b')
# What a failed status read shows: nothing in it can be trusted.
SCRUB_UNKNOWN = {"scrub_status": "unknown", "scrub_time": "N/A", "scrub_rate": "N/A", "scrubbed_data": "N/A",
                 "error_summary": "N/A", "has_errors": False, "no_record": True}
# A scrub that stopped before covering the filesystem: cancelled (aborted) or its process killed (interrupted).
SCRUB_INCOMPLETE = ("aborted", "interrupted")

def _scrub_answered(reply):
    """Whether a `btrfs scrub status` reply is btrfs's, so that asking for it again can't be refused (reread_unclear,
    _unclear): run as root, any reply; behind the per-command sudo fallback, one with a line btrfs wrote (its first line,
    its WARNING, EL7's glibc abort line), as a reply with none can be sudo's refusal, and each refusal can count as a
    failed login (_show_answered's rule). On EL7 at a terminal an abort leaves the reply empty (glibc writes to the
    terminal): not asked again either."""
    return not USE_SUDO or any(line.startswith(_SCRUB_REPLY_STARTS) or _SCRUB_READ_FAILED_RX.match(line)
                               or _ABORT_RX.match(line) for line in reply)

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
        elif "Total to scrub:" in line and scrub_data.get("scrub_status") != "running":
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

    # A reader that lost the status file's lock to another reader gets no reply at all, and one whose read failed
    # part way gets a reply that reads like a filesystem never scrubbed: neither tells anything.
    if (any(_SCRUB_READ_FAILED_RX.match(line) for line in lines)
            or scrub_data["scrub_status"] == "Never" and not any(line.startswith(_SCRUB_REPLY_STARTS) for line in lines)):
        scrub_data.update(SCRUB_UNKNOWN)
    scrub_data["answered"] = _scrub_answered(lines)  # reread_unclear asks it again only then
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

def filter_recently_scrubbed(filesystems, exclude_recent_days):
    """Split filesystems into (kept, skipped): skipped finished a scrub within exclude_recent_days."""
    if exclude_recent_days <= 0:
        return filesystems, []

    now = time.time()
    cutoff_seconds = exclude_recent_days * 24 * 3600
    kept = []
    skipped = []

    outputs = execute_commands([["btrfs", "scrub", "status", fs['mounts'][0]] for fs in filesystems])
    for fs, scrub_output in zip(filesystems, outputs):
        scrub_data = parse_scrub_status(scrub_output)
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
    filesystem show` reply), or not every device's counters only, polled again once (one batch for all of them), and the
    second reading kept (see _unclear). While a device is added, removed or replaced, the kernel and btrfs's own
    commands answer for a moment as if a device were gone: the kernel lists a device it has not opened yet, `filesystem
    show` marks one MISSING, `device stats` answers "No such device" (btrfs-progs 6 then stops), btrfs-progs 4.9.1
    aborts (in `device stats` and in `filesystem show`, under back-to-back device adds on EL7). Each moment is inside one
    run of the command, so the next run is mostly past it: asked again at once, 624 of 624 "No such device" replies were
    whole on kernel 6.1, and 154 of 167 `filesystem show` aborts of btrfs-progs 4.9.1 on EL7 (as root; the other 13
    aborted again, and are counted); a reading from the kernel needed it in 5 of 25,538 runs on EL7 and 5 of 9,740 on
    6.1. EL7's count (kernel_devices(), not flagged) has a device before its list does: there the second reading waits
    KERNEL_SETTLE_SECONDS first. A state that stays reads the same twice; a healthy filesystem is read once."""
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
    """Whether a poll_once() entry may be read again: its reading says a device is missing (it or the kernel's count),
    has no filesystem in it, or not every device's counters only; and every command reply the second read would ask
    again is btrfs's: behind the per-command sudo fallback a reply with no line of btrfs's can be sudo's refusal, and
    each refusal can count as a failed login, so with such a reply nothing is asked again, whatever the other replies
    or the kernel say. A reading from the kernel needs no command (Reading.answered); one from the commands, both its
    replies btrfs's; and the scrub status reply, which the second read asks again too (_scrub_answered)."""
    _fs, reading, scrub, _forced, kernel = entry
    return bool(reading.answered and _scrub_answered(scrub) and (
        not reading.shown or reading.missing or (kernel is not None and kernel[0]) or not reading.counters_only))

def _kernel_counts_more(entry):
    """Whether EL7's count (num_devices less its list; not where the kernel has devinfo/) has more devices missing than
    the reading."""
    kernel = entry[4]
    return kernel is not None and not kernel[2] and kernel[0] > entry[1].missing

def poll_once(filesystems):
    """[(fs, reading, scrub_status, forced, kernel)] for every filesystem. reading: a Reading from the kernel where a
    mount of the filesystem answers (read_kernel_reading: no btrfs command), else from `btrfs filesystem show` and
    `btrfs device stats` of its first mount (command_reading). `btrfs scrub status` runs for every filesystem; the
    commands run in one parallel batch. forced: whether btrfs forced it read-only after an error (None: mountinfo could
    not be read; UNTOLD: it looks so in mountinfo and the check could not confirm it). kernel: read_kernel_devices()."""
    readings = [read_kernel_reading(fs) for fs in filesystems]
    commands = []
    for fs, reading in zip(filesystems, readings):
        mount = fs['mounts'][0]
        if reading is None:
            commands += [["btrfs", "filesystem", "show", mount], ["btrfs", "device", "stats", mount]]
        commands.append(["btrfs", "scrub", "status", mount])
    outputs = iter(execute_commands(commands))
    forced = forced_read_only_mounts()  # after the commands: as new as they are
    polled = []
    for fs, reading in zip(filesystems, readings):
        if reading is None:
            reading = command_reading(next(outputs), next(outputs))
        polled.append((fs, reading, next(outputs), None if forced is None else forced_state(fs, forced),
                       read_kernel_devices(fs)))
    return polled

TABLE_HEADER = ["Mount", "Path", "FS Used", "w_err", "r_err", "f_err", "bit_rot", "gen_err",
                "scrub_status", "scrub_time", "scrub_rate", "scrubbed_data", "error_summary"]

Status = namedtuple('Status', 'rows running problems failures notes scrubs')

def _last_line(reply):
    """The last line of a command's reply that is not blank, stripped, or None. A reply is stdout then stderr, so
    that is what sudo or btrfs said last: on a failure, why."""
    return next((line.strip() for line in reversed(reply) if line.strip()), None)

def _said(reply):
    """The reason of a reply that could not be read, or None for an empty reply: its last line, but where EL7's
    btrfs-progs 4.9.1 aborted, glibc's abort line ("*** Error in `btrfs': ...", the first of them), as the last line is
    then a row of glibc's memory map."""
    return next((line.strip() for line in reply if _ABORT_RX.match(line)), None) or _last_line(reply)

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
    was said as the reason), as in 0.46; where every device is also missing, the missing count is a problem and the
    exit code is 1 (exit_code), with its row."""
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
            notes.append(f"{RED}Could not fetch complete info for {mounts}{_because(reading.show_said)}. "
                         f"Skipping...{RESET}")
            failures.append(first)
            continue
        err_dict = reading.counters
        if kernel is not None and kernel[0] > missing:
            missing, opened = kernel[0], kernel[1]
            notes.append(f"{RED}{mounts}: btrfs does not have {missing} of its devices open (open: "
                         f"{', '.join(opened)}).{RESET}")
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
    with tempfile.TemporaryFile() as output:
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
# lock on the status file, flock LOCK_EX|LOCK_NB, so the loser gets no reply) or `interrupted` (printed for about
# a millisecond as a scrub ends). Both measured on EL7 (btrfs-progs 4.9.1): a collision in 3.7-4% of pairs of
# statbtrfs runs started together, a lone `interrupted` once in ~20,000 reads. Both last about 1 ms, so the next read is
# clean; three reads cap the cost of a real failure (an unreadable status, a scrub that stays interrupted) at
# 1.5 s per run.
REREAD_COUNT = 3
REREAD_SECONDS = 0.5

def reread_unclear(filesystems, status, unclear=("unknown", "interrupted")):
    """status, read again while any scrub reading is one of unclear and its reply btrfs's (up to REREAD_COUNT times).
    Behind the per-command sudo fallback a reply with no line of btrfs's can be sudo's refusal: it does not ask for a
    read again (parse_scrub_status's "answered")."""
    for _ in range(REREAD_COUNT):
        if not any(scrub["scrub_status"] in unclear and scrub["answered"] for scrub in status.scrubs.values()):
            break
        time.sleep(REREAD_SECONDS)
        status = build_status(poll_filesystems(filesystems))
    return status

def held_scrubs(mounts, status, since, seen_running):
    """Those of mounts to treat as running: their reading is one of the above and has not held long enough.

    since is this run's memory of when each reading began. seen_running are the mounts this run knows had a
    scrub, as `interrupted` on any other is left from long ago."""
    now = time.time()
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
    started = []      # mounts this run started
    adopted = []      # mounts that were already running when we tried
    failed = {}       # mount -> why the start failed
    via = {}          # mount -> the mount of that filesystem its scrub was started through, for scrub_interrupted()
    unconfirmed = set()  # started since the last poll, not seen running yet
    running = set()
    since = {}        # for held_scrubs()
    last_start = None
    status = None

    def start_next():
        nonlocal last_start
        while queue:
            fs = queue.pop(0)
            mount = fs['mounts'][0]
            via[mount] = scrub_mount(fs)
            # Forced read-only after an error, it would scrub read-only and could end "finished, OK": the error
            # comes first. Asked at the start, as it can happen while the run waits.
            if forced_state(fs, forced_read_only_mounts() or set()) is True:
                state, message = 'failed', "forced read-only after an error; not started by this run"
            else:
                state, message = start_scrub(via[mount])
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
            last_start = time.time()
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
            screen.show(multiCMD.pretty_format_table(status.rows, header=TABLE_HEADER), status.notes)
            # A scrub just started may not show as running yet: wait out the lockout before trusting the count.
            locked = last_start is not None and time.time() - last_start <= args.scrub_command_lockout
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
        screen.show(multiCMD.pretty_format_table(status.rows, header=TABLE_HEADER), status.notes)
    mounts = [fs['mounts'][0] for fs in filesystems]
    incomplete = [m for m in mounts if m not in failed and status.scrubs.get(m, SCRUB_UNKNOWN)["scrub_status"]
                  in SCRUB_INCOMPLETE + ("unknown",)]
    # Filesystems -d skipped that have a problem or could not be checked (their rows and notes are in skipped): they
    # set the exit code too.
    attention = [] if skipped is None else [fs['mounts'][0] for fs in skipped_filesystems
                                            if fs['mounts'][0] in skipped.problems + skipped.failures]
    code = exit_code(status.problems, status.failures or bool(failed))
    if code or failed or incomplete or attention:  # never a green line over a failing exit code
        counts = [f"{len(failed)} could not be started"] if failed else []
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
            print(f"  {mount}: {RED}failed to start: {failed[mount]}{RESET}")
        else:
            prefix = "was already running; " if mount in adopted else ""
            print(f"  {mount}: {prefix}{describe_scrub(status.scrubs.get(mount))}")
    for mount in attention:
        if mount in skipped.problems:
            print(f"  {mount}: {RED}skipped by -d, but it has a problem: see the table above{RESET}")
        else:
            print(f"  {mount}: {YELLOW}skipped by -d, but it could not be checked: see the notes above{RESET}")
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
            screen.show(multiCMD.pretty_format_table(status.rows, header=TABLE_HEADER), status.notes)
            if not status.running and not held:
                # The filesystems -d skipped are checked again: the run may have lasted hours.
                skipped, changed = recheck_skipped(skipped_filesystems, skipped)
                if changed:
                    status = merge_status(kept, skipped)
                    screen.show(multiCMD.pretty_format_table(status.rows, header=TABLE_HEADER), status.notes)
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
        print(f"Still running (started by this run): {', '.join(ours)}")
    if elsewhere:
        print(f"Still running (started elsewhere): {', '.join(elsewhere)}")
    if queue:
        print(f"Never started: {', '.join(fs['mounts'][0] for fs in queue)}")
    if ours and _stdin_is_terminal() and sys.stdout.isatty():
        noun = "scrub" if len(ours) == 1 else "scrubs"
        try:
            answer = input(f"Cancel {len(ours)} running {noun} started by this run? [y/N] ")
        except (EOFError, KeyboardInterrupt):
            print()
            answer = ""
        if answer.strip().lower() in ("y", "yes"):
            for mount in ours:
                failed = cancel_scrub(mount)
                if failed:
                    print(f"{RED}Could not cancel the scrub on {mount}: {failed.rstrip('.')}.{RESET} "
                          f"See where it stands with `btrfs scrub status {mount}`.")
                else:
                    print(f"Cancelled scrub on {mount}: it keeps its progress, continue it with "
                          f"`{' '.join(scrub_command('resume', via[mount]))}`.")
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
               "2 the check failed (no matching mounts, an unreadable filesystem, a scrub status or device stats that "
               "could not be read, a scrub that did not complete, an unreadable /proc/self/mountinfo, or a filesystem that could "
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
    parser.add_argument('pattern',nargs='*',help='Patterns to filter btrfs mounts. Default="*"')
    parser.add_argument('-V', '--version', action='version', version=f"%(prog)s {version} stat btrfs by pan@zopyr.us")
    return parser

def main():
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
    # sudo drops NO_COLOR and may give us its own pty: pass the decision on to a re-exec.
    acquire_root([f"--color={'always' if use_color else 'never'}"] + sys.argv[1:])
    screen = Screen(redraw=(args.scrub or args.watch) and sys.stdout.isatty())

    mounts = find_btrfs_mounts()
    if mounts and btrfs_not_found():
        print(f"{RED}btrfs not found on PATH: install btrfs-progs, or add its directory to PATH.{RESET}")
        return EXIT_FAILURE
    discovered = discover_filesystems(mounts)
    filesystems = select_filesystems(discovered, args.pattern)
    if not filesystems:
        print(f"{RED}No Btrfs mounts found.{RESET}")
        return EXIT_FAILURE
    filesystems, skipped = filter_recently_scrubbed(filesystems, args.exclude_recent_scrubbed_days)
    if skipped:
        screen.event(
            f"{YELLOW}Skipping mounts scrubbed within the last "
            f"{args.exclude_recent_scrubbed_days}d: {'; '.join(sorted(', '.join(fs['mounts']) for fs in skipped))}{RESET}"
        )
    skipped_status = check_skipped(skipped)
    if not filesystems:
        if skipped_status is not None:
            screen.show(multiCMD.pretty_format_table(skipped_status.rows, header=TABLE_HEADER), skipped_status.notes)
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
    screen.show(multiCMD.pretty_format_table(status.rows, header=TABLE_HEADER), status.notes)
    return exit_code(status.problems, status.failures)

if __name__ == "__main__":
    sys.exit(main())
