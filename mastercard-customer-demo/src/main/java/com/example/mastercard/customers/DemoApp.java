package com.example.mastercard.customers;

public class DemoApp {
    public static void main(String[] args) {
        CustomerDirectory directory = new CustomerDirectory();

        Customer customer = directory.register(
                new Customer("C-1001", "Jordan Lee", "jordan@example.test", true));
        customer.addCard(new Customer.CardReference("Mastercard", "4242"));

        System.out.println("Customer: " + customer.getFullName());
        System.out.println("Email: " + customer.getEmail());
        System.out.println("Marketing opt-in: " + customer.isMarketingOptIn());
        customer.getCards().forEach(card -> System.out.println("Card: " + card));
    }
}
