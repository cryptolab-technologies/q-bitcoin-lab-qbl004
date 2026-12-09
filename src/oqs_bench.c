/* QBL-004 benchmark + emit tool against liboqs. Synthetic keys only (RNG-generated, never reused).
 * usage: oqs_bench list
 *        oqs_bench bench <alg> <iters> [stateful]
 *        oqs_bench emit  <alg> [stateful]   -> JSON with pk/sig/msg hex (synthetic)
 *        oqs_bench tamper <alg> [stateful]  -> verifies good sig, then bit-flipped sig/msg must fail
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <sys/resource.h>
#include <oqs/oqs.h>

static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e6+t.tv_nsec/1e3;}
static int cmpd(const void*a,const void*b){double x=*(double*)a,y=*(double*)b;return (x>y)-(x<y);}
static double med(double*v,int n){qsort(v,n,sizeof(double),cmpd);return v[n/2];}
static void hex(const uint8_t*b,size_t n){for(size_t i=0;i<n;i++)printf("%02x",b[i]);}
static unsigned long store_calls=0;
static OQS_STATUS store_cb(uint8_t*b,size_t n,void*c){(void)b;(void)n;(void)c;store_calls++;return OQS_SUCCESS;} /* stand-in for durable state write; counts calls only */
static const uint8_t MSG[32]={1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32};

int main(int argc,char**argv){
  if(argc<2)return 2;
  if(!strcmp(argv[1],"list")){
    for(size_t i=0;i<OQS_SIG_algs_length;i++){const char*n=OQS_SIG_alg_identifier(i);if(OQS_SIG_alg_is_enabled(n))printf("sig %s\n",n);}
    for(int i=0;i<OQS_SIG_STFL_alg_count();i++){const char*n=OQS_SIG_STFL_alg_identifier(i);if(OQS_SIG_STFL_alg_is_enabled(n))printf("stfl %s\n",n);}
    return 0;}
  if(argc<3)return 2;
  const char*alg=argv[2];
  int stateful=(argc>=5&&!strcmp(argv[4],"stateful"))||(argc==4&&!strcmp(argv[3],"stateful"));
  int iters=(!strcmp(argv[1],"bench")&&argc>=4)?atoi(argv[3]):1;
  if(stateful){
    OQS_SIG_STFL*s=OQS_SIG_STFL_new(alg); if(!s){fprintf(stderr,"no alg\n");return 3;}
    uint8_t*pk=malloc(s->length_public_key),*sig=malloc(s->length_signature);
    size_t siglen;
    OQS_SIG_STFL_SECRET_KEY*sk=OQS_SIG_STFL_SECRET_KEY_new(alg); OQS_SIG_STFL_SECRET_KEY_SET_store_cb(sk,store_cb,NULL);
    double t0=now(); if(OQS_SIG_STFL_keypair(s,pk,sk)!=OQS_SUCCESS){fprintf(stderr,"keygen fail\n");return 4;}
    double kg=now()-t0;
    unsigned long long total=0,rem=0; OQS_SIG_STFL_sigs_total(s,&total,sk); 
    int n=iters; if((unsigned long long)n>total) n=(int)total;
    double *ts=malloc(sizeof(double)*n),*tv=malloc(sizeof(double)*n);
    int ok=1;
    for(int i=0;i<n;i++){
      t0=now(); if(OQS_SIG_STFL_sign(s,sig,&siglen,MSG,32,sk)!=OQS_SUCCESS){fprintf(stderr,"sign fail\n");return 5;} ts[i]=now()-t0;
      t0=now(); ok&=(OQS_SIG_STFL_verify(s,MSG,32,sig,siglen,pk)==OQS_SUCCESS); tv[i]=now()-t0;
    }
    OQS_SIG_STFL_sigs_remaining(s,&rem,sk);
    if(!strcmp(argv[1],"emit")){
      printf("{\"alg\":\"%s\",\"pk\":\"",alg);hex(pk,s->length_public_key);printf("\",\"sig\":\"");hex(sig,siglen);printf("\",\"msg\":\"");hex(MSG,32);printf("\"}\n");return 0;}
    if(!strcmp(argv[1],"tamper")){
      sig[siglen/2]^=1; int bad=OQS_SIG_STFL_verify(s,MSG,32,sig,siglen,pk);
      printf("good=%d tampered_rejected=%d\n",ok,bad!=OQS_SUCCESS);return 0;}
    struct rusage ru;getrusage(RUSAGE_SELF,&ru);
    printf("{\"alg\":\"%s\",\"kind\":\"stateful\",\"pk_bytes\":%zu,\"sk_bytes\":%zu,\"sig_bytes\":%zu,\"keygen_us\":%.1f,\"sign_us_median\":%.1f,\"verify_us_median\":%.1f,\"iters\":%d,\"max_sigs\":%llu,\"state_store_calls\":%lu,\"verify_ok\":%d,\"maxrss_kb\":%ld}\n",
      alg,s->length_public_key,s->length_secret_key,s->length_signature,kg,med(ts,n),med(tv,n),n,total,store_calls,ok,ru.ru_maxrss);
    return 0;}
  OQS_SIG*s=OQS_SIG_new(alg); if(!s){fprintf(stderr,"no alg\n");return 3;}
  uint8_t*pk=malloc(s->length_public_key),*sk=malloc(s->length_secret_key),*sig=malloc(s->length_signature);size_t siglen;
  double t0=now(); if(OQS_SIG_keypair(s,pk,sk)!=OQS_SUCCESS)return 4; double kg=now()-t0;
  if(!strcmp(argv[1],"emit")){
    OQS_SIG_sign(s,sig,&siglen,MSG,32,sk);
    printf("{\"alg\":\"%s\",\"pk\":\"",alg);hex(pk,s->length_public_key);printf("\",\"sig\":\"");hex(sig,siglen);printf("\",\"msg\":\"");hex(MSG,32);printf("\"}\n");return 0;}
  if(!strcmp(argv[1],"tamper")){
    OQS_SIG_sign(s,sig,&siglen,MSG,32,sk);
    int good=OQS_SIG_verify(s,MSG,32,sig,siglen,pk)==OQS_SUCCESS;
    uint8_t m2[32];memcpy(m2,MSG,32);m2[0]^=1;
    int badmsg=OQS_SIG_verify(s,m2,32,sig,siglen,pk)!=OQS_SUCCESS;
    sig[siglen/2]^=1;int badsig=OQS_SIG_verify(s,MSG,32,sig,siglen,pk)!=OQS_SUCCESS;
    printf("good=%d tampered_msg_rejected=%d tampered_sig_rejected=%d\n",good,badmsg,badsig);return 0;}
  double*ts=malloc(sizeof(double)*iters),*tv=malloc(sizeof(double)*iters),*tk=malloc(sizeof(double)*iters);int ok=1;
  for(int i=0;i<iters;i++){
    uint8_t*p2=malloc(s->length_public_key),*s2=malloc(s->length_secret_key);
    t0=now();OQS_SIG_keypair(s,p2,s2);tk[i]=now()-t0;
    t0=now();OQS_SIG_sign(s,sig,&siglen,MSG,32,s2);ts[i]=now()-t0;
    t0=now();ok&=(OQS_SIG_verify(s,MSG,32,sig,siglen,p2)==OQS_SUCCESS);tv[i]=now()-t0;
    free(p2);free(s2);
  }
  struct rusage ru;getrusage(RUSAGE_SELF,&ru);
  printf("{\"alg\":\"%s\",\"kind\":\"stateless\",\"pk_bytes\":%zu,\"sk_bytes\":%zu,\"sig_bytes\":%zu,\"keygen_us\":%.1f,\"sign_us_median\":%.1f,\"verify_us_median\":%.1f,\"iters\":%d,\"verify_ok\":%d,\"maxrss_kb\":%ld}\n",
    alg,s->length_public_key,s->length_secret_key,s->length_signature,med(tk,iters),med(ts,iters),med(tv,iters),iters,ok,ru.ru_maxrss);
  (void)kg;return 0;}
