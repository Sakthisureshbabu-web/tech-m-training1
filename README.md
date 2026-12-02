# Banking Application

A simple Java console application demonstrating basic banking operations.

## Features

- Create savings and checking accounts
- Deposit funds
- Withdraw funds with balance and overdraft validation
- Transfer funds between accounts
- View account details

## Run

```bash
javac -d out src/com/example/banking/*.java
java -cp out com.example.banking.Main
```

Run tests (requires JUnit 5):

```bash
mvn test
```

## Project structure

```text
src/
├── com/example/banking/
│   ├── Account.java
│   ├── Bank.java
│   ├── Main.java
│   └── InsufficientFundsException.java
test/
└── com/example/banking/
    └── BankingTest.java
pom.xml
```
