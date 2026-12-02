# Mastercard Customer Demo

A small Java 17 sample application for managing customer profiles and their Mastercard card references. This is a local demo only: it does not connect to Mastercard, process payments, or store full card numbers or CVVs.

## Features

- Register customers and look them up by customer ID
- Store customer contact details and communication preferences
- Associate safe card references containing only a network label and last four digits
- Validate required fields and prevent duplicate customer IDs

## Run

```bash
mvn test
mvn package
java -cp target/classes com.example.mastercard.customers.DemoApp
```

The demo uses in-memory data and resets when the process exits. Do not use real customer or payment-card data.
