package com.example.banking;

import java.math.BigDecimal;
import java.util.Scanner;

public class Main {
    private static final Scanner scanner = new Scanner(System.in);

    public static void main(String[] args) {
        Bank bank = new Bank();
        bank.createAccount("1001", "Alice Johnson", "Savings", new BigDecimal("1000.00"));
        bank.createAccount("1002", "Bob Smith", "Checking", new BigDecimal("500.00"));

        boolean running = true;
        while (running) {
            printMenu();
            String choice = scanner.nextLine().trim();

            try {
                switch (choice) {
                    case "1":
                        listAccounts(bank);
                        break;
                    case "2":
                        deposit(bank);
                        break;
                    case "3":
                        withdraw(bank);
                        break;
                    case "4":
                        transfer(bank);
                        break;
                    case "5":
                        running = false;
                        System.out.println("Thank you for using the Banking Application.");
                        break;
                    default:
                        System.out.println("Invalid option. Please try again.");
                }
            } catch (Exception e) {
                System.out.println("Error: " + e.getMessage());
            }
        }
    }

    private static void printMenu() {
        System.out.println("\n=== Banking Application ===");
        System.out.println("1. View accounts");
        System.out.println("2. Deposit");
        System.out.println("3. Withdraw");
        System.out.println("4. Transfer");
        System.out.println("5. Exit");
        System.out.print("Choose an option: ");
    }

    private static void listAccounts(Bank bank) {
        bank.getAccounts().forEach(System.out::println);
    }

    private static void deposit(Bank bank) {
        System.out.print("Account number: ");
        String number = scanner.nextLine().trim();
        System.out.print("Amount: ");
        BigDecimal amount = new BigDecimal(scanner.nextLine().trim());
        bank.getAccount(number).deposit(amount);
        System.out.println("Deposit successful.");
    }

    private static void withdraw(Bank bank) throws InsufficientFundsException {
        System.out.print("Account number: ");
        String number = scanner.nextLine().trim();
        System.out.print("Amount: ");
        BigDecimal amount = new BigDecimal(scanner.nextLine().trim());
        bank.getAccount(number).withdraw(amount);
        System.out.println("Withdrawal successful.");
    }

    private static void transfer(Bank bank) throws InsufficientFundsException {
        System.out.print("From account number: ");
        String from = scanner.nextLine().trim();
        System.out.print("To account number: ");
        String to = scanner.nextLine().trim();
        System.out.print("Amount: ");
        BigDecimal amount = new BigDecimal(scanner.nextLine().trim());
        bank.transfer(from, to, amount);
        System.out.println("Transfer successful.");
    }
}
