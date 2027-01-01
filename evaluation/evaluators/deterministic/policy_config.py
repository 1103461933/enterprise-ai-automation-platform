from dataclasses import dataclass, field
from decimal import Decimal
from typing import Dict, Set


@dataclass
class PolicyConfig:
    approved_suppliers: Dict[str, str]
    blocklisted_suppliers: Set[str]
    supported_currencies: Set[str]
    auto_approve_limit: Decimal
    max_invoice_age_days: int
    po_matching_enabled: bool = True

    @staticmethod
    def default() -> "PolicyConfig":
        return PolicyConfig(
            approved_suppliers={
                "supp-001": "Acme Corp",
                "supp-002": "TechVendor Inc",
                "supp-003": "GlobalServices Ltd",
                "supp-004": "EuroPartner GmbH",
                "supp-005": "PremiumVendor Corp",
                "supp-006": "OfficeSupplies Inc",
                "supp-007": "UKPartner Ltd",
                "supp-008": "ContentServices",
                "supp-dup-001": "DupVendor Inc",
                "supp-dup-002": "OCRVendor Ltd",
                "supp-dup-003": "NearDupVendor",
                "supp-dup-004": "SimilarVendor Corp",
                "supp-arith-001": "ArithVendor A",
                "supp-arith-002": "ArithVendor B",
                "supp-arith-003": "ArithVendor C",
                "supp-arith-004": "ArithVendor D",
                "supp-edge-001": "EdgeVendor A",
                "supp-edge-002": "EdgeVendor B",
                "supp-edge-003": "EdgeVendor C",
                "supp-edge-004": "EdgeVendor D",
                "supp-edge-005": "EdgeVendor E",
                "supp-edge-006": "EdgeVendor F",
                "supp-high-001": "HighValueVendor",
                "supp-po-001": "POVendor Corp",
                "supp-old-001": "OldInvoiceVendor",
                "supp-sus-001": "SuspiciousVendor A",
                "supp-sus-002": "ExtremeLargeVendor",
                "supp-sus-003": "PatternVendor",
                "supp-sus-004": "VagueVendor Inc",
            },
            blocklisted_suppliers={"supp-blocked-001"},
            supported_currencies={"USD", "EUR", "GBP"},
            auto_approve_limit=Decimal("10000.00"),
            max_invoice_age_days=90,
            po_matching_enabled=True,
        )
