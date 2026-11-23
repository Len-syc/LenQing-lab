#include <stdio.h>





// int main(){
//     /*输入 正数  输出 倒数
//     1.先对数字进行判断，是否为正数
//     2.对数字进行位数的计算，可使用除法，然后int类型去整，当最后为0的时候，计数的count就是多少位数
//     3.根据位数，进行处理，我们注意到，当对一个数进行%10的时候，就会获得最后一位数，
//     而对一个数/10，120/10 = 12 % 10 = 2，
    
//     */
//    int number;
//    int count = 0;
//    printf("Input the number:");
//    scanf("%d",&number);
//    do
//    {
//     number /= 10;
//     count ++;
//    } while (number != 0);
//    printf("Index:%d",count);
//    return 0;
   
// }



int main()
{
    int number;
    int result = 0;
    int digit;
    int count = 0;

    scanf("%d", &number);
    int temp = number;
    // while (number != 0)
    // {
    //     digit = number % 10;//120 % 10 = 0
    //     result = result * 10 + digit; // = 
    //     number = number / 10;
    // }
    do
   {
    temp /= 10;
    count ++;
   } while (temp != 0);
    for (;count > 0; count--){
        digit = number % 10;//120 % 10 = 0
        result = result * 10 + digit; // = 
        number = number / 10;
    }

    printf("%d", result);

    return 0;
}
/*完成了，简单说一下，这部分的主要核心还是 / 和 % ，同时加上循环的部分，不得不说，int去整和%是真的好用，%10可以获得个位数，100的话可以获得2位数，之后再使用 / 然后去整，就可以得到120 -> 12 - > 2 */