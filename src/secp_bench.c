/* QBL-004 libsecp256k1 baseline: ECDSA + BIP340 Schnorr sign/verify on secp256k1.
 * Synthetic keys only. Median timings, CLOCK_MONOTONIC. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <secp256k1.h>
#include <secp256k1_recovery.h>
#include <secp256k1_schnorrsig.h>
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e6+t.tv_nsec/1e3;}
static int cmpd(const void*a,const void*b){double x=*(double*)a,y=*(double*)b;return (x>y)-(x<y);}
static double med(double*v,int n){qsort(v,n,sizeof(double),cmpd);return v[n/2];}
static double pctl(double*v,int n,double p){qsort(v,n,sizeof(double),cmpd);int i=(int)(p*(n-1)+0.5);return v[i];}
int main(int argc,char**argv){
  int iters=argc>1?atoi(argv[1]):1000;
  secp256k1_context*ctx=secp256k1_context_create(SECP256K1_CONTEXT_SIGN|SECP256K1_CONTEXT_VERIFY);
  unsigned char sk[32],msg[32];
  for(int i=0;i<32;i++){sk[i]=(unsigned char)(i*7+1);msg[i]=(unsigned char)(i*13+5);}
  secp256k1_pubkey pk; secp256k1_keypair kp;
  if(!secp256k1_ec_pubkey_create(ctx,&pk,sk)){fprintf(stderr,"keygen fail\n");return 1;}
  if(!secp256k1_keypair_create(ctx,&kp,sk)){fprintf(stderr,"keypair fail\n");return 1;}
  secp256k1_xonly_pubkey xpk; int ppar; secp256k1_keypair_xonly_pub(ctx,&xpk,&ppar,&kp);
  double *ts=malloc(sizeof(double)*iters),*tv=malloc(sizeof(double)*iters);
  /* ECDSA */
  secp256k1_ecdsa_signature sig;
  for(int i=0;i<iters;i++){
    double t0=now(); secp256k1_ecdsa_sign(ctx,&sig,msg,sk,NULL,NULL); ts[i]=now()-t0;
    t0=now(); int ok=secp256k1_ecdsa_verify(ctx,&sig,msg,&pk); tv[i]=now()-t0; if(!ok){fprintf(stderr,"ecdsa verify fail\n");return 2;}
  }
  printf("{\"alg\":\"ECDSA-secp256k1 (libsecp256k1)\",\"kind\":\"classical-baseline\",\"pk_bytes\":33,\"sk_bytes\":32,\"sig_bytes\":64,\"sign_us_median\":%.1f,\"sign_us_p95\":%.1f,\"verify_us_median\":%.1f,\"verify_us_p95\":%.1f,\"iters\":%d}\n",
    med(ts,iters),pctl(ts,iters,0.95),med(tv,iters),pctl(tv,iters,0.95),iters);
  /* Schnorr BIP340 */
  unsigned char ssig[64]; unsigned char aux[32]; memset(aux,0x42,32);
  for(int i=0;i<iters;i++){
    double t0=now(); secp256k1_schnorrsig_sign32(ctx,ssig,msg,&kp,aux); ts[i]=now()-t0;
    t0=now(); int ok=secp256k1_schnorrsig_verify(ctx,ssig,msg,32,&xpk); tv[i]=now()-t0; if(!ok){fprintf(stderr,"schnorr verify fail\n");return 3;}
  }
  printf("{\"alg\":\"Schnorr-BIP340-secp256k1 (libsecp256k1)\",\"kind\":\"classical-baseline\",\"pk_bytes\":32,\"sk_bytes\":32,\"sig_bytes\":64,\"sign_us_median\":%.1f,\"sign_us_p95\":%.1f,\"verify_us_median\":%.1f,\"verify_us_p95\":%.1f,\"iters\":%d}\n",
    med(ts,iters),pctl(ts,iters,0.95),med(tv,iters),pctl(tv,iters,0.95),iters);
  secp256k1_context_destroy(ctx); return 0;}
