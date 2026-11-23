#include <stdio.h>



int main(){
    int ac[] = {1,20,3,4,5,6,7,};
    int *p = ac;
    printf("*p + 1 = %p\n",*p+1);
    printf("*p + 1 = %d\n",*p+1);
    // printf("*(p + 1) = %d\n",*(p+1));
    // printf("&ac[1] = %p\n",&ac[1]);
    // printf("*p + 1 = %p\n",p+1);
    // printf("*p + 1 = %d",*(p + 1));
    return 0;
}