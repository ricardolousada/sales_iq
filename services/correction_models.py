from pydantic import BaseModel, Field
from typing import Literal


class Correction(BaseModel):
    id: str
    priority: Literal["Critical", "High", "Medium", "Low"]
    category: str
    original_claim: str
    auditor_finding: str
    recommended_correction: str
    evidence: list[str] = Field(default_factory=list)

    status: Literal[
        "Pending",
        "Addressed",
        "Partially Addressed",
        "Not Addressed",
        "Unable to Verify"
    ] = "Pending"


class AuditResult(BaseModel):
    summary: str
    corrections: list[Correction] = Field(default_factory=list)


class CorrectionVerification(BaseModel):
    correction_id: str

    status: Literal[
        "Addressed",
        "Partially Addressed",
        "Not Addressed",
        "Unable to Verify"
    ]

    explanation: str
    supporting_evidence: list[str] = Field(default_factory=list)


class VerificationResult(BaseModel):
    summary: str
    verifications: list[CorrectionVerification] = Field(
        default_factory=list
    )
