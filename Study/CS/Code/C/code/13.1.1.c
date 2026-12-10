// 假设你正在开发一个简单的商品销售系统。

// 要求：
// 1. 用户输入商品名称。
// 2. 用户输入商品价格。
// 3. 用户输入销售数量。
// 4. 计算总金额。
// 5. 按照指定格式输出销售报表。



// 参考程序框架：
#include <stdio.h>

int main() {

    char name[20];
    double price;
    int quantity;

    printf("input the name:");
    scanf("%19s", name);

    printf("input the single price:");
    scanf("%lf", &price);

    printf("input the quantity:");
    scanf("%d", &quantity);

    double total = price * quantity;

    // 在这里完成格式化输出
    // 最终输出效果：
    // ========== 销售报表 ==========
    // 商品名称：Apple
    // 商品单价：    12.50
    // 销售数量：0005
    // ------------------------------
    // 销售总额：    62.50

    // ==============================
    printf("========== shop list ==========\n");
    printf("item name:%s\n",name);
    printf("item price:%8.2f\n",price);
    printf("item quantity:%04d\n",quantity);
    printf("------------------------------\n");
    printf("Total:%8.2f",total);


    return 0;
}