package com.example.mastercard.customers;

import java.util.Collection;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Map;

/** In-memory customer directory for the sample application. */
public class CustomerDirectory {
    private final Map<String, Customer> customers = new LinkedHashMap<>();

    public Customer register(Customer customer) {
        if (customer == null) {
            throw new IllegalArgumentException("Customer is required");
        }
        if (customers.putIfAbsent(customer.getCustomerId(), customer) != null) {
            throw new IllegalArgumentException("Customer ID already exists: " + customer.getCustomerId());
        }
        return customer;
    }

    public Customer findById(String customerId) {
        Customer customer = customers.get(customerId);
        if (customer == null) {
            throw new IllegalArgumentException("Customer not found: " + customerId);
        }
        return customer;
    }

    public Collection<Customer> getAll() {
        return Collections.unmodifiableCollection(customers.values());
    }
}
