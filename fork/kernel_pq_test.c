/* Verifies cases.txt through Bitcoin Core kernel script verification (fork build, QBL_PQ_FORK). Synthetic data only. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <bitcoinkernel.h>
static unsigned char* unhex(const char*h,size_t*n){size_t l=strlen(h)/2;unsigned char*b=malloc(l);for(size_t i=0;i<l;i++){unsigned v;sscanf(h+2*i,"%2x",&v);b[i]=v;}*n=l;return b;}
int main(int argc,char**argv){
  FILE*f=fopen(argc>1?argv[1]:"cases.txt","r");if(!f)return 2;
  char*line=malloc(1<<20),name[64],*tx=malloc(1<<20),spk[256];long amt;int bad=0;
  while(fgets(line,1<<20,f)){
    if(sscanf(line,"%63s %1048575s %255s %ld",name,tx,spk,&amt)!=4)continue;
    size_t tl,sl;unsigned char*tb=unhex(tx,&tl),*sb=unhex(spk,&sl);
    btck_Transaction*t=btck_transaction_create(tb,tl);
    btck_ScriptPubkey*sp=btck_script_pubkey_create(sb,sl);
    btck_TransactionOutput*o=btck_transaction_output_create(sp,amt);
    const btck_TransactionOutput*outs[1]={o};
    btck_PrecomputedTransactionData*pd=btck_precomputed_transaction_data_create(t,outs,1);
    btck_ScriptVerifyStatus st=0;
    int r=btck_script_pubkey_verify(sp,amt,t,pd,0,btck_ScriptVerificationFlags_ALL,&st);
    if(argc>2){int N=atoi(argv[2]);double *d=malloc(sizeof(double)*N);for(int i=0;i<N;i++){struct timespec a,b;clock_gettime(CLOCK_MONOTONIC,&a);int rr=btck_script_pubkey_verify(sp,amt,t,pd,0,btck_ScriptVerificationFlags_ALL,&st);clock_gettime(CLOCK_MONOTONIC,&b);(void)rr;d[i]=(b.tv_sec-a.tv_sec)*1e6+(b.tv_nsec-a.tv_nsec)/1e3;}
      for(int i=1;i<N;i++){double x=d[i];int j=i-1;while(j>=0&&d[j]>x){d[j+1]=d[j];j--;}d[j+1]=x;}
      printf("%s: N=%d verify_script_us median=%.1f p95=%.1f min=%.1f max=%.1f\n",name,N,d[N/2],d[(int)(0.95*(N-1))],d[0],d[N-1]);free(d);}
    printf("%s: verify=%d status=%d (tx_parse=%s)\n",name,r,(int)st,t?"ok":"FAIL");
    free(tb);free(sb);
  }
  return bad;}
