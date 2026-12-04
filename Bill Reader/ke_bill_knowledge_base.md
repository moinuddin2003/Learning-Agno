# K-Electric Bill Guide: Knowledge Base

**Scope:** K-Electric residential-bill terminology and general explanations.

**Purpose:** Explain bill fields without mixing generic guidance with a customer's actual bill values.

---

## Mandatory Answer Rules

1. The user's `normalized_bill.md` is the only source for customer-specific values.

2. Customer-specific values include:
   - Account number
   - Consumer number
   - Meter number
   - Invoice number
   - Address
   - Issue date
   - Due date
   - Meter readings
   - Units consumed
   - Amounts
   - Rates
   - Taxes
   - LPS amounts
   - LPS periods
   - Payment history
   - Tariff
   - Customer type
   - Bill status

3. Never use this guide to answer an exact customer-specific amount, date, reading, rate, account number, or payable amount.

4. Never use an example, sample bill, calculation example, or another customer's values as the user's bill value.

5. If the requested exact value is not present in `normalized_bill.md`, say:

   "Yeh value provided bill data mein available nahin hai."

6. Do not invent, estimate, recalculate, round, or alter printed bill values.

7. For printed payable amounts, report the amount exactly as printed in `normalized_bill.md`.

8. If the user asks a general definition, explain it from this guide. If the user asks about their own bill, use `normalized_bill.md`.

9. If the issue cannot be resolved from the provided bill data, advise the customer to contact KE at 118.

---

# Part A: General Bill Sections

## A1. Customer Information

This section may contain customer name, premises address, account number, consumer number, contract number, tariff, sanctioned load, connected load, and customer type.

For exact customer information, always use the normalized bill.

## A2. Amount Due

Amount Due is the amount shown as payable on the bill.

Always report the exact printed amount from the normalized bill. Do not calculate a replacement amount.

## A3. Current Month Charges

Current month charges represent charges for the current billing period.

For the exact amount, use the field printed in the normalized bill, such as:

- `Electricity Charges for Current Month`
- `Current Bill Amount`

## A4. Previous Dues

Previous Dues represent balance carried from earlier bills.

If the bill shows a negative value, report the printed value exactly. Do not assume how KE will adjust that balance.

## A5. Due Date

Due Date is the last payment date printed on the customer's bill before the applicable late-payment period.

For the customer's exact deadline, always read `Due Date` from the normalized bill.

## A6. Meter Reading and Usage

The bill may contain:

- Previous Reading
- Current Reading
- Units Consumed
- Reading Date
- Number of Months
- MDI
- Bill Charge Mode

Units consumed can be explained as:

```text
Units Consumed = Current Reading - Previous Reading
```

Only perform this calculation if both readings are present in the normalized bill and the user asks for the calculation.

## A7. Bill Charge Mode

Bill Charge Mode describes the billing mode printed on the bill.

Do not expand an abbreviation unless that meaning is explicitly available in the provided bill data or this guide.

## A8. Charges, Taxes, and Duties

A bill may contain charges such as:

- Fixed Charges
- Variable Charges
- Uniform Quarterly Adjustment
- Fuel Charge Adjustment
- Additional Surcharge
- Electricity Duty
- Sales Tax
- MUCT
- Other taxes or duties

Always use the exact units, rates, and amounts printed in the normalized bill. Do not apply old, assumed, or example rates.

---

# Part B: Payment and Late Payment Surcharge

## B1. Amount Payable Within Due Date

This is the amount printed for payment on or before the Due Date.

Use `Amount Payable Within Due Date` from the normalized bill exactly as printed.

## B2. Late Payment Surcharge

A bill may show separate payable amounts for payment after the due date.

The normalized bill may include:

- Late Payment Surcharge (5%)
- Amount Payable with 5% LPS
- 5% LPS Period
- Late Payment Surcharge (10%)
- Amount Payable with 10% LPS
- 10% LPS After Date

For all of these, use the exact values and dates from the normalized bill.

## B3. Payment Question Answer Format

When a user asks:

> "Bill kab tak bhar sakta hun?"

Answer in this order:

1. State the exact Due Date from the normalized bill.
2. State the amount payable within the due date, if available.
3. State the 5% LPS period and payable amount, if available.
4. State the 10% LPS rule/amount only if it is printed in the normalized bill.

Do not use a date or amount from this guide.

---

# Part C: Payment History

Payment History may show:

- Billing month
- Billed amount
- Payment date
- Payment amount

Always quote the exact row or rows from the normalized bill.

Do not claim that a bill is paid unless the normalized bill explicitly shows a paid status or payment record.

---

# Part D: Common Questions

## D1. Why Is My Bill High?

Check the normalized bill for:

1. Units consumed
2. Current versus previous meter reading
3. Number of billing months
4. Bill Charge Mode
5. Adjustments
6. FCA
7. Taxes and duties
8. Previous dues
9. Late Payment Surcharge

If the bill does not contain enough information to explain the increase, say that the exact reason is not available in the provided bill data.

## D2. What Is FCA?

FCA means Fuel Charge Adjustment.

If an FCA line is printed on the bill, report its exact description, units, rate, and amount from the normalized bill.

## D3. What Is MUCT?

MUCT is a charge line that may appear in the taxes and duties section.

For the customer's exact MUCT amount, use the normalized bill.

## D4. How Can I Contact KE?

If the issue cannot be answered from the provided bill data, advise the customer to contact KE at 118.

---

# Part E: Data Limitations

1. Do not infer a missing contract number, dispatch ID, security deposit, tariff meaning, or customer-category meaning.

2. Do not assume that a rate, slab, surcharge, or tax applies if it is not printed in the normalized bill.

3. Do not use example values from any guide as customer values.

4. This guide is for general explanation. The normalized bill is the source of truth for the user's own bill.