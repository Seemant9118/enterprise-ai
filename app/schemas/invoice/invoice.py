from pydantic import BaseModel, Field


class InvoiceExtractionRequest(BaseModel):
    invoice_text: str = Field(
        min_length=1,
        max_length=20000,
    )


class InvoiceExtraction(BaseModel):
    invoice_number: str | None
    vendor_name: str | None
    invoice_date: str | None
    total_amount: float | None
    currency: str | None

    missing_fields: list[str] = Field(
        description="Fields missing from the invoice"
    )