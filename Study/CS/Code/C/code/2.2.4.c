#include "stdio.h"








// int main() {
//     //尝试让user自定义const,思路入下，先定义一个temp,下一步让user输入，之后定义const，然后赋值
//     int temp = 0;
//     scanf("%d", &temp);
//     const int NUMBER = temp;
//     printf("%d", NUMBER);
//     return 0;
// }

int main() {
    //尝试 赋值
    int a =20;
    int b =10;
    int c = 0;
    c += b;
    //为什么不能 int c += b?,而是需要先定义，1.回想一下定义，在定义了int c 之后，再未对他进行赋值之前，它是有一个随机的内存地址，而在我们进行定义之后，它才有了确定的值
    //因此才能对其进行+=
}