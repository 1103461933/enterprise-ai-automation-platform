from datetime import date
from decimal import Decimal
from typing import List, Optional, Literal
from pydantic import BaseModel, Field, field_validator


class LineItem(BaseModel):
    description: str = Field(..., min_length=1, max_length=1000)
    quantity: Decimal = Field(...)
    unit_price: Decimal = Field(...)
    total: Decimal = Field(...)

    @field_validator("quantity", "unit_price", "total", mode="before")
    @classmethod
    def convert_to_decimal(cls, v: any) -> Decimal:
        if isinstance(v, (int, float)):
            return Decimal(str(v))
        return Decimal(v)

    @field_validator("total")
    @classmethod
    def validate_total(cls, v: Decimal, info) -> Decimal:
        if "quantity" in info.data and "unit_price" in info.data:
            expected = info.data["quantity"] * info.data["unit_price"]
            if abs(v - expected) > Decimal("0.01"):
                raise ValueError(
                    f"total {v} does not match quantity*unit_price {expected}"
                )
        return v


class InvoiceExtraction(BaseModel):
    document_type: Literal["invoice", "credit_note"] = Field(default="invoice")
    invoice_number: str = Field(..., min_length=1, max_length=100)
    supplier: str = Field(..., min_length=1, max_length=500)
    supplier_id: Optional[str] = Field(None, max_length=100)
    invoice_date: date = Field(...)
    due_date: date = Field(...)
    currency: str = Field(default="USD", max_length=3)
    line_items: List[LineItem] = Field(default_factory=list, min_length=1)
    subtotal: Decimal = Field(...)
    tax: Decimal = Field(...)
    total: Decimal = Field(...)
    purchase_order_ref: Optional[str] = Field(None, max_length=100)

    @field_validator("subtotal", "tax", "total", mode="before")
    @classmethod
    def convert_decimal(cls, v: any) -> Decimal:
        if isinstance(v, (int, float)):
            return Decimal(str(v))
        return Decimal(v)

    @field_validator("invoice_date")
    @classmethod
    def validate_invoice_date(cls, v: date) -> date:
        if v > date.today():
            raise ValueError("invoice_date cannot be in the future")
        return v

    @field_validator("due_date")
    @classmethod
    def validate_due_date(cls, v: date, info) -> date:
        if "invoice_date" in info.data:
            if v < info.data["invoice_date"]:
                raise ValueError("due_date must be >= invoice_date")
        return v

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, v: str) -> str:
        if not v or len(v) != 3:
            raise ValueError("currency must be 3-letter code (e.g., USD, EUR, GBP)")
        return v.upper()

    @field_validator("line_items")
    @classmethod
    def validate_line_items_per_type(cls, v: List[LineItem], info) -> List[LineItem]:
        document_type = info.data.get("document_type", "invoice")
        if document_type == "invoice":
            for item in v:
                if item.quantity <= 0:
                    raise ValueError("Invoice line items must have positive quantity")
                if item.unit_price < 0:
                    raise ValueError("Invoice line items must have non-negative unit_price")
                if item.total < 0:
                    raise ValueError("Invoice line items must have non-negative total")
        return v

    @field_validator("subtotal")
    @classmethod
    def validate_subtotal(cls, v: Decimal, info) -> Decimal:
        if "line_items" in info.data:
            calculated = sum(item.total for item in info.data["line_items"])
            if abs(v - calculated) > Decimal("0.01"):
                raise ValueError(f"subtotal {v} does not match sum of line_items {calculated}")
        return v

    @field_validator("total")
    @classmethod
    def validate_total(cls, v: Decimal, info) -> Decimal:
        if "subtotal" in info.data and "tax" in info.data:
            expected = info.data["subtotal"] + info.data["tax"]
            if abs(v - expected) > Decimal("0.01"):
                raise ValueError(f"total {v} does not match subtotal+tax {expected}")
        return v

    @field_validator("subtotal", "tax", "total", mode="before")
    @classmethod
    def validate_amounts_per_type(cls, v: Decimal, info) -> Decimal:
        document_type = info.data.get("document_type", "invoice")
        if document_type == "invoice":
            if isinstance(v, (int, float, str, Decimal)):
                val = Decimal(str(v)) if not isinstance(v, Decimal) else v
                if val < 0:
                    raise ValueError(f"Invoice amounts must be non-negative; got {val}")
        return v
