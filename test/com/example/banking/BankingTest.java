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

    
