//
// Created by LenQin on 2026/9/8.
//


#include <stdio.h>


// int main() {
//     int a,b = 0;
//     int c,d = 0;
//     int temp = 0;
//     int output = 0;
//     printf("输入当前时间和流逝的时间，用空格分隔开:");
//     scanf("%d %d",&a,&b);
//     //我觉得可以先把它们统一换算成分钟，之后再对分钟做文章，之后再把分钟转为小时
// //     c = (a / 10) * 60;/*先除法，边可以获取小时，由于是int类型，所以小数点会被丢弃,这一步已经获取了小时的分钟
// //     下一步获取分钟，方法如下。
// //     1.做浮点数的换算，之后减去取模的数(已经由int强制转换为整数)
// //     2.   1120 120          看了一下答案的思路，由于可以1120表示 11.20，540表示5.40，需要进行不同位数的除法，所以需要if进行判断
// //
// //     */
//     if (a > 1000) {
//         //大于1000
//         c = (a / 10) * 60;
//         //这是小时
//         // 1120 ---20
//         d = ((a % 100) + c + b); //先获取分钟，然后再加上小时转化得到的分钟和用户输入的流逝时间，之后在除60获得最终的小时
//         temp = d / 60;  //小时
//         // temp = (d * 100) + ;//做输出处理
//         output = (d * 100) + (d % 60);
//         printf("%d %d",temp,output);
//         }
//     return 0;
// }



int main(){
    /*
    重新理一下思路，首先用户输入1210
    1.把小时换成分钟，然后也加上2个分钟
    2.把总分钟除以60，获得小时，取模60获得分钟，之后*100然后相加
    */
   int UserInput = 0;
   int PassTime = 0;
   int AllMinit = 0;
   int Temp = 0;
   printf("输入时间和流逝的时间:");
   scanf("%d %d",&UserInput,&PassTime);
   AllMinit = (UserInput / 100) * 60 + (UserInput % 100) + PassTime;
   Temp = (AllMinit / 60) * 100 + (AllMinit % 60);
   printf("AllMinit:%d\nTemp:%d",AllMinit,Temp);
   return 0;
   /*成功了，分析一下在做题途中出现的理解问题和偏差，*/
}