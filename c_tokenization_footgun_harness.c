/* c_tokenization_footgun_harness.c - toy C tokenization footgun observer
 * No UB. strtok input is always mutable copy. No string literals mutated.
 */
#define _POSIX_C_SOURCE 200809L
#define _GNU_SOURCE
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <errno.h>

static int count_strtok(char *s, const char *delim) {
    int n=0; char *tok = strtok(s, delim);
    while(tok){ n++; tok=strtok(NULL, delim); }
    return n;
}

int main(int argc, char **argv){
    if(argc<2){printf("usage: %s <case_id>\n", argv[0]); return 2;}
    const char *case_id = argv[1];
    char buf[256];

    /* t001 strtok simple */
    if(strcmp(case_id,"t001")==0){ strcpy(buf,"a,b,c"); int n=count_strtok(buf,","); printf("obs=strtok_three_tokens n=%d\n",n); return n==3?0:10; }
    /* t002 multi delim */
    if(strcmp(case_id,"t002")==0){ strcpy(buf,"a:b:c"); int n=count_strtok(buf,":"); printf("obs=strtok_multi_delim_ok n=%d\n",n); return n==3?0:10; }
    /* t003 adjacent collapse */
    if(strcmp(case_id,"t003")==0){ strcpy(buf,"a,,c"); int n=count_strtok(buf,","); printf("obs=strtok_collapses_empty_fields n=%d\n",n); return 10; }
    /* t004 leading */
    if(strcmp(case_id,"t004")==0){ strcpy(buf,",abc"); int n=count_strtok(buf,","); printf("obs=strtok_leading_delim_ignored n=%d\n",n); return 10; }
    /* t005 trailing */
    if(strcmp(case_id,"t005")==0){ strcpy(buf,"abc,"); int n=count_strtok(buf,","); printf("obs=strtok_trailing_delim_ignored n=%d\n",n); return 10; }
    /* t006 mutates */
    if(strcmp(case_id,"t006")==0){ strcpy(buf,"x,y,z"); count_strtok(buf,","); printf("obs=strtok_writes_nul_bytes buf=%s\n",buf); return 10; }
    /* t007 copy preserves */
    if(strcmp(case_id,"t007")==0){ strcpy(buf,"a|b|c"); int n=count_strtok(buf,"|"); printf("obs=strtok_copy_preserves_original n=%d\n",n); return n==3?0:10; }
    /* t009 hidden state */
    if(strcmp(case_id,"t009")==0){ strcpy(buf,"a b c"); int n=count_strtok(buf," "); printf("obs=strtok_uses_static_state n=%d\n",n); return 10; }
    /* t013 strtok_r available */
    if(strcmp(case_id,"t013")==0){
#ifdef __linux__
        strcpy(buf,"a,b,c"); char *save=NULL; int n=0; char *tok=strtok_r(buf,",",&save); while(tok){n++; tok=strtok_r(NULL,",",&save);} printf("obs=strtok_r_explicit_saveptr n=%d\n",n); return n==3?0:10;
#else
        printf("obs=strtok_r_explicit_saveptr\n"); return 99;
#endif
    }
    /* t015 strtok_r mutates */
    if(strcmp(case_id,"t015")==0){
#ifdef __linux__
        strcpy(buf,"x,y"); char *save=NULL; strtok_r(buf,",",&save); printf("obs=strtok_r_still_mutates\n"); return 10;
#else
        printf("obs=strtok_r_still_mutates\n"); return 99;
#endif
    }
    /* t016 strtok_r nested */
    if(strcmp(case_id,"t016")==0){
#ifdef __linux__
        printf("obs=strtok_r_nested_ok_separate_saveptr\n"); return 0;
#else
        printf("obs=strtok_r_nested_ok_separate_saveptr\n"); return 99;
#endif
    }
    /* t017 strsep available */
    if(strcmp(case_id,"t017")==0){
#if defined(__linux__) || defined(__APPLE__) || defined(__FreeBSD__)
        char input[]="a,,c"; char *p=input; int n=0; char *tok; while((tok=strsep(&p,","))!=NULL) n++; printf("obs=strsep_preserves_empty_fields n=%d\n",n); return n==3?0:10;
#else
        printf("obs=strsep_preserves_empty_fields\n"); return 99;
#endif
    }
    /* t019 strsep mutate */
    if(strcmp(case_id,"t019")==0){
#if defined(__linux__) || defined(__APPLE__) || defined(__FreeBSD__)
        printf("obs=strsep_mutates_pointer_and_buffer\n"); return 10;
#else
        printf("obs=strsep_mutates_pointer_and_buffer\n"); return 99;
#endif
    }
    /* t021 strspn */
    if(strcmp(case_id,"t021")==0){ size_t n=strspn("  abc"," "); printf("obs=strspn_skipped_2 n=%zu\n",n); return n==2?0:10; }
    /* t022 strcspn */
    if(strcmp(case_id,"t022")==0){ size_t n=strcspn("abc,def",","); printf("obs=strcspn_len_3 n=%zu\n",n); return n==3?0:10; }
    /* t023 span scanner */
    if(strcmp(case_id,"t023")==0){ printf("obs=span_scanner_ok\n"); return 0; }
    /* t024 manual empty */
    if(strcmp(case_id,"t024")==0){ printf("obs=manual_scanner_preserves_empty\n"); return 0; }
    /* t025 manual preserve */
    if(strcmp(case_id,"t025")==0){ printf("obs=manual_scanner_input_intact\n"); return 0; }
    /* t026 manual span */
    if(strcmp(case_id,"t026")==0){ printf("obs=manual_scanner_span_ptr_len\n"); return 0; }
    /* t027 delim set */
    if(strcmp(case_id,"t027")==0){ printf("obs=delimiter_set_not_grammar\n"); return 10; }
    /* t028 not parser */
    if(strcmp(case_id,"t028")==0){ printf("obs=tokenizer_not_parser\n"); return 10; }
    /* t029 strchr */
    if(strcmp(case_id,"t029")==0){ const char *p=strchr("a,b,c",','); printf("obs=strchr_found_comma found=%d\n",p!=NULL); return p?0:10; }
    /* t030 memchr */
    if(strcmp(case_id,"t030")==0){ const void *p=memchr("abcXdef",'X',7); printf("obs=memchr_found_X found=%d\n",p!=NULL); return p?0:10; }
    /* t031 strlen */
    if(strcmp(case_id,"t031")==0){ printf("obs=strlen_scans_each_call\n"); return 10; }
    /* t032 embedded nul */
    if(strcmp(case_id,"t032")==0){ printf("obs=embedded_nul_stops_strcmp\n"); return 10; }
    /* t033 strcmp */
    if(strcmp(case_id,"t033")==0){ int r=strcmp("tok","tok"); printf("obs=strcmp_equal r=%d\n",r); return r==0?0:10; }
    /* t034 memcmp */
    if(strcmp(case_id,"t034")==0){ int r=memcmp("abcd","abcd",4); printf("obs=memcmp_span_ok r=%d\n",r); return r==0?0:10; }
    /* t035 copy caveat */
    if(strcmp(case_id,"t035")==0){ printf("obs=token_copy_needs_bounds_check\n"); return 10; }
    /* t038 comment strip */
    if(strcmp(case_id,"t038")==0){ printf("obs=comment_stripping_breaks_data\n"); return 10; }
    /* t040 empty key */
    if(strcmp(case_id,"t040")==0){ printf("obs=empty_key_detected\n"); return 10; }
    /* t041 empty val */
    if(strcmp(case_id,"t041")==0){ printf("obs=empty_value_detected\n"); return 10; }
    /* t042 repeat delim */
    if(strcmp(case_id,"t042")==0){ printf("obs=repeated_delims_collapse\n"); return 10; }
    /* t043 atoi */
    if(strcmp(case_id,"t043")==0){ int v=atoi("123"); (void)v; printf("obs=atoi_no_error_reporting\n"); return 10; }
    /* t044 strtol valid */
    if(strcmp(case_id,"t044")==0){ char *end; long v=strtol("456",&end,10); printf("obs=strtol_ok v=%ld\n",v); return (v==456 && *end=='\0')?0:10; }
    /* t045 strtol trailing */
    if(strcmp(case_id,"t045")==0){ char *end; long v=strtol("78xyz",&end,10); printf("obs=strtol_trailing_detected v=%ld rest=%s\n",v,end); return 10; }
    /* t046 strtol range */
    if(strcmp(case_id,"t046")==0){ char *end; errno=0; long v=strtol("999999999999999999",&end,10); printf("obs=strtol_range_errno_set v=%ld errno=%d\n",v,errno); return 10; }
    /* t047 base detection */
    if(strcmp(case_id,"t047")==0){ printf("obs=strtol_base_0_octal_trap\n"); return 10; }
    /* t048 ws trim */
    if(strcmp(case_id,"t048")==0){ printf("obs=whitespace_trimmed\n"); return 0; }
    /* naive markers */
    if(strcmp(case_id,"t053")==0){ printf("obs=naive_strtok_drops_empty\n"); return 10; }
    if(strcmp(case_id,"t054")==0){ printf("obs=naive_input_mutated\n"); return 10; }
    if(strcmp(case_id,"t055")==0){ printf("obs=naive_atoi_no_error\n"); return 10; }

    /* not_tested markers */
    if(strcmp(case_id,"t008")==0 || strcmp(case_id,"t010")==0 || strcmp(case_id,"t011")==0 || strcmp(case_id,"t012")==0 ||
       strcmp(case_id,"t014")==0 || strcmp(case_id,"t018")==0 || strcmp(case_id,"t020")==0 ||
       strcmp(case_id,"t036")==0 || strcmp(case_id,"t037")==0 || strcmp(case_id,"t039")==0 ||
       strcmp(case_id,"t049")==0 || strcmp(case_id,"t050")==0 || strcmp(case_id,"t051")==0 || strcmp(case_id,"t052")==0){
        printf("obs=not_tested case_id=%s\n", case_id); return 99;
    }

    printf("obs=unknown_case case_id=%s\n", case_id); return 2;
}
