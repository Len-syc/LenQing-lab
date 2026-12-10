#include <stdio.h>
int main(void)
{
    int ac[] = {10, 20, 3, 4};
    int *p = ac;
    printf("p        = %p\n", (void *)p);
    printf("p+1      = %p\n", (void *)(p + 1));   // 地址 +4
    printf("*p+1     = %d\n", *p + 1);            // 11
    printf("*(p+1)   = %d\n", *(p + 1));          // 20
    printf("p[1]     = %d\n", p[1]);              // 20，p[1] 就是 *(p+1) 的简写
    //那指针相减呢？
    int *q = &ac[0];
    printf("*q = %d\n",*q);
    int *q1 = &ac[2];
    printf("*q1 = %d\n",*q1);
    
    printf("q1 - q = %d",q1-q);
    return 0;
}