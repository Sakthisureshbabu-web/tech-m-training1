package com.example.banking;

import org.junit.jupiter.api.Test;
import java.math.BigDecimal;

import static org.junit.jupiter.api.Assertions.*;

class BankingTest {
    @Test
    void depositAndWithdraw() throws InsufficientFundsException {
        Account account = new Account("1001", "Alice", "Savings", new BigDecimal("100.00"));

        account.deposit(new BigDecimal("50.00"));
        account.withdraw(new BigDecimal("25.00"));

        assertEquals(new BigDecimal("125.00"), account.getBalance());
    }

    @Test
    void transferUpdatesBothAccounts() throws InsufficientFundsException {
        Bank bank = new Bank();
        Account from = bank.createAccount("1001", "Alice", "Savings", new BigDecimal("100.00"));
        Account to = bank.createAccount("1002", "Bob", "Checking", new BigDecimal("50.00"));

        bank.transfer("1001", "1002", new BigDecimal("30.00"));

        assertEquals(new BigDecimal("70.00"), from.getBalance());
        assertEquals(new BigDecimal("80.00"), to.getBalance());
    }

    @Test
    void withdrawalCannotExceedBalance() {
        Account account = new Account("1001", "Alice", "Savings", new BigDecimal("20.00"));

        assertThrows(InsufficientFundsException.class,
                () -> account.withdraw(new BigDecimal("30.00")));
        assertEquals(new BigDecimal("20.00"), account.getBalance());
    }
}
