#include <stdio.h>

int main() {

    // 1. Declare variables
    char name[20];
    double price;
    int quantity;

    int records = 0;
    double revenue = 0;

    FILE *fp;

    // 2. Input product information
    printf("Product name: ");
    scanf("%19s", name);

    printf("Product price: ");
    scanf("%lf", &price);

    printf("Quantity: ");
    scanf("%d", &quantity);


    // 3. Open file in Append mode
    fp = fopen("./sales.txt", "a");

    // TODO: Check whether file opened successfully


    // 4. Write product information
    // TODO: Use fprintf()


    // 5. Close file
    // TODO: Use fclose()


    // 6. Reopen file in Read mode
    fp = fopen("sales.txt", "r");

    // TODO: Check whether file opened successfully


    // 7. Read all records
    printf("\n========== SALES REPORT ==========\n");

    while (/* TODO: Read until end of file */) {

        // Calculate current product amount
        double amount = price * quantity;

        // TODO: Print current product information

        // TODO: Update records

        // TODO: Update revenue
    }


    // 8. Close file
    // TODO: Use fclose()


    // 9. Print summary
    printf("----------------------------------\n");

    // TODO: Print total records

    // TODO: Print total revenue

    printf("==================================\n");

    return 0;
}