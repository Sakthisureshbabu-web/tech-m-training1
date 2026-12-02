package com.example.banking;

import java.math.BigDecimal;
import java.util.Collection;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Map;

public class Bank {
    private final Map<String, Account> accounts = new LinkedHashMap<>();

    public Account createAccount(String accountNumber, String accountHolder,
                                 String accountType, BigDecimal openingBalance) {
        if (accounts.containsKey(accountNumber)) {
            throw new IllegalArgumentException("Account number already exists");
        }
        Account account = new Account(accountNumber, accountHolder, accountType, openingBalance);
        accounts.put(accountNumber, account);
        return account;
    }

    public Account getAccount(String accountNumber) {
        Account account = accounts.get(accountNumber);
        if (account == null) {
            throw new IllegalArgumentException("Account not found: " + accountNumber);
        }
        return account;
    }

    public Collection<Account> getAccounts() {
        return Collections.unmodifiableCollection(accounts.values());
    }

    public void transfer(String fromAccountNumber, String toAccountNumber, BigDecimal amount)
            throws InsufficientFundsException {
        Account from = getAccount(fromAccountNumber);
        Account to = getAccount(toAccountNumber);
        from.withdraw(amount);
        to.deposit(amount);
    }
}
