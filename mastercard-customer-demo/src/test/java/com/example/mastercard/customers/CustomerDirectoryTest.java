package com.example.mastercard.customers;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

class CustomerDirectoryTest {
    @Test
    void registersAndFindsCustomerWithCardReference() {
        CustomerDirectory directory = new CustomerDirectory();
        Customer customer = directory.register(
                new Customer("C-1001", "Jordan Lee", "jordan@example.test", false));
        customer.addCard(new Customer.CardReference("Mastercard", "4242"));

        assertSame(customer, directory.findById("C-1001"));
        assertEquals("Mastercard ending in 4242", customer.getCards().get(0).toString());
    }

    @Test
    void rejectsDuplicateCustomerIds() {
        CustomerDirectory directory = new CustomerDirectory();
        directory.register(new Customer("C-1001", "Jordan Lee", "jordan@example.test", false));

        assertThrows(IllegalArgumentException.class, () -> directory.register(
                new Customer("C-1001", "Another Person", "another@example.test", true)));
    }

    @Test
    void rejectsInvalidCardLastFour() {
        assertThrows(IllegalArgumentException.class,
                () -> new Customer.CardReference("Mastercard", "12x4"));
    }

    @Test
    void cardListCannotBeModifiedExternally() {
        Customer customer = new Customer("C-1001", "Jordan Lee", "jordan@example.test", false);

        assertThrows(UnsupportedOperationException.class,
                () -> customer.getCards().add(new Customer.CardReference("Mastercard", "4242")));
    }
}
