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
	if tuple(int(x) for x in multiCMD.version.split('.')) < (1, 83):
		raise ImportError('multiCMD too old')
except Exception:
	import sys,types,base64,zlib   # noqa: E401
	multiCMD = types.ModuleType("multiCMD")
	sys.modules["multiCMD"] = multiCMD
	_SRC_B85=r'''
GhUEUl$D)T[NPA"I"hC6<8B)*-:F'?XY+9HYL?NaC=6gC/@d[-NM]6C6CT0%"DM):<.D7IoK5G<Si<&RR$[#_Ou[;/!(]++X1E4%+qTS'`/,-T:7UE)T
01bllNcUli^(;'f3Va$/shLB>/f$,\_a^"c/gu.:ZM!A@PqJYGs'sE+,WcT=jH4+A5b#qV>K$gT24Ho]j<8M!rgs8lcjH10B9,'jt^8Go(@76>fY#C?K
Z<rA#ZuNSED!PmrhXRj0H0sN8\D*L(BbrZ+,V5mJ1M1SE+6!Qe,fmrP9#6i[U!JlgZ5b+&Cb%B'\PYHaSG\S$mEf2-[5Wj]6PNpA!1kC%gTI5@o=hHub
OEXg`SVR'iX)m^mjP6J&PQ0j?gM5E#E28)qRQ5-<u-%9Cl1riA'?qdOUa#4l</r=D@gleZ6%SLBjPS*O'\%ck)\S\nhOR/-Yh1<I[V\a9$BW-'cn0ZdC
cp+cM2ZVV+];sWFP\S3_?mUWkq!?f8;a_CJ)o@M[%PAd%'^H[0iHLg'@&:#;.JArqgL,9N,h>d])\"!;?]`tFM39B&TO69_BMNZN"/6`1,2!B.5pK>kc
1'L78b#@WJM][F23Qn!X5!)MlUYaCbL]+!cro]Yo]j30s3Wr=&o]ETIrQd,lT$pNMJ,K5VZjFnT)ZMEnY%n\)9KjDl.F(75mR=8ERobZCr,@%L^%u6Mc
2eb`X(%ZU_4*C$E;1O3]GZ\i&c@>KB9/[uKZ7?uQnmB;Vo;*0.6I)Y/gj)Mc1;BPA1<qQPG`n(D^J''L,fa%GS1aLG.uU8+dV8aWA/u*]mbEXqW.1ij/
:Ro(XHDMYP'@AqV`f?i1DEKY+34TqBC:^q!@mBOh1GhZC&H*PhYF85/09Ec7hofm<Dt"XmG+*Hhl[njGtb6p0rE7VeNA=QGj)ZmIu\#gT),dN_a*S?bL
^_Z3JHA"KO_Fs7lEYZemurPm5p&YFhAV4SeLr,sa+9WG$JQa5\Q3JZ]Dt+jP2??'fK&Z?:NA"qZI(l,e-&:L5(I0g>R+gXA@h]"_C\ft`KU*1(/#X&+^
,U-p'7r"EDtRn=0-V[KnD:VV;n]ie2/h(mlh/rFA!F8]]*VU5F<H1tojRDL]ha2=YaHoOn^45s=d)>>9\H@cOc4Q.q2d\O*soS'8j11->mGfa+7e+>a^
$?Q^1*U'Kpg$.G:o<[YEeEueJGL*="o^b##n'+>N<kL'SokIaGFc-<%IIlgEP98e!I1as_8]S`p7W0(2dc\eB:;[nZqkHs8i/e1q<!.X-Cu2#;@^6;ci
'>2<ol;cLY9:][e)8\ae1FaCJCJk+"oq.]r-!X4^)ep[nrR;:+%6bN6-.+Xq/r6IE6C4Lj^ni&^\`Hhe34;D[e!2oD'i(0/e;')H!C,ePlka?-9keNH*
[c?SO<R]5j%K-BQKWgg)n2"_7"RTU28lbAY/K(q;bg@MZGZVM#->2kP??N-WOGc<=#XJ^=fY*D8A?M;>:F3g!t,3s0fE'J(91$dM/;BU#uEKM/Z((["d
HhF=s60_1M^g3_;Mg'CK;ocV3(6=$)3.m<90%,0UBlNIXX'A_Q&"#1T6m\if2Xo@5l)3WXk;_2]FV%^<C,?eYoO:LI!B!Z1-m!JuEK9b-ZJF<H?I'E^4
EJQr2KbKJ"PPm:/3\.L!;:@C$1[\<Ae)t<_USTZ@4iY2SQQ#5\M&95>2%Qnq^S@*=/O8gDWE+\cK5l3/*mJ1eom;fh+16CJ^n^CqVSAB5omHd`"_7%QZ
HX+#NA=]m.T*2=i\:D<?H`cl..+[WikF<+&3(lu2@V%Fp%WO/IUUI8D'NZN?*^<3k0^gb)PadE#Ppko#M"Zs3/9q10<`YI(!cW07ahp6DoihF?CZM.RS
Xo^."&e[en[$^:`fc@gZ]jRWqtf=F/Wr3O@AKZKBi3(8?+<EuJ8diSe?4rt_Sqh(Yd@$]K*mSG@a'nf]B7n@Z'ERlGBnpJ*jZAUQpg!akiMbf1V)#%QY
4A\]m>/*<4>YV,(AY*aW+-RI0Ofr@tc0NK5IpHA6B2njpX6"X".TGU'0Abns7GeJ.d-9j8,HHF!BPXEk=nu,P)8KC0l0^?M<K<4/D>\V.I`O3gj@Z<Kf
3%r?d/_<m[4t4=^DX`F&59>A:P">^PpmBRYj**r>^6<_#"Zf2ad3^+G9hA\91ZH8TOU1rS@o5SY+bJSLES(\rI47Kts`"+b%q].f9)0X-Y(D`.V\1Q:E
/^IU*gbU15#'PT4^*h$C@8Y-qB*$><93k[Im$jaNVh8V$ZWc'@-qIC&mA_((7"k#:-NbD8hNd[_lJ-Iq:,G<<fqPJZGdST>BejJ1PI=[O[)lsE,3,Ph/
+P,V?iYfnC:mTKu&n%RZV?t0Zn.h?CR'TC2nN5OTn1\q0X(KFQN)KK^?ZFQ38'H6s^7;i1c,-8'WCQ^m1?)s%P)r&+bo<t&bsP0jR4HErN,-.9+M=)si
b^`:fl(.p\dk:q(3k%2Nhp4QG\%>Qh%J$UmRf=[#58?0],f@*LR%.Xjud(biXN[Cn"N9,ZiTfPPO*<7Ut*>S^81@pgk>;:%62s%k94i"#R3`^rl.`*"#
uq8ANH>%8<:peC^_9*ZlS"&C:S17BC-WfFW2V3YdX!DZ[j3\hlo+dd\5N>G0k+;f+TP9l-=Uc*OTgk^MK7+4Hfq<rO8ip@">U9FX^RM2,Z>b3:JZ=e4p
o-m@]+#g,,<.<cFk+LA6?(at:ha(j-:$JOp0Zs(PUe-qak^LM%r\17lg##dECPb=r;@g&Mu;Fci#0^a\k*r/2ZT(\&2gE*A)6"b52@3W;e*f6GYrVeqh
HjUI[@'e5-@WYd7DV4*c$M5?)3.ZceaHBPipP\L,`D6Dq:l:g/dH,7X%qTB2t:5XO3-fPn?q;k"Z5,H#a+?`<XQP63"WVl&NTRV6H:>q,QnA1.b5-PT?
/="&Ro6EMPE@<HObU)p$'ni!fJfP*816G0s"=Nu.V#^Q(O1&_rD%+f/2pAh3_nrRM-mh#=AQiYq)ms@HQ@OhI#G9g!KmA!P>p/L%HQqF+i8@OMYQ8A>;
R?2o_V9$D@Z@Iiq[AoL)`3$0N[HNUCP*t%oOWnrP1%u\$+!-1Yq=W5b]fmJe.8((_%eTsjnXB-Ua2$O(emB-Tg0o63:MX<q/m6YM$W$t^PUE<#>3Y4qf
/kQ1+:di8Dk1O94Wcj)A5'U;'C"BfY(J*1bKT`,`FdI$S$CN$'^GsfSkQ(!"M5o[+hLRMmVHp$%3;qrE)9*<ngFXKbZaEH\mg0%Wo@o5sWFl,h`80h-`
bpaWa!9rq./rGaBipfk!?;C+$mN.J,]6Wil,1;<<`q8Lc1n/:N$M%@bV!cT,6k;HG-G\pCTK/ftl4Mn/8[g=WQ6D@N*:8rf%EUeOX^\jj7kC[.5$5Oii
c_^$pA(mt7M`BQ]3TY?X+QWXTp@Z$m:W!Jt/knk<k;]tX'ba0&C+ELu`M6l-Chuk6,TVIaf/0a=Af86itbX]l5V1"5VUDTD2RNqe7kIqBlqJ*YM[1b[K
Mu:8GgV`=+a1r'==P_)[iD_h1BqeU=A\\44.im]N&mN.;3Po_r4>VApKnPN9r%dUFq[]0NKdDaQ6%U1`qJ54ad-*+EO%5`SMao(Tm$m*1(#bUi])g0"I
Cb7CBVmLrV*alOgla)be<XkJYUnb:VGSPKZm2<5ORGq3o6du$NU3<Ait#R:5LDekpS@<ceOu\LTB]qu;rbU8@51O]abC;<JgLM\4J"%_eI*p+L2.Tn-E
%_f"do&jO:L]U'hU))<K<pNc,mGY!(_/qQRqK,MkOs6^q)hXr&.fecFd0)R#T^T1UQYc*SWehh3ca_cW`548R&+IK4G4-o;4EP>g#Cnap=K0K81HF(@k
Ese$W[mibk7[]Y0\F+s4!DCd,f'_7)[p-a;]iC]mtC+[`)O/d8/>eTD`)]jMDe+!momC&)@KSP5?b#;56$Hqup=Ga4>_rm6VF=$C_+%_^.Hk?Q5,8c9l
lkn)%Jq^XYebC7<K2?ahf0>0Zoge9?la]k=ZO.@BZZQm8M-A>TYS:T$FC/<Ni[C@2t(ehpWX:8U7c(4%E2@r&%W2.@.U8LGjRZFZHYgt)$B]c,Bq/ecK
5<b_&0(1scP:8kMR:2C$bmQHLh(X*e3CrY8AgAL=`IaF\q(B@OCc>B;i3-h<Ws^q(7Lkr5("Nt]Im-LMrF";:pB7u>-=AD&&dc)$\t#H5q$E(N?79/dM
P@"/U4/=sV!6AGIM&I=2/HL?Bmr`""[5<<Q%]f2Es6QV+,mEaTKD"<:huat=n>H__u]-2P^ksu$UC:T*^k<cU3W-bQ`=ZhD0bA"=%sJt`(J54p4W7)QR
?IO7+qcJB:,_.R^%Yt))M?7TkFg(KNq&(^!Q]<Hm@WE#"%4ag*.^a/l+'WL;V]\9lMu#RKdpV$ek@"X^,n8Zt0PA_=hK?ZPq[s-+?_Q9<i<>#RBO=\mE
8$J]5C>@DYoJ/e4]7$oqrT$E=8\%LaX@(A!(:LO!""O<LM$U0+9@Rh]^E>qoYLAU+*:9n]IWV[J$lC7W\.%l(1obahY>GX-pKD*o($q#INdG9Ptd'rk>
sfUHD]@DN>i;\Ymb;mSU`C"f<clLis#^6[t.<4ea7JiE"g_]A2Ba#dCC#<m:ggP>e(n:uNHYA$2+!q5*!E7=^gN3A1(Q!+tcC1RgWO?j\g:"7N';92`-
c:4q9AH"&3bOL9R;X3lM:R\LJmXp),E3K"plN!$_q/UeP>'ZeH+-JiT([.`bH#D8mOH.E\.,NoO*Xo:#%bB=,O$@Q(0qt&[4Lb5uA_`8&8kIYaF;kc0Z
'\E6Q4]sa7qdj.rZEYU-`tIMs*/SH*Xh:E*%K;NHre]8>Oi/F=@FYA@[.n8#i)^7Du?ST!24?c%Z+1`=WtmT]#/I;bI@<,A[)m8W$fd-Jd&B^EgR7^g<
H-7%bP*f+pb,B^@Y,uqWT&n4TGB?BCs_,=^W:P\b<D!.Zte5!arY+SjG6jSp^D:n,-goZXEOf0&GnIQ=4=2(lXjF@l1q_XuUiOr:oOHX6b=]I<&qD>1V
"-?G:[Xm.f,3+RVZ_21>B$oh54[Jl:NPA8%Y:+5s&B6X"H:SBh:#F4W^O8B37q([>HI@,34?:uMJc=IA4TLrA_+N:<7XR0*Lu8-X>-F]+>/2o^`2YF^A
K+IZV2UBYI\=p%ilhB?RlMjQ2Vo69\-ica?@_P$*]Aj'&+hn$^#.U>b3'Wug_KNtZPO.nCnM<Slf(t,HmI.tIuFj,aoGe"`BaIL-Mo[$0$e(K*TW#QM0
=^YFu<S+3K,,PF[692#i+=n:tquVQdM;&$q0tCRD_sXr2Xuu'Wgd<qt]>\6JJ+1YP6/us1]pKdhaC3CtXrG?ND?p#_'f96&_SIPcG.Zm%h;c*iRL?e?&
dF)tCZW+>bia%AVnGZ.-Hl4J21o@Zq]G-XIdGt\a3MrDh$MkC3mYrE8uH)=T\BcIB%er:"$8W'aetRC;?=G+U^%+/S5&[f7S9/JJTLd(oI>=cD&,L&rp
&/E5tZVQ#K)gVj?uMbV8&/u?k!&G!2L%Y<"@!2&7QiR6J_l#Ekkh,Kt0cQ*P8k(:*?`("u0q0bP/5@/TOq$XY\S+*O_[e"po<LQd";s;\;ao$^*7GI=j
D(EuQQY"?E9]qB"pSE]AE+c`lp1D8,o4P),'3n,03//P!:[8cM1ZG<su7^#.\M-/u%?(V<+I_b%CumF"gb%Xj+NU&f])(&&@b(ZY4Km2r23L>TN9%dAr
52\t?q:%A/$`Hk'f<55\OIiIe(0e#&@0S5:jR^8_?TK1>bbBYrqVYPKfH5Sn'RO"7KZa6B*I.8sP1-H-o@TkuoN'piik`C]O0Ct9T7j9@V1>BcRV&JE.
b\=qgZ4-U=[ImYSK;>0]=^-adB+nD97\bQ:%IMs5nfPTH-30q725VWQK?;HWh?a+U%6:*aPb_e*;*Z3mn9MhH1m/&gnjnICiD&\_[;YKR<B%ppRe=`'e
0s:lef+!R9l]5b7O:hS0[XAZk0n-G=`P#AI9V8h'M9@T!T/+/I$^<0F?*hO1+u7BRLW8!r=nK-.H_[R-X^tBdSg_'&LR(j^Sq[]$;MpqiH)RJ[Xko3O:
i8\777kiokKXqQdFQ;1iR$SpCK.U:`^i0;lXFPAYtEKU1utRI8L!&R@="j!s\MFh(jmL)QbZl<G]7E,d?%4TJ70-qbc#gdQLqEIa>]F@HoV0*.![*'K"
!E$ciT!`;UB?k`=/&IUPYdH;n`&$UWC:@F9h_\VRa$>oC.R9[FdaWlk>/eVo.77]L^Z\UpdGYS\QrY5@H*>Q'(5kU=""Ke<h%a#c?oW?9;T:r"Hf%.0P
^p)qYOnT4*#L5f@&e6q:DV%^W<C:_!"Fs+M?6S3YB.[u]pH>dNmD</CdSK6U5DoF*[;=U&u;1(]a/,CQPOhNQNLl]b(;Bg(,pkuXQ^BQL)3ao5M`EXOR
MdkbL[>XIu&,DO[(X-g0gptWg'WW4)>Z@r%*E.`;.&o$[S=cGt?"1lWVLrpqPU)=,b[j+#+$i_D0f1IT@ZD8qSX%o62G/!4bV]oPm"TeP<bO+m)4h\#T
BAm)99P'CbjtL+c/r3qJ9b++^Eku%48FW;WLUMHF*MND@:n>.aqZ1\"U6H.'HRL>=8fbV=\smAbdLAF\73Il7iVC7;UGP0rd7qoVmN>Ecn#=_*#(J)+M
q<'WhKFHK8Soj5/`^2(=4tf6em%\lTM&aLWDnFrJ\s/&;g-l]3YSpi8XS\Bn(YtPiiJ]GIa6YPLkoq`jT83:pi`U&RIf"_?5kg4/YQ$,Oqg0YKV]h]H`
VOY1ADRVPHX!,4M9gSZc2Fe*a_ik^*f(T&ja7;1%+is+J8KKh$h'n+6i;Z`(H'9Z8gAN']#H.H6p1/fL76=_s`M7<55UqiuZ-iCoW6G\,TM^UK_->LGW
gXig1i@g*5F)YWg=7=;3ZG98MBG^^*Y;jm(@IT_.^[b9J>E>6"Z,/mC_bubd(^Nu0IW[7ke(T4+@IZ_C+3uu8N8MVYdgBIO@osGcRSU@JTOkpTDmqm]!
:P.H35*VsB>S.1Z3s8]kZdPmrbGU)r=7&jR:F6c;ih0C!5sLEJ7Rggh=m%YcT^HT`3'2S`R94/j"`QO[22%oQ-Ylce-[%7'U9]\l%c&#TWXqa[H!&O7q
nf#$>Qe#\m#SSUh_'%4PWNs7_qoju3\rZ+prdBdmAmBH#\VkOG#*6hNh#'!:K\'(PjW:-L_kq/*r21d</uf+$B^t:gC)sVBX$?pb:U(W)Q>C3kT81b;Z
(R35s:Oc0N%TUBp((KX=BR4if+F8!$Fi/K*VbGUY@/'SYabq8#^*C:?>CHFu@6E8uo)J1tC+-C.j0L)QgArp/7j^/Gb16:%nj`FVJHJC/K\$Z/%9J@s-
oDZ\d#\-_I,oaD+tD8[H<Z,a:o;&sG`T<g,Bu#kis.+=0!K%DFmAArT3&ai3?06VJS]q8bdUNq*hSBoUmH59H#&n7_0C<Bo;.q<8l1$5bVP@JFDu*(^3
ACf-D-\Amg1=\4=NY?&-LZhK]a1h&#f&hu0U*oOJ4^+E13.&"&/3_*40:aYZS2?j4,"^t0oB=%[Q0irXCXh&n_j0c=6XT,d1U<9P*B/Cs$H*f1-f<E8j
DI<-MECtH1ad^6MC72H`U:VUW-(@m3E(]8j$**q\AOFpGIo&5X*aVpcR;+h@LiA'TJtRkY[A-9Ne*hZTFQ^'&l8UB)S$<C@j>9U(d^r0)5%9ogJ`P]=%
'.jaX"(Aa6h=@2<AH=N%J(+2Fo2_/`=01Ii!86@`?[AfL-u'C[HE&&-D5u!V-E["[m>-E_Nq/"@6Zd=O5cX5DTJLnQ?HpZaPLCmF1S,RWAp=);Rc0,l@
N-"Ed8QO4@(X,<KU'b#K=I+3iPQcCJ'*(F$Y@)B@_TKE.B1u:m=$cLu;F$e\KW*Lt4]%iP&-QUtJSg$G*=:(5Ma/Ph*XrTDBf"7TYi=d.L0I`9<tj@<N
J>#Ke^0_l9!C/dI.41/XEkF^@rD/0b>*E2@CrhQ5G"%g?.+Jo$C>1nK_!M$^B9C89_`(qe5rCMh9"+#Hp>So4XAjMQe=llhEa864bbb-i2rDBt,0&[hH
DpH(IH.?`NsAA+Pj*]/+fOb3@a"Zq-CG"qRqfD8(%9;nh^W[l?(8fAJ?8jbN.OK'>?:'sr[W]$mei@df.-F@%2Mpl8:J_`B7>*^h?Z\SKT[OX2I;LQJT
6QTcq-NM0VI!%G=`MoT-6A4JC!E$;N0B1Xc_t>AO,AJ,p*NWN@+h0[kG/66-Iqc]XcTH<dJVFot/Bt20%-9bSBSP)8b"1*r7rF';Epor&n$#TVEu1h7r
8\T#jA?=(%%M+R^ciL;bn,.O:pmJ`CaXK7O@6FkgMD+_?fi0g#Deb`eZqkqCg1kt\l4,bf&]sLG`=.Xl;N&@hb[>gei\OF'!5)D9gd&f`(s_%d0LQ@jD
nBso$UjjQJ6IsRBp5$QbZSpNAmApl1[>q69]gSo)]'BUSCY<Kn^YAr"=iCX!0D#X"8Y?;]Cgo@kNEPpCoh[(8)+hL[ck^qJ*T0ddRR`D7oL`=6nsi4!C
XMXqOXITDl1u)d:q$a/<S'+'uU+HCFQ><l5Et&+]6ja?OG"AT&VqF^Q!>(qp(;aAEjN$KAc4\>T=Cq#(P@C:.)>4$+Hl4f[QbCcA]<hZ^)S?`":p!3YT
?ofu'4f8kRi7-Xep@,P*$OcibT]p,2k>2G>Uh]89^4_'G)<HIecUSLeoOYTr<@9V0DXa=_&OH%5sN/HQ>Y;^D=>GED0!;Y)QZS>(),,_Tb1,*ik\QujB
H%O.&><i&VM_@9kd^AB0]IN/s,-Pb)^.@Uu[YcqbK[bnXc9l]%j\uac:0@sq-Jcq;k8JAN6=;Qj9YjbF^2buJ593@i8'W$P1sGf\Egh$4F?th>Mk%i*j
lS=*a5i-YaeeOE_TH:m=NsoY(cf(F<5@^7U&g\:Y32:.nt2['!hX00nl-D]Js9ZUaGHYb]did.:B[d\>en+Q=2'`7XpjtUVk`Jc36=&f[*hX##"oW('U
4<"hAFQt3\O[CS!3Ig]Sr]D[G.NU)r%.%;[5#GUO%jtlLBU()r@4j1o#sLJk]d`8`92-r5d\rjR:4;QpHaZ+[[5tR,Omk)YTYYlK>R&7V5RK+Ke4T5O>
*!Y4kc-4k'un)q6gQ8f,s3]ujUNcJg7G1jhd4c:enJ@LD$^cW:r;T]/$_Y)!*@oT<W_RkLAd$51i\eRh<GXP=\rdQ>_(>c$%lej"4(VH&amU9'.NB[P:
qrI43krJ#D&NogKae.M(ZJ!Z-b89.)Gkd3oM!-e6T,4":.-JL*5*qg4)9BK1#lUQ-4/hSb8Yb@=9_`bT"EKZ?BHH&7(9b,eF7=9!UIaCB"\,6VQC#,P6
rR^r4qtH.4h(O6Oebol%lM!NXIh#8Qb+78;+$Jn=q:hYt^)1+"M8,gmF!lq\CnKu5+m.=sOnOqGQo!/:&,ee;quK7tNf9&8Mo=aRV9VS[\YPaSkBZ>?5
-U(Ml<(X3:\iuXq*!nJOTsJ)&,f8OH'TE=dd%A#Ym8&X91)RX#oD+pBj1HBe6pqU"[K]pZ:MU@(cXmF1M6>sF<iaQpGOJY>3E0k?n1.)lL/QW@i#X,;1
,(`(K#R_cf\0-p%^B!fX2-YTJlm$2!%]803"^\S6NT+"!Z6X$eLLE$)_%X;U37U)@0&lNdjF/FiO_,n&9["5+]76'C\9DNT4DVDPDgtheB<WE"k+g@W>
Pj!BfQ"@N*2Vn^[GWSFe&52<e+5$g*i-lt<2EEqer<Nfr^;lB#Zu0%sD]<a3s'\s7q"h0*eC=Q30u%Mdf;2i%['VT!9heZN9@1FP1^A(i?q[B^UPca"A
EAl"I`T=d41H1p7JWUbg/IXCYP30ooopql2&VulbTopCg17U+NOc6C/sRP/7K`2X('N"`T!nbd"+%udX>21TkY?N)fh(nZ,%Y6/<`EX?RD\jU<6'[(;F
;mb(q>eN$Eo!>r0nb+Grl*tj^T<@hP\TL>rYJPQN?@4?rQ#m0]T/-$[4]U=1(q[`kQ"a#GprU1fY!/.D+=Dc/fh-q;+SG>g&\edSj9VbNTB+`aU`!g69
F\@";.<m!lE*q-a20PXR2&.,3HR^.TNmK601,=0*/fA,98m0:()Zj8h,;8XjJ0iF73+U%Fi[<5H;)cpZ4,%!lTFi;"\&MXD(GA(("#(+8f2?:+<N$Ni*
Jd/B\4F&4qHq=Bbdm[*'ZZGYnQDqf)6.?+Er,WpTiGNMPQZVRYgq>*T/f:2)(<Q#).f_mR*Q4d*=H(d5NH1#m<?td,Zf\#"hAH7\R;+>Mn@&pa*M0/($
SmZ/FF)AqD=hE'.mqnsB?NHg7F*Bc2;%+Ui?3EI[Q5+Z3o]_m/Z8;T;.'XZC$/PD\?Q)N@UI]b?F7@kK2"g1e/7ca/G*Banb]Zt</rkF_V<;GMEK*Qk/
ON"-ja-[<e\8c-70>OBA)fZ:89hHr$nM2qf>=EG?,>haC-ZP'bUD]5-Z7u>MP>I.A1reFAuVgHic%?mX%9!W%F#jGP&:9>l8s4FVn,dL]ej7DBE4?Em_
dhlpoaGh3MqeZ*_4\@,"V(f5i1mjEW+=N+cAh0@-q<TEW%OK]WS9l9kVlc3?#P7&(OuX2uVd9m1T(@DdQThYYL1Wsp\U<9P^)nZ2%F^H#HD8@!b?)e1]
nJXiG?5KP6ro_^R?@PT&$iGM9"ln+o:R2Dp[>kF:HkiCdVtJ0ZA6L-.80j\o8]'"ZO3Q1mF%F_U)Plc!ZQ>?i)YS`0&^3&DRM''0DGXU;<B,"kDD<(R`
pkTR%uWl9_YA(Zl-bHq$"tViuaXC\gnCiGQt6q;3b5L0LThQ"nj!UKK\mH_p#?c"6sZO"G$/@p,`WOF;jZD.K,C"A`[/JF*.^nD.Kpl'$D3>H^HDiApT
(>]8K+>3'_t>r;5Z\T08+_`HS%?I)NL<,2FAW>#`)JD7SBl8HT`1ja"FNd;F:"dUMo+'XTOEVI)>KZOt`SL;aof]u^=!l(5@JW64s._[_1tP#2\8R@YD
;Wi$]HU]Ln9_<:r8GJFlUW6*tZ4@4j:UUO)*,C4Ie1qN5cho>+eZhp:#L.>iQ+ga`Z3[?3lj&LB8gc1(Uo9rs+j;1fR][1Lrj3V2lSZmWS0r]naU,bGb
RcZAs#Zi10(lRq'X/*Z.E?`h>Kc(7.:BL<4MLQs=lpeOBW@Br7N&md&Kf)8AY.g,fY".c%ng#tV`JIS>8k<Y`,$c0kcDMQ!8hb6lS?OXZoEE6^Nq,''W
bt@_(eJOZ(DULO6>j:M4frCe8Rnkeh0=Wk@uQ5],^X_WW?t7\57.`698Bl4<IK1@p>b2^+(FW@6hro$HR"[Eh',jhWE:5cR\@,ff>_eUk^,-Fd3GYbNc
Mn[NP%D9np@$e=;:2)9,1AZ&V(PJ@C5"03HH[>_OBeNX)r$FD?]`Z>Ar16;-3\Rh`D]M9k3Wt#R0fl)KP\'\HZM-$kA2'e/>j8QlXtp]hNG%Z0HtiS8<
5&#"e"]JN@ZSO=WRohmOPIh!3b-[8d"&Q+/Pji.-kgFjc?7e/d*(?q6Nn4$Yd\R-CBCU>,AN6L4>1S=VPt[?'"@l_nHl07'D+c7suR5';#Bg'6tYR`9[
ANlk\V&dS>VO"H5\,.Y04dVZ\c5mg4*TH9tj$P#iJZ;Zh%cUOH*-$0>U"$nn%+lZGWqdKoq.b>SjpcUT'"N+%(:If7],'+ehnQGHGG"U>kf/um\"M''3
!+#H16l,+E/5T(8O1tPOo?TYuii=a0^[6OHeQ6)uotN1)Ft>j>pn*;5rGHR2\67]!DD'lIo@p<uR,+S2Xod->fP<Rgb?/Tb/Y]j@%=$A4`R3*Ka%f<,F
Fi+>PW@7V01]mH<=ilb`-2f7S/2@U'IO+1&H;fm"6h#j>^.QjkKKog:Sb#67AhoP1o5BJGC`:;JRk.f0kQL[9]8,f$D5#^qgKC8gL<?R?%f*5^oHQ*7=
E9ocElX'm<7U$_S<RTf9CqoP(5kir@NG`ZT;/R]r*GPm1(ZM>AhdCRB/@#C)Tdl[b3?d4`rW)eFW$E/P&F-X^\-NQXf#THC&Wp@%*k"ZYltuqk>R(62F
&ia<J6IPU:oI*T/E&EA^/Gk&[)#8aN:E(*]ac,8hHUiH&Ar6A1ru+2oRNh!MpUVCKc7T!(,/TI&<QB/$a:K`t@C0kg;`CI9u#leK;E=Vs6mBrFck\kY`
_1+-/PN5L998]ArO%>'??aW!B@hMP0?^-KH%BNs3Y\'+Ji"q)BY(gqN93-k3KW.jRF&50nHST?ELE3`hU5^m_1HQ]!!/CnX_5`_.d1eq*UPa[F\,4mI%
\X2mj>j&Q;5;2sJgb[e3kh?='579RZL_<2+;DJ^5QV]nEl\/WXf[gSe%u.=OKqZqMrLMT#]$YC<e`aTl`cppBBU`)'6G2,'L)QSYea<%)T2Upe3pudnO
3#!&qYoQpEsro4#`A`[K#*WN0R$:041g(AapsRuC?W@1I8BTW)-K)1]ej<$;eA8XS:1$oiTd2W8*8dLL$6DMMp!D.^7JBD#?2B-Y53FJCM!C,Kg:;*s2
L//;0=^dSR8^]:sZnKL<loj%E.npEC*E+A(J\F.hio6_j=eiNN+gU?cB4I;&#kcBaeEmA*R<^CC^Xsd\#&]e3S$o1,&G[gb27lnS.aI-kWfXmS8^>FgJ
^$SjRCaWK#H^FM5;lXqAj'*T/p[8$]kbYXQ6M[S^7'SIKnMK8p/JH&q6d.H=k&C9lWBBFHg_=p4_OlQ16%>0$JUN*.o_ai<cE'#:P-KUWmfma_"eAUc[
pYpRGqc--)r=!<aF`eg1Xr?Xs/[uO*#;.&e`Q`*OcCC,_V`^Nt_`hPqg`b_)P"P820'/lj13#"e[FOk8c<?B[)K/5FMgSZn(g$.O\V`%Q/Y.O5A0>;k4
'/gc:<"o<lA/OK6i1H<H\!e3J>D*#r8</f""%h":A`ktg'dJ$>WXTpiA6cT#%[1M=3FA;=3N8anAeVJr^'p!T=(=[*7%F33gUc"hB^3(iT5N3<M*j%8P
Z4sq6B8WIgR@2m8ZV9K[[P,D]NTM1mmMRnl,=AT7HQVsmGg+2YoJ6QDJr1D)L,Ob##S=_%MUVFOC3>/qAmq?T'n/ABoE>oX"e'Z>gCCYEkHM3MH6mQDh
h8%j10Z3j8S>o/h%nh::-g&-,XIhdUQ1?NGP&MPBF.a/D"Gk>N^:a2[Tp>QE[Fie8YF[+!U19\3>E>,>$D<KBS=%GE4_X97cSel,NN0Dt;Z(S*L0sd*u
h0giJ&YcR+Rp*!N:qaX3l`_6P'=\h-j+lY\%=,7>kZim5OAkdTf+eiYSch9H557-U#aHFmfc:*2]MnV<J]5k4PqHaP9^p%!O!dc0=daZMq%lnB>)8#$*
-YZiY+RsDEMP8@"is)@Q,oZttcmL"BP"Q.*]!EG!qZ(\OFW/)H9oqE9Jh`$Cd4W/j0g+A\VZR=XCh`QAY_i&HJ:&F`pn#K&iG5V7e8dbE`Ies$'=3'Ql
]q.eT4+<T@qnC6kfVQV)H&U<.bLnF)nY`+7_WTlt*lju3+n#NBr[;q>[pBH8kjDPOpbh3T;RS),4f)H:OcVEsN:jm'b&rI,C1I?-ip`>X.b__)olag7n
mdK`fcS<>-t[[VBHL(do_Ubc(ba>3bI;WnC*90CrTR7pW0rPp)BEsA\6esC=MCuJA#@[q7/)M&n`ceo*JRDiY\(j`ij1u&LFV[G;,Zq=mNPH3,S$$mW+
*dl)=+')NiS!P-Wmc%>iS#\'PWOP4`%(F@6H%>UVckVHINQ[I93@:*/(b$K4S;U/'BWo.;'Gue1t8@ARh&&jiP^+e+E6ta'mqNOi1>p#,7orW?ii-@4-
PJX6rsTPl\.fV,9NmeWd><L+%UHC;a_K=/rMTG:?Em2(3%RpM!@t%#LbY@.dXkrnl17@JTTkR[m[PE?0q$@gqU5_Nd$:o";lCcdl-,R::<KlL6ac)+;N
)(JkX<ZWSo3F>'eBCII9i19j^flop3V5oiAas1t")-(-uQbQVhYqW<kbL?O?]$N47h@Cl\D,?!LXQm<X]_D",.^p0DZKoYO+KUI9o+O#/D/i?U"$>-CR
DG53.Hrk$j=YB9j68?drO_.SD>K&n53Oq5)&lF(D(kd==q)DC=@7=2dUIO\>,B*0M46p\Ym+Ps>F&_6'3sHsK_IOYR*4Yc+9GT904E;b&*/1>/iBukAn
>JN#Z_RKCc-5C4riB6WLb!.HpFs8=1geAa;!5J\2_.1!/:VJ,GP1rEf6S=aOi2,nmXA.>%e"5FWC1rK?d<Q.!^*-*GcDIa@5B!A47%VSWDL5gChqmAK#
?Mq^Xqeq%c/bthM^eK)Z8%5h9m:!nM4=3fpKb6`JR#Vb%\_b,>3eu:NZu=WX4Qe3)I7]71FOHN4FqdktUnN^K,tkATKNo$V4XD=P+N#\sgE/.,CPMDH,
!1V%II9@l0DB$Gah75I+Pu`_ec*[sGMtbRFknA>01:<#f=#gfZikj2pb]UVU5\2t0o"*pm_/Stf*[8aSXqi#^#\;Y@On]ZhmZZGis#C0qW$8LFqo[A'`
LmbN#Q=7r0YCLd;==SqE:Nt:"WU?oXU=B4P4nr=Qd4(FV8QI/f>7)^.oa1IfVRBQ;V-[DGI30#++a4XVcKaN^H6@P[;iQA^,;64"eQ9<T0+b$SfJ(91/
R<Z<E;;Z*SZFFW&RJGQ$l',g^I+3YE>=PKmWi11H9K`_=*@4Ftr/a16(k(c%g\dN==Ho\I:7WtQ[LC7E?C6q4#-1\Ijq';d;U#cE8!.:_nO%c]TE@LA`
L"g.?%u*-`.cJ5bOMI4:02LT_bOuN@V1?A)P<hA@M=\Lnj0*W87p@".XO24>Ws[pk#'Y2(FcGC1D"_P@u##H/J6r`$q.U".e<VlleD-`(+@ls0]VAfk_
;D69'9+;*1[>o2YErlL3)(Bi&2oahe\rhks76Q;jo8L4YX]hNu.7[FhZZ[46,p(pI@</D@l7#GV]ihVYF-c7K'CKF,GH(,OBq?9:?[Z[1]&71XgGq>Q>
hfs&$UDr1"4iH3+TcT<9CqbVCJSVs&4aafFg=L#[o.`%lZc80Q^SRM-MUPo4`'iG?&US60@:EB0c>+t?QMNE_I8XOZd0mfnH`Y.+b:XY$Y:VDdQcnJ'*
C!uD!'.!R.b%ugY;@2!?N_O>*o`=r26)Isq(d6YUu/paTg]:8S$4)jmK,Zr64nE**AL[NjV23m?u\&skr!5ul8$uHZs!d\-GrMJ:-:s16P>A]N-f#2LZ
aX&Q/*-G7PQo6je>"8gg0PH7,-,(BC@B_Vsh0?'@bRBXagH?6LHi%hDVgF]lYFi3MQfIa`!fQK^)W=lbB\6kT:Ha%*=Ph1&f1)BW<Wl#8GDBjD2X_l:/
f+]SBEF0i-+JbTFTK9(.[(4YDcjthSg]?D[>AotFe!#I%rR]?.e+D3AJs(#fM!On<8!:WK/%7,U8Be^Wj\tVSkrnKD;-VCi\Ql)Y/C@#R>qok0%#e5hO
E3;C51ZMefF^C'*Xu4oa]KI#M`c"-1tp^/\C8Rp53?F=kb5%7uuFk*WuLeg7Ec\ok"q#N@e#f4_5b1;Gg@8bP;SO0+hNF7$Q.7T.ST6^lKQCo^;Z6-!I
gJ1G%-f@[GfV[PQ-P_cek);XGF)%FuK,Ms>m>I'aOePR/+24$'=s(qMVpdhifjU5s+]BSS[o/iEAR7]>Z>Rf1bDOu2-Y[Q$X07JlsFS*oZ"gOARm_Wd3
6L0PkFp38`;,8gjC4ksh6g(BtD7I5pr,ta2irZ:OJVSsb1!:+1I_esKl%*Uf-W$ufShq<+<$1lL1XgtZ)CbSr5271/gJFRaHfoNH;A[s(1fshr#G.:`#
YH;A)kXA'.F=.8<`SI1;:,`jAfprc`>5gC!d;$'qAOL9F*9n6!=IlJg3p`=bI3ET\dg[NJV&a[G/&"gN3VI4ol(ch4*L!KD3`V2<Gc>WuPS6,/c'r=ue
Wdi=al_\'d)<!T7IIZl4s-+(nhi9/4)r6RKcL_a9Ab>kK7R(*JuF!^0m1Yc]Jo;f(3Fge;niA^1<om($&!ln>ePO_h=7O&R#Esir8#Itk.F2n)gQX?WM
:[7[N88M\)%A)"7CjR[2R!=m%F4*oLj849H^9E2qH^eK@=5F!#U&7X$l/cAQSNJ>YV_*ll#;lHrF:WI[igP@ZRedD)Csld@S%EZMJj^)@7ri,SOt[+ht
%:0`(Vnf4<t,<CAV;LpB&\bE,,`lg7<hMHq_Hl*RYJ@l8q\D[h^:D4tI[QPnt)ZsPQG9Z?+PCH'9caPZ.1a74SY*`HV&\W/"q(t)YqZI4X'?`@YF"*?c
Cn<AJ2*!LRqYp<m-gc^;_H,)dIQg_q<qAgf%9]/]Q*nT8L`d2h=dHMaBn$#BmgU5[]6/uk7RVa=9q;$oSKnOSdZB#pj^;J_LEAp`$9]XLtYp:h$BYNEA
5BpCXVoMYmiRo`-$=+IXnP119ZA_B$e]SW2gM;K4BVuu<J"=AT]!r$Ni+ol.UcYu!R^JsI]6r%`F_S$c='0:&Pi6&#jHm.GN/a-?KA?g;k6>he!]S;]^
I@hpS(e"Q79=/8O`-=60F%sK@l?45UGO9Vb\]/&XD6@@`?XsHWC#jLf,k*=@m)5#LW-25N[Uq)H`Us(eghH18G;I:YemEK%0J+2f5#rO)flFm.s;4YMu
@,o=!Gf-.H`HpA?X#=\"r%g,PG:b0oF/W)5Q;aQ#+bPYu;n#:Md]_Dbt/-NM!Xpi.u9YTiWj-;b%_+dU1g6FLCMH9QB,A%81Rl5_%1k9bDk<h>rUAVA%
f326U_pFC$c+qj#/jMKZU8BY[W]Dt-\d,t*1Dip$NoIDVEKrmBo7aY[6W3?X[06N.raY?b8+q&6*,11tTG`m&sA\D:oD&mt1T%Ai';eA6@)^F!';)jTL
+Aj(&sJOA?"cHNMR[uZ*e?0$pcFo)mB!1HYt"9.X;?#\=iLOG.7DB^^@G`6=M]49a"hNeta[Y*YTm55npSZ`Zs`=6?K9++,]l*]oF4dV!`;?-En(:L+.
HbRK>9:W)aV@1[2\-OGp@oE@I5?s4ekKa0Z-,u(O`uH5C3#,J.mLHptJ"l@^!7_G_<H2`V$7--V/#m$BIPmAXkX+crX_Li'P-fke5)1#Y(<^*PL5`%q,
/@eOJBZ3V?Fg+4@=>KqNFIh8HbZl^h=8OT+tT\`L#=Ak6Rnt^Hsm-Ef!2L1i5`+bFUenuHs;,G`*hdNI2)u"7uP%f)Lo,u6,q]a28SlIjAk!Z`NJ+.W3
NT\D.Cl)"Wt):%ALbq8k=*sm=Ihs-_hV:I1Lt28>+AUG,ZJKVaN,s5S/Q5gnDcp/!/@8>cRQ/E3Y4!iuNhV]ITb58e`k-04)R=%q0&27[-^5k]N@%U3n
o-fr6/(T/2sTbKEjO,;blcYRIWhZZ[uHjTCMD;RMI-2f2E=T]ouWMDa8;5.2q_WM2@GM?B+dE5UPr<qU\f-m\G_\W8S2WFXCa2$i/lgO%?.VT^'?!J@N
WEmuf0E^ZZR=29N3dDFq.B'F4mb=nT<:/#PPFa,_s$%oj7K`/s^-5L&<Qru&UY3l:=kWK6I-P.HrW$E=k/mdec[5/aPU`l3J6,)gI.@d&el#).=5m*nR
&^C.r52@1-pE*(.P6WVi3u5A$i[M8fUh!?U98/p<%720dY-PV&\<2PBf!i&6?LA\c>gC]_=N.P2k?js4M<$\O17lUV4`qV]K449-]N@9E0?%4eL6ZZ4e
Nh#kWT.gU\3s=M1_ZNt6Z\Tm0]90HI"s^gTSK^&L/fEtXEJ81*N;B(At>-oq%Rb,*;CNk@IgYf=m3tc+&?5b5=*]heJ-j"!U9h!g]9I?L+WO7K48;8@"
8J@[i4['58_6in"$,"n1X`mTQLe@mGV_Di8t2H==:r(6TTo^[1hRCms_LZgE8,C"?j$sKajsaaA6r*a0ji4qW7l"edbfkl4'#'"0698FODBmcjD6lUtY
7@(hn(D8;1pE%4R<7D4dU/_#^NtFo%BK4'f0M,t7!1<,\tkCZ6;+3<1Q&1J#%ER&&k7g`&j]/3)UhdkKpXf)!rn(K2jt-ZDV9/P9n@\u`/0k=Fc`hU*G
I:=+0(mqLU,\g5o#m-,Uh5!!k<2T^NO'@R%8j_%IOQ&S?(O,?,/)O:Ji)iAOKRpS@-@f-^l_PAekfC;?gZgOnt-@9E[oY_^s9nU\P60<#+CrA;1[rSk"
n03_ECt?7<%d\#Bq+V_&^cVh(H5`,-;nGsa`g`EMJB%[A";@L6\Dd1B6EL=*C@2\?=&A/j[oVPbqMnGUnW/cX7U1:gPO)-,+)p-g1YWf\Q3/14D?Tq\<
&kT_2"7\9N:P3.o:M2gn%apmQ1@_o4Tl/!WclFVA'e)\d;Q#8LtK4m_1QJ$m_NLV*MC^DMsT!C5J6iLSt<]AEd%/S\gKAE,-);Kk1-Mj2*&-@Z$LiU<C
>;UYJEu[7@`1D)OcpU_Q>*(YRD9_!u(q$e#ZZI;AG`R8[ArfAPsaPb!\=up#3.[5P_c*=s<8c2E1+0Ma4_pVWp;dH)=bsK&NQm`>Y=..WrY$GJQi*/uN
h.acXb9j1]j.,H?G9CZV"L6n3".;,nJ[T(V3DaLp6"DBs0+Tp)]#cM$ge_Lq8rXP.]hC0LX0:#S[OQktpL%]n7%N9('(5`5LuiG9H8diJ>&aE!Y0=RFo
J4eF%SjZk](=[fD307_cm\OYtn;+kOj5'O&$lB2n)_SE3PAGk.k*\57_R1D0]-*sB%<Lo+XXh;3;[U1l`W?"pd,]`)8'RF8l2`%[dE;eHiiSP@9FD&Xg
Ii*?r,X3i(D,HQ6'd?pdr,X4r6)t^MZ,=ar\M9FGBqOCiM+(%:U2mP`^IqJm`)b3MMtscQb\DB+(iAbM0G9G;l^*PLG_S54CaOVB\i66<GWQ$h3C%$'4
O7slNd#@G[<[`!)%\-DG!Kg22cTZk]AL>rCpsWoY<jV\eQl`HE&Ko=]M`Sk\N-Yu/ZAc/Rp"q9G.oD(k?qZJ>_&jS"`LE2kLd<c2m]AJ!-d:ikPFOF'.
O[[^""I:nfI1KJh.`HD+/T]fd9f0HQumJ34'd^XQVp1V!(&iPZfupldk;Q/P1.cYP<oAJ(5cb"7Kk[7Z9$7L#1<-$O^33p\(R1O`;bNG-@^MHISC?;@h
7lDp$1HL.Kp'Mj;n!'OgKmakOC.#r5q7^Vp";epa]RkbX1g/8G.03T6=HKNsu?SC-<7i!F.-4)WH*`;*.WQ<oC9^U<r!Ot9+ob3]8&Q[/A)G]UkFi.S&
ggd9fJR*!bQEeNl%G:1I(5e%o8bO;o^Mbd9WpQiIPB[4;uf(4UY_XA]f_alO6bnQQsZYH:s"T/7**5p!XHZk3CS!q*KOf27rg4/)!\SF5Sp?%.l]5Fhs
l'77YlulC2KP?_BJ;f/8g56)PG"_Rd4E(>o%cX\IWoVsV,h]fL=@"-+1l;aJ\YSeDi(DU,#HZ!]'(9)uQF0ZZCgCLaJ=%9Rr8EZ+[qO5U.5EE8U3<9.2
c4]%SRFTt03kj30)@?rmNF1D6D?&\k4d6*#+B,If$'INrT'`1+gV;GeIGja[[%W$$<E/OI2i9-n+?>\_X[&&1.K9#@rETc&N,IU`Dr;,4Nf)Rj-u+Wla
%96UA@BWn<%d9m(%UfJk!<r;P%6`J=a7KpOAK,_lmY%!3e$Po;%)IdcDC&$aYJ8Gp2YO+u@_smcR1Zc)l79K4N;Bs,L5.=4hg(gI-!M,W9&]#7oD2ZU3
FV_iSmi",&]4n!skTEYUOSX;W;B+kK]0ap.##^CsrA"69Dp*,XMQ6'.5V^WTCA2($>.hCX_";/gsCJ+</2dG+N2EdF%]*Oe]Q*l0\!Kp2G5:OAU1k**/
J@W[@b>qn2@'G#jHe4<?WA.=p-"/!"P`X(IjR*&meCt'$.[dS0SSUNC6.+tda7Q"".N@r-mbIX;-5l!("leIuQ<^kuHc>QZ>O=K\)=i/?EpFfC)nm./*
9;;X,'e@`Yg(/CCK$`1B21_<07K03X``4pNHspWW&R2=P`%fKD[jT3X2J$Yf,!2Iad`u093!.[/q?V7PjQO?9HeT*d[=1^kKq%Ace-64RR_!`&rAMDCe
L:dYB/_bZO&Au$H65NQOXtWR7nH(hq@GsE@$]WVA$0jcBP,>X=f<;&QHS*\j*RtYK"1sp^AjVta?F&mm^t7iHO3][VL*G%0'5]9eAUSOqWh8AMT1s\^m
.C\(1ds[_in@7AkTg<3U<iMr+rbr?Jfk<iGnLiL[`Q7q)2Tm/C\W>S1'L+:OlW=@Nr+JWDtC5(R$^hUElkZC3uaBg9-RJG(VP*.g^kl0mrIIbd`.C?"[
ZXU>aI>1S-[4N$gV@I"=nAWbp<JVP52oK1NYe1i_tedq0QedYr![`/:JJ3*cu=Ob4jB'F[mH,ke&!>KTbC[8=gMEjIuo#.Y@R\YGE9(#&&s'io:k*"9i
gL]%uPWg@/*;<pPsdBXKu7-Y)gM$l1S,ReNs<%D`iG*'f%gNKXSW(-rVr!_CdIRDbCOXjYPKSj/K04:dnnT,iB&[%]Vr:b*42Cc`"ldP4tj(C$oJDtI>
\bEO+hCRCJ?CUr1OE&lQZ"Q4ejS9M?q4TU"LVQe-6KOU73TinHKi*7sK6+&^Q;o?l&_cF"&koTZR^Dr^^[%Du,H$tCgP(\X&#+K_I*Z+nAU1a4*//jSC
%lt&/:,6'\&ds@$jBT,T@$27`IF%GU4'o;'BfudcG>T!WlY?jqYp.\mSj/W54saK+u;\bn3<X/ei(`[qks-6_"BpdqNUNVM?nq+.FG1GNu+faJr*3r!n
SNEZ!>!rgJOWPZp:[;!j&V.4APIZGaifX>R^j\<C&4)F%nZZ2e%B2]@Z:qHX-ci3-<?T2*L<2m^Cl9H4!07g=r[4s%<WD'_a=i&-7=t03TRG$OJCQELZ
.eRa(1RP9`u+cL"Uo>@Won`/THQajGY![_aYO'.f!QLcEu^+q/"nK/hfRQFfr8Ri83n*5m`i/ig@jS822Z<:mY-@`i-&T;54qd?F$j-h?QaMIgJL:Mg0
3XV4O=\YNSZUnP4O`o.c*<5)RQ&N41<kNET##G]e"@E(<aPrep6lG`@-Ir[Y<9Xh't:pYsPT_cNE3>\HS+aIoaKEglhNnuU51[!@-0/AB*82J"*?k8=:
.Va0!5s*lhgE$>`n\?[()p%:Q*"U#OeS#B,R(-/'ii:6)Ap($1l*nte;DuML&Zq@.)Fh!mV2q%&Tp49R?6,ZOIeEW\Ml4VKZcCrC5<DSXqF@/*``<MM"
Hl#PDD;U9`35?>RO6gYGV46cCY,-ak$"H&h23t5K.WH=!fBf:E'q(Fe7<`Aj#CdjMcTR<V:LDbjd+$OL;Jq!b0ZhJ&NSsW7gFr1>]P!1qoI$UlQ=]@Zt
b*C4]JON[*39Xh_h@%HIee70V[i,,_C1&$qD%s@%18*bOM6YbmeBR'5gX6A/7AQN7`_oca+SQ)Z%k;I.MmJ9Jf?r8CrCh^bhY;+)hX3M5Z<NM.WCo^Yp
mA9jhd;i9?MLf,LrF@5(TE&M$2a.ZD`JjP_-Q7t^&l0Du_(okf4RWRP?IOhE4%CV88rC)>==_'.\3CZW9=-;:Xm8@h<tg[\ajAs<Q$1f)k2CV>rJMYfY
c'#B"^)US#o6MB!h?_$1EI,n1e`Sme6]FXpZcr,eC^")/eR@4U*,sUU/LWXB(ShV^fXg[G"CNF20P&2gMN;?ie>[8nlie<baN7a"8&jo+A0W:.Sfq+Us
dTD*X;;ipUQU\S)4eY1p=#d5B3i&GJ0lFB/a3<'S*cd[+G:cJr+t*#Y;8SP]\4Yt<jQsH+h5S5.H=n3$%4GJo)ZMi?.gfIW$<\>eSXG"9D#-`p8%WQ&5
fK1B3uN*E!.s4O>+u&$9^;$L)$%%7:u;tP^0WfFj1Wlg$tgs9PG^ssQ#\+MZ;n",5Bhk9MlQc=\.^Ns]UpCU-baUXF*Od3ABcoHd(k]=\\k+.c!<48+[
o&Ml@M4:+%4.Sj'.jN^Q!(-GdL40b2f!K[GABo/Lu[=Xd7@&8eets&?Ao7dGLZFbmC,%T,":aRV-iH/?5%5.]V_TWUAHqI5*`$qU2Br%`*nV/4N27d@4
g2M(#M<dm[&Ho-OS2hZOE!bJZr\#]ZWq9(b(1's>9K[]Fe2dWP`?@0af8:P<!he..G,<;1Q[J;D2TX`d4PYA&Q]_KiZGf$Ph@<Gk$G+1P/N@A-<g/PRC
$/iG[!oB!i;e"JX1$2qLB.tK%S#/cifh)"D*r%"2uW.<E;XPn/UX,DoTb'9SQF#T,3@e9<9W*$iNpba%Nlr[Rga^'[]`j<q8mZOIPn[SK0M:EM9,*B"q
@klZrF?TH*`Wpc]Q<TnP#\\6#/8P[86,KQ&/-@3%f#s!+K^/V]6n1HmCNEB;E`>#3,,&<-cT9StW`).Ce^3$`:"gtqH1&W$?(ab19Rf5:id=bMQPX@1i
"U5c;<=01OIDlX)S^c:)u2[iYJ/PgBLdZf5j*Zc>.''8[N#9H2IkAG;G@L-1b;AKH0PH4AfBG8@T\O=PG;+5S5:&YEFKddi5ffh5)seTP2bQ_$.:dU?;
/_??q7C1=1CmFd^L>?:DdX(B"?2YED\eaJE=tnWDq*enl@<H,laL`aVpgr2S>`<c#M,2jn/>iMs!l3"Xp_QEf>1ojDHU;8T4+*l<"[V=H!VCK[@1Uq4^
4')mZ$uF#!oZlWq5baeaX>\Harme3iEi_s+"a8j.meRst(-T9-+`g0V2G*-BIB&(LuO?q&L,k\,pA@^@dl-.qu^o:2ta!6VpcH\hFXqrU^L_-D"d6HbU
:po[>C0T(*2^p^DVK;Es&TK$oG<m)/>Xg44IQKP$YSf[lb!6Sa/p[jYf8^W2JBjVWS]?SEUL,=C#3!Dp1aFFN5E_k.p?)!M?I>sG54g,s`maugtIW6U.
)lT/ZTZ6l(Sb#,UrLUG/^2?Rl/miKL0&+6.[gsi?=:./+[g-pM&Zn(#.4e&9ER/lN)D@Mh)4Z-SprDFepQ(r[5.7"kY#mbb!o,LH@OG_t)*[nm-F6m]c
\9dDo(K<4MI,A43#Z`Fj#N\cf(mke*La>$#1JNWML:f?<K):1X-7Y7@!OrCS#5\I,h68`_SV#o6c*n**tI#foC:flT3_eZ^S)Q"^aq0,\U'Il"4/cF',
#ap=)/JNS2)[BdocZ"%tSC1OE6bS,Q-jpU9;WW8=_A?D)Y[0C=$eum/-"&MSdDh-?fRJT_&6*=1J>WcrV</-VM7(1n@r\VD2O<&!H:eI>fj^1Hf!gE5e
6q)CjQ;g3Bm%1h2C6if'hea2RTcFVB`r[@^nTb6ttnHb7lb[*NJHqpr)fJb4)<=u"=M`"%8Q6BZ'9@<W+3gGUMWHplGJcYj\`b]*Ra3"'7ujKe0J:e%e
CqR"tDM4hoF4hH7@m"!.D<LLaREN&b*]3Oo=_t/KZ_^ps)[,ai;r(*;d;6ZsB3*U_k8ELc64bSNE]HIMgegUX:Qq<pm:fgr<a;^6+*%Pe]cf"8KG/+GN
+$6n]-:&^$ftjTM[-]%egGb:=g]"\Uc'&r.rWnJIe&Q+A[n%*]kPD[&/m$Zjm^<8DR!;)7R=;C-dL#R0T9Am2B[4ALPg.bSPm%ADB&OdL<RfsY@a;'(9
o%a6Q=R#&$g'FHE*)`CerW=<#pl7&cp+,^J_*IPh4S]:AnO@WZ.d)M4K*n,,t2Sg:RQTn:H>13,EY*=fg.>Um;a[!i'7W#+/%Arr%G9V9(oT^g&_QU9g
NZ+Ji%G*!3qXC_:cY5rdZn>)hZ%Bq8PU6*"LHH+k@uXYYfqkST3XMgd=a]UKg"C_\8OlpKgsjCGm]BWCt%nGg'DoJt,W>VFfO]*Th;C@kEV4AQ92%ARC
qm[ZQ4$ZZAd]1.c!P7PV!3%V,asKO.mA$^LH$%4Ok*#t=T1^Ci17B[WHK%s8'@45)O&Vd?*us6EhgMOlIIM0?&$E3[VLh.DfY(oY8PVYC>r@RmoB8P`A
3YO%MY3'M5\&eJ'^X'0_om!Hb"7kH+VebO6uSt;m(6NqVh/5E;'K>j2VB0An3<8gfjodWQ=U7!Mk:ZV<bg&2jpnEma;E_E=Si^?g:gn=L/EX4]7B/I)L
5\.&dQBK]C\saDA!m5u"K'hbJdQceVnBcKpgo`Af'F-FgX8T%HWZ#.AL+BiP%r\VjS'14F0BUtZFBacgp&TLS$R.6[r)NQ1ZJLsO3MBEdUZ>2p@035K&
t,3S'j!K7gdpbO3+15A=Fi=Jbgc=p9k:3^RY,p'!^/En9,no3"4hZ'FF1Q;ba`:oWm>]uC_CT6^kL(U$HIh1f.PCHdI=KiDtV#iPK2!V4HB]9c#r<,BW
U(1S'ZAkJf5+q!\d>Ccl6N(!NQuNK]h#/_O3sMs6bhY2^i`T@+fWH[$,;u7WD3=4?+R$Fn"uM.CG^c%j\E;6uUWd)G-MMmVq)Te*(3gq%!3M<a$iudi4
AM;9G(JWi2qYm,<NYFPcAHJe+qh:O0QjcS&S5OXu?M<7#J7OF4DH38eiBnkV689h4`8rkn9!<JRcI]=HeI#2^XY9>3'L:#jQHs8"%i?c"XBQco!XOe?^
R',7%;46Pg!9jC4tU/cFrTRE2J<(A-G=B4u!gMr0FEHa;NPup<ao?iO.iE[l9`D[X3)Y\6Y8l+]76K7i!XC;MuKhbA<+s)a`gWf*SG<t#K(U9pG3>#X4
39#:H@uTnY<jD#*?Bj3pMB\k/=;`VmfiDWZ3e$TNDb@;q7>Y)K"`tMR'_i#FB/u*0E=&%ek+H[1dD;8,iU"SMN,1/aM-`AA/ft;thu=TSg1Wg![N+msV
]NMRfluM8c`*75%hMP*)t:HU9A"sV'<6?VLa&i@;/Yu9(*HHRgOK$KJqke^Rg/o[^])!!Zh<PmgTEAgI!%>"Mt+[X*io8B<;LII=#PL#KWmgF!)?35F-
Q//nKhmCoCHd6XFaQU_g[r6"5.!49'8s>!OL&VHEcXXO8=J[Pui#ZU",g-];e%'W&s(W^r0^soHM>5Sl8-[p>DE#8iFSCgcI[CVAdn5QI*u%Wo(A?5iU
8o'0JC_"`uR0X$f32%,U-u_5K`tZ9)jdP$%tC;i&F#`jt&+Pg*gC7JNRf,e/p*):2X3SV<%89GK0^LJ._KB/N:23J#V'5cfUVPXjh14)gb'P!F-N%G4&
agG=!)Yf2gbHMP8e#pA''8AJ1skV97ma>p8eW-HtQn@[8R%.@*29iThaq7n[]q%hR[M5``E1GJSflmL0L@XEfEN:#)iaC)Y/$eUo1_Q89u#_VWkRh,Jh
2fFGghVm(]qnr-d"8Mb3L];XQOqLF8;MVjRIGHt%(9IOpbgL%q!iufq1<KaF5gU;9`TQI#dle"8i)V,,A`V6.Y/kb3F;=WtPqF3C'##&=%4g(:9=B&NY
uNkO41HA1ih>7&NDBo9[40)8bA#0iRAq\J(@eEG-b6FA`^?Jg.O29WMbfC=a+djEoji<nG+:be<rP;U8#JF*p87H\&Z$i`r58NL)#sK9%*9M3YRp74gc
T5(Yl2nYKe`fO\Z\Q?EXN+N7?8U^]J!a2CiA*jEL:EB$-r'YT";_665n'`rlDN0KITJ`jZS#NVnSGLAsr1t5Y<N=7FsF(Ers/%,cR([=GJRgD>9[29dB
[PhU3+hN)Eqb_d#i_oWi^\VFBmVm<8T=<@jNp91A=DF^o&Y:!9tfNuq%/0&V"X&9;bC^Gi[LhT(uOM3QJAfE']"Yuc9_Tn9>'+tQp=da7n;WD?'S1JAV
o1(*)O3.nfh#o"'";'Z)1lo<?_+N#4@"$-(+do%23S=#`17.9`EVfK&ADd82/_E-5`@L*NM$O+,WA&kZQ-\n=:L(5)GCTs\D3j5pP2T*LY"bS:9X(fj=
i+8%93U.f)QKpA@s3qM_QcjOA=!0Tb\bkWqEu5<b!%tblbdh]tR$CKt87q0U*JpmsZ=K(#C.*HUA/<:nSa;Aa^JFRFcA0<O:u+#"fPAG>e<Z)**7@/r<
,pB39E].kB6mZ3a2tW1)CsbdL]eIogr[$rMW4MAF8\'k%MIfHU/=>XY?C>pUl+P;)Smk!ng]ZoLT*L8f("n246!K7\ipUC6uXYio@#=fl)4se^RNMIp2
!pVAk^]J'o+F;K%&A2D<U*;rV-u#NsmNp+<BbcH?nW&o!>!.kQ@M)g]Vej_N/\u:J8Oj\0;=nT?bJYkL4GJ6ZVs1fH1u\cOKii1T[kc-olf-0Zd`c,^f
LbFc&X^Qm$@I-lR?+lS(3X)WBY&(Q,KS0(<,'KU8AX::`$8<E'f)q@4A&+UY-AJheD":c-0@h6dt/1fT,gX&TaA.,Ug>)NOnBGGJ36)[r.TEnh"2=^hu
65o^r^ddD8\;jX!Wl9kU8%21.E[p)nZ%V?[Z'l>dEb5]O_aZT@0bg3@A!&7^gr.&o,3,t+Z7j8K>ALDW<!0Q&/%m2AjRp2\5LcGpZ::g27L55!Y./Z,S
o;9/,3d=CUI=MW_Dh!?Lp\uNH#$7`CR>YK'S;:dr@S0.-WASj&N*'&@@:#>md:f2i$fPW(I8bPXD^%nDHq?5opt@/CG57lFn'm8N>NP,rDo?W[V24f#J
7');lD=lP^<4V15)rltA/kqX`Tsf;(sR6Q*(Qhn3Nf@u])iO+<'!Nk=.S$>363H2)60BBZbIDoJ:-<KkkTrIlQ9"Zm/"eihj+_^]I\;pQf5416KA:QBq
NX:OYe1s@OD3]RL5>R&q0'C!<],9R@;5g/#&PP08eF?[k7Tr7Gq2[G<(8b!=oO"<dTi#=Di*r[k#-J/7KGYs7V3q6*+W<3:5#k<:b<T[O)@$jeO;V3$?
!)3NPT1rQ9m$D&TWR=>P'/+9%$SDr/C33ZM"e%[K:EQdL.hA;Q:V5(oH$%OsB(L1SUOAc^AE#2U'0"\3L0dKjpaP!BS8=@mM7>qO]:.I#^ibpJ>Xfm7N
`RolkH<b1*Zd^O,!S8@=r:Hs$K:0p'YmLL\k:]Dub\sPVh^5%2i\B"X/a=W$KVNQ#4E:\*+d4dR!2-hD?=W1Ub?iV<n>6l_.@`o`;]9$(J$r@.\b!\9k
ShLTQ;[IS4f`SggCbS.SUF3%dDNI>KJ0#d)e>uF:nNdXHchn'0UXn,Vabsf8Isc\``4tWch6`-&X#p0j(E([a'%\?JlBOInH%$0%*.;.siesC6Tm3Esi
C<%*%mV97k4,M=RqFCGr,A)/J,e:'p@l?#mskAls7,iurL\T>gOK%rhu9gos6[T#rGV^[d)mE%4ukX>bW)TXX7=ql""1`:FNVWi2`XPnpHSUNTN;6kHs
T_?-.c]W]W*NA51RS[PhL-]@d$e;&]M_R6Q=]rb%rU`SdHDs%:4Ud9AtsLL`@]lfNS]2_'"M%3@ulQhMf[!,S`os6"K?:Uge5.k(0uhE@uFFS3,40V,H
M5]lFH<K0&A>oH,.2D-^V'mq4L%\rJ:oPg5=6'@qIZ+uAn^Bkm;Ad37c<]mHR/R24l2PqH5hiDIpijE^6jY>IVNLDW(j#2I+2q#cKXZl0\eOAC4RN'rD
qXG&NN_1Yk_m.g,8)51$Ef?,d(kGoEF:/g&,&i2!?Ra7"gW8kO#(q9L25]l#DlbF]sW.9Pq$"B:l_B:+RWU\8ug:I#:7jC<iGdiFF,FN?<PbkI,d/M.e
?spe\VEdfL/?hr=Jg)'m*S:"K)P4/>YC,d1bmd=73p@7aO6/uZ=KlV)HHo(fDQf7U*ge7Qp=BM%EVkVC=s)GJaM`>#[[gEr.D2g4$N;4Ie>Y2Z?>aC8j
8@@_j8>`sn=nF`4^QKWY2Xh>btBJC<XC24XFJ*>W!4'$n7)Z)kIi9e.TIUZacj;Io%l%OE:BVJ?EIrd#EUd?K!sH4$^@m>0W>U=9dFu,4,-BA)`s^0#u
*Zp><fM)53$^>n@4(r'l:G%(Wc>\"Q,,[?C':?R*K8j=j8=4e^VGt&Sa48_'/3-\E0Da''$9FkI3'\11[7t#Xfq@)S_-X5cOUah_J)_PchaZ,VqMqS),
GMk4,m._tDk-%-Y>mo3\BtJl,WM<5XJ$-49mdRKW'7N)ZGSNN7Fi6-"hgK:d%5RpOP1cY`h>p^6o3hL,dT#@u^*dVtp/])B!a!;tF=ape%.ck=k0pR5;
"ORZ!/PJPmY,LGg5?bacURtfKRGE?f)p^+O]m=![u`;,_R9#keF,P=19*n"21M]ipGXeuV-)D`DF`=Je)gA]^FOc1l_C^E+5!:UaeP%Q8^GPLg/9@"XR
rpH536&`RZZn3S;r)$rL;VnW4(rqVBKA;2a8<c[]9*5d%`r$1:?C8S;B6j:0%t-i*F=7+X1Y!Y]?jW?'7$s,2VbF*[G+0TB>J,C"-p'+.!Z;ol6d%P$A
ntH>#!Q%.V6tWJRR=8E^8rV&'%D(l4Y3)sgID!d1]U-:YGqPAB^=a&3NpCld]_`E?4aQUq_J(E?Ornnnp-LDZn%[i$a^7jUnUAP^du]qa;XE\p@)TTT5
9'(U@b\ED$O[q3rMQ_s%B6ImD.t]ic/OJ`Vssinhl1/a%AZO@LoU4+]X?(:3bu$9iK1S"#ShF;u(s%:O4YF>]Hn"*D0<6Y<"]"]k0RG1"FCD4P!Msn'@
<C\(d0lr3P4!YdE,bBO;-L6V:j.2C`d,MEGL\2V^Q6R]IXK[YYqS\UdD/jQTE]PgCWMkO-00hsI5V\QYIBLM9$!N-G;QP_JMIDO@H`_#(EQd?"2.;.7F
!UHQr$d&cJ,DW%i&(?[O1g4mZAUC]WPUU:D@IEp2O-CrGS_n&BOP\Gtl&)<JF!R1iaOL(1Njq/uaD2"ooL<_iWcfD$'-Pe\S:H1@,WacU^n3&_:<2&tH
"qF@J+I@t5q?><0h/N2o+GsF>FL\q.[:/_g<klS0-L[o3hU1MV`d2]q,nOBG?#NQg<F'U^PGmE962,&inXm?WS"_DM+Zi]m7/Ep4JeIcH(D9pE:u>Rop
INAa_EY]jU_coQRWdUb(OkgC?UlMS&&YT7iS1DkbprbZoaa99GP:V&c[QiBMj)Q?dFZ;-Dr:kd+&m+4L^^_M@[#'Wk:g]99b8S`3-ZAfrA_:oP+t"H#a
3Nn?kXfXa2'5r^&ZRt,[\R-?\@F?34KH]hqb<d0QrAB&2p5BZPY3:L$rTo%AIZ\U[h#u!':^m3Y$VJ"J>a6=/JW#LGS#hO2a=OV2P]Mi#g\[D7g/0Lul
oiG`j4OA]AJ.'dmH3K\lsh\q'XXI'R0n.$0Ot"0jL$@dBd3DWfi6DVP`uh(RL>(#K.M9)+"aD\h4^0u+%FkZDWm>"3/H)-sO7E2H/"n+V/u@aAcehYm>
DZ-6c>cXC.E9hDlOY!!I')o_LNXT`I\f20;D(5qTZ^%^tWaM[%`n,V2eVc0%neHEeDC.u<!X)$16eV2,Jo^05sO-(Y9ng`4[)3*umPfYl6$bko)&hOK7
_DQ5EC!#DHDFgXGdk4g3ei5Yk;+MP2r$Lpa#>GXh>+jke%68<WFq-bK\%Z*DgUVS1d7M:9eR4O5#4ue(7PB<5]q5El'L@,2"@'cLB1_S5r-Y(=BCPL]'
"imi09b<2I_JF+5Jth9P2K,)E,4QcfXF@"<R%g7\nQ5T!hPh<o71lk(*-0nLe^P"CN<pii"cgQ^i&#c\CD!(UY>n:Q)`XM@MEglLuBnRI08X%no/l]4B
NXT&!]Z]mq\T!A+?GXBX'(fXM\_\g!)[d8FY\2(Q_dcVEpMFaP&19N)(:6.2;a\:o.DL'''
	exec(zlib.decompress(base64.a85decode(_SRC_B85)).decode("utf-8"), multiCMD.__dict__)

version='0.54'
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
