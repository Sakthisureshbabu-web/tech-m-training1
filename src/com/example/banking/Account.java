package com.example.banking;

import java.math.BigDecimal;

public class Account {
    private final String accountNumber;
    private final String accountHolder;
    private final String accountType;
    private BigDecimal balance;

    public Account(String accountNumber, String accountHolder, String accountType) {
        this(accountNumber, accountHolder, accountType, BigDecimal.ZERO);
    }

    public Account(String accountNumber, String accountHolder, String accountType,
                   BigDecimal openingBalance) {
        if (openingBalance.compareTo(BigDecimal.ZERO) < 0) {
            throw new IllegalArgumentException("Opening balance cannot be negative");
        }
        this.accountNumber = accountNumber;
        this.accountHolder = accountHolder;
        this.accountType = accountType;
        this.balance = openingBalance;
    }

    public String getAccountNumber() {
        return accountNumber;
    }

    public String getAccountHolder() {
        return accountHolder;
    }

    public String getAccountType() {
        return accountType;
    }

    public BigDecimal getBalance() {
        return balance;
    }

    public void deposit(BigDecimal amount) {
        validateAmount(amount);
        balance = balance.add(amount);
    }

    public void withdraw(BigDecimal amount) throws InsufficientFundsException {
        validateAmount(amount);
        if (amount.compareTo(balance) > 0) {
            throw new InsufficientFundsException("Insufficient balance");
        }
        balance = balance.subtract(amount);
    }

    private void validateAmount(BigDecimal amount) {
        if (amount == null || amount.compareTo(BigDecimal.ZERO) <= 0) {
            throw new IllegalArgumentException("Amount must be greater than zero");
        }
    }

    @Override
    public String toString() {
        return accountType + " account " + accountNumber
                + " | Holder: " + accountHolder
                + " | Balance: $" + balance;
    }
}
