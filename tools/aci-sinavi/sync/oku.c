#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(int c,char**v){FILE*f=fopen(v[1],"r"),*o=fopen(v[2],"wb"),*g=fopen(v[3],"wb");static char b[1<<16];setvbuf(f,0,_IOFBF,1<<22);int blok=-1;long s=0;
while(fgets(b,sizeof b,f)){if(b[0]=='c'){blok++;continue;}if(b[0]<'0'||b[0]>'9')continue;char*p=b;int k=strtol(p,&p,10);float x[66];int n=0;while(n<66&&(*p==';'||*p==',')){p++;x[n++]=strtof(p,&p);}
if(n!=66){fprintf(stderr,"kisa %d\n",n);continue;}fwrite(x,4,66,o);int q[2]={blok,k};fwrite(q,4,2,g);s++;}printf("%ld %d\n",s,blok+1);}
