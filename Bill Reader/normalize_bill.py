# normalize_bill.py
from pathlib import Path
from typing import Optional
from agno.models.groq import Groq

from agno.agent import Agent
from pydantic import BaseModel, Field
from dotenv import load_dotenv
import os

load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

# ============================================================
# 1. BILL SCHEMA
# ============================================================


class BillLineItem(BaseModel):
    description: str
    units: Optional[str] = None
    rate: Optional[str] = None
    amount: Optional[str] = None


class PaymentHistoryItem(BaseModel):
    billing_month: Optional[str] = None
    billed_amount: Optional[str] = None
    payment_date: Optional[str] = None
    payment_amount: Optional[str] = None


class BillHeader(BaseModel):
    customer_name: Optional[str] = None
    premises_address: Optional[str] = None

    consumer_no: Optional[str] = None
    account_no: Optional[str] = None
    contract_no: Optional[str] = None
    invoice_no: Optional[str] = None
    meter_no: Optional[str] = None

    issue_date: Optional[str] = None
    tariff: Optional[str] = None
    customer_type: Optional[str] = None

    sanctioned_load: Optional[str] = None
    connected_load: Optional[str] = None

    reading_date: Optional[str] = None
    installation_date: Optional[str] = None
    bill_charge_mode: Optional[str] = None


class MeterReading(BaseModel):
    previous_reading: Optional[str] = None
    current_reading: Optional[str] = None
    units_kwh: Optional[str] = None
    mdi_kw: Optional[str] = None
    number_of_months: Optional[str] = None


class PayableAmounts(BaseModel):
    electricity_charges_current_month: Optional[str] = None
    opening_balance: Optional[str] = None
    payments_adjustment: Optional[str] = None
    previous_dues: Optional[str] = None
    remaining_dues: Optional[str] = None
    current_bill_amount: Optional[str] = None

    due_date: Optional[str] = None
    amount_payable_within_due_date: Optional[str] = None

    late_payment_surcharge_5_percent: Optional[str] = None
    amount_payable_with_5_percent_lps: Optional[str] = None
    five_percent_lps_period: Optional[str] = None

    late_payment_surcharge_10_percent: Optional[str] = None
    amount_payable_with_10_percent_lps: Optional[str] = None
    ten_percent_lps_after_date: Optional[str] = None


class ElectricityBill(BaseModel):
    header: BillHeader = Field(default_factory=BillHeader)
    meter_reading: MeterReading = Field(default_factory=MeterReading)
    payable_amounts: PayableAmounts = Field(default_factory=PayableAmounts)

    electricity_charges: list[BillLineItem] = Field(default_factory=list)
    taxes_and_duties: list[BillLineItem] = Field(default_factory=list)
    payment_history: list[PaymentHistoryItem] = Field(default_factory=list)

    notices: list[str] = Field(default_factory=list)
    extraction_notes: list[str] = Field(default_factory=list)


# ============================================================
# 2. READ DOCLING MARKDOWN FILE
# ============================================================

input_file = Path("ke_bill_docling.md")

if not input_file.exists():
    raise FileNotFoundError(
        "ke_bill_docling.md nahi mili.\nPehle ye command run karein:\npy agent.py"
    )

raw_bill_text = input_file.read_text(encoding="utf-8")


# ============================================================
# 3. AGENT: MARKDOWN -> STRUCTURED BILL JSON
# ============================================================

bill_normalizer = Agent(
    model=Groq(id="openai/gpt-oss-120b", api_key=os.getenv("GROQ_API_KEY")),
    output_schema=ElectricityBill,
    instructions=[
        "You extract structured information from a K-Electric electricity bill.",
        "Use only values explicitly present in the bill text.",
        "Never invent, calculate, correct, or guess a value.",
        "If a value is unavailable or unclear, return null.",
        "Keep account number, invoice number, contract number, consumer number, and meter number as strings.",
        "Keep all monetary values as strings exactly as printed.",
        "Do not merge separate charge rows.",
        "Put tariff charges in electricity_charges.",
        "Put Electricity Duty, Sales Tax, MUCT, and similar tax rows in taxes_and_duties.",
        "Put historical months such as 09/26, 08/26, 07/26 in payment_history.",
        "Put FCA notices and other announcements in notices.",
        "If text is duplicated or ambiguous, mention it in extraction_notes.",
    ],
)

prompt = f"""
Extract the following K-Electric bill into the required schema.

Rules:
- Current Bill Amount and Amount Payable within Due Date are different fields.
- Keep 5% LPS and 10% LPS amounts separate.
- Keep due date separate from issue date.
- Keep previous reading, current reading, and consumed units separate.
- Bill Calculation table rows must be extracted individually.
- "Electricity Charges" total belongs in electricity_charges.
- "Taxes and Duties" total belongs in taxes_and_duties.
- Do not add values not visible in the source.

SOURCE BILL MARKDOWN:

{raw_bill_text}
"""

response = bill_normalizer.run(prompt)

if not isinstance(response.content, ElectricityBill):
    raise RuntimeError(
        "Structured bill extraction fail ho gayi.\n\n"
        f"Agent response:\n{response.content}"
    )

bill = response.content


# ============================================================
# 4. SAVE STRUCTURED JSON
# ============================================================

json_output = Path("normalized_bill.json")

json_output.write_text(
    bill.model_dump_json(indent=2),
    encoding="utf-8",
)


# ============================================================
# 5. CREATE CLEAN MARKDOWN FOR FUTURE RAG EMBEDDINGS
# ============================================================


def show(value: Optional[str]) -> str:
    return value if value else "Not available"


def build_charge_table(items: list[BillLineItem]) -> str:
    if not items:
        return "_No information found._"

    rows = [
        "| Description | Units | Rate | Amount |",
        "|---|---:|---:|---:|",
    ]

    for item in items:
        rows.append(
            f"| {show(item.description)} "
            f"| {show(item.units)} "
            f"| {show(item.rate)} "
            f"| {show(item.amount)} |"
        )

    return "\n".join(rows)


def build_history_table(items: list[PaymentHistoryItem]) -> str:
    if not items:
        return "_No payment-history information found._"

    rows = [
        "| Billing Month | Billed Amount | Payment Date | Payment Amount |",
        "|---|---:|---|---:|",
    ]

    for item in items:
        rows.append(
            f"| {show(item.billing_month)} "
            f"| {show(item.billed_amount)} "
            f"| {show(item.payment_date)} "
            f"| {show(item.payment_amount)} |"
        )

    return "\n".join(rows)


notices = "\n".join(f"- {item}" for item in bill.notices)
if not notices:
    notices = "_No notices found._"

notes = "\n".join(f"- {item}" for item in bill.extraction_notes)
if not notes:
    notes = "_No extraction notes._"


clean_markdown = f"""\
# K-Electric Electricity Bill

## Bill Identity

- Customer Name: {show(bill.header.customer_name)}
- Premises Address: {show(bill.header.premises_address)}
- Consumer Number: {show(bill.header.consumer_no)}
- Account Number: {show(bill.header.account_no)}
- Contract Number: {show(bill.header.contract_no)}
- Invoice Number: {show(bill.header.invoice_no)}
- Meter Number: {show(bill.header.meter_no)}
- Issue Date: {show(bill.header.issue_date)}

## Connection Details

- Tariff: {show(bill.header.tariff)}
- Customer Type: {show(bill.header.customer_type)}
- Sanctioned Load: {show(bill.header.sanctioned_load)}
- Connected Load: {show(bill.header.connected_load)}
- Installation Date: {show(bill.header.installation_date)}
- Bill Charge Mode: {show(bill.header.bill_charge_mode)}

## Meter Reading and Usage

- Previous Reading: {show(bill.meter_reading.previous_reading)}
- Current Reading: {show(bill.meter_reading.current_reading)}
- Units Consumed (kWh): {show(bill.meter_reading.units_kwh)}
- MDI (kW): {show(bill.meter_reading.mdi_kw)}
- Reading Date: {show(bill.header.reading_date)}
- Number of Months: {show(bill.meter_reading.number_of_months)}

## Payable Amounts

- Electricity Charges for Current Month: {show(bill.payable_amounts.electricity_charges_current_month)}
- Opening Balance: {show(bill.payable_amounts.opening_balance)}
- Payments / Adjustment: {show(bill.payable_amounts.payments_adjustment)}
- Previous Dues: {show(bill.payable_amounts.previous_dues)}
- Remaining Dues: {show(bill.payable_amounts.remaining_dues)}
- Current Bill Amount: {show(bill.payable_amounts.current_bill_amount)}
- Amount Payable Within Due Date: {show(bill.payable_amounts.amount_payable_within_due_date)}
- Due Date: {show(bill.payable_amounts.due_date)}
- Late Payment Surcharge (5%): {show(bill.payable_amounts.late_payment_surcharge_5_percent)}
- Amount Payable with 5% LPS: {show(bill.payable_amounts.amount_payable_with_5_percent_lps)}
- 5% LPS Period: {show(bill.payable_amounts.five_percent_lps_period)}
- Late Payment Surcharge (10%): {show(bill.payable_amounts.late_payment_surcharge_10_percent)}
- Amount Payable with 10% LPS: {show(bill.payable_amounts.amount_payable_with_10_percent_lps)}
- 10% LPS After Date: {show(bill.payable_amounts.ten_percent_lps_after_date)}

## Electricity Charges

{build_charge_table(bill.electricity_charges)}

## Taxes and Duties

{build_charge_table(bill.taxes_and_duties)}

## Payment History

{build_history_table(bill.payment_history)}

## Notices

{notices}

## Extraction Notes

{notes}
"""

markdown_output = Path("normalized_bill.md")
markdown_output.write_text(clean_markdown, encoding="utf-8")

print("\nNormalization complete.")
print(f"Created: {json_output}")
print(f"Created: {markdown_output}")
