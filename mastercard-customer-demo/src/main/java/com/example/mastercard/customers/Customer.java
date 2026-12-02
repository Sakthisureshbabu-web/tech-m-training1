package com.example.mastercard.customers;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Objects;

/** Customer profile with non-sensitive references to payment cards. */
public class Customer {
    private final String customerId;
    private final String fullName;
    private final String email;
    private boolean marketingOptIn;
    private final List<CardReference> cards = new ArrayList<>();

    public Customer(String customerId, String fullName, String email, boolean marketingOptIn) {
        this.customerId = requireText(customerId, "Customer ID");
        this.fullName = requireText(fullName, "Full name");
        this.email = requireText(email, "Email");
        this.marketingOptIn = marketingOptIn;
    }

    public String getCustomerId() { return customerId; }
    public String getFullName() { return fullName; }
    public String getEmail() { return email; }
    public boolean isMarketingOptIn() { return marketingOptIn; }
    public void setMarketingOptIn(boolean marketingOptIn) { this.marketingOptIn = marketingOptIn; }

    public List<CardReference> getCards() {
        return Collections.unmodifiableList(cards);
    }

    public void addCard(CardReference card) {
        cards.add(Objects.requireNonNull(card, "Card reference is required"));
    }

    private static String requireText(String value, String field) {
        if (value == null || value.isBlank()) {
            throw new IllegalArgumentException(field + " is required");
        }
        return value.trim();
    }

    /** Safe card metadata only. Never put a PAN or CVV in this object. */
    public record CardReference(String network, String lastFour) {
        public CardReference {
            if (network == null || network.isBlank()) {
                throw new IllegalArgumentException("Network is required");
            }
            if (lastFour == null || !lastFour.matches("\\d{4}")) {
                throw new IllegalArgumentException("Last four must contain exactly four digits");
            }
            network = network.trim();
        }

        @Override
        public String toString() {
            return network + " ending in " + lastFour;
        }
    }
}
