/* Local no-X11 stub for the plot library (prop-loop build). Replaces Xwin.c; all calls are no-ops. */
#define S(n) void n##_
S(gwxrevflag)(int*a){}
S(gwxopen)(int*a,int*b,int*c){*a=0;*b=0;*c=0;}
S(gwxwinopen)(int*a,int*b,int*c,int*d){}
S(gwxclear)(void){}
S(gwxstatus)(int*a,int*b,int*c,int*d){*a=0;*b=0;*c=0;*d=0;}
S(gwxclose)(void){}
S(gwxdestroy)(void){}
S(gwxflush)(void){}
S(gwxdisplaybuffer)(void){}
S(gwxdrawtobuffer)(void){}
S(gwxdrawtowindow)(void){}
S(gwxline)(int*a,int*b,int*c,int*d){}
S(gwxresize)(int*a,int*b){}
S(gwxlinez)(int*a,int*b,int*c){}
S(gwxpoly)(int*a,int*b,int*c){}
S(gwxsetcolor)(int*a){}
S(gwxsetbgcolor)(int*a){}
S(gwxallocrgbcolor)(int*r,int*g,int*b,int*ic){*ic=0;}
S(gwxfreecolor)(int*a){}
S(gwxstring)(int*a,int*b,char*s,int l){}
S(gwxdash)(int*a){}
S(gwxreset)(void){}
S(gwxpen)(int*a){}
S(gwxcurs)(int*a,int*b,int*c){*a=0;*b=0;*c=0;}
S(mskbits)(int*a,int*b,int*c){*b=0;*c=0;}
void gwxcolorname2rgb_(char*n,int*r,int*g,int*b,int l){*r=0;*g=0;*b=0;}
void gwxcursc_(int*a,int*b,int*c){*a=0;*b=0;*c=0;}
