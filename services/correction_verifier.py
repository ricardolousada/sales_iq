
from agents import Runner

from services.correction_models import (
    AuditResult,
    VerificationResult
)


async def verify_corrections(
    verifier_agent,
    audit: AuditResult,
    revised_report: str
) -> VerificationResult:

    correction_register = audit.model_dump_json(indent=2)

    prompt = f"""
    You are an independent SalesIQ Correction Verifier.

    Your responsibility is to determine whether the Researcher
    correctly addressed the findings identified by the Auditor.

    You must assess the actual meaning of the revised report.
    Do not rely on keyword matching.

    ORIGINAL AUDITOR CORRECTION REGISTER:
    {correction_register}

    REVISED RESEARCH REPORT:
    {revised_report}

    For every correction in the original register:

    1. Identify the correction using its original ID.
    2. Examine the original claim and Auditor finding.
    3. Check whether the recommended correction was implemented.
    4. Look for supporting evidence in the revised report.
    5. Determine whether the correction is fully, partially or
       not addressed.

    Use these statuses:

    Addressed:
    The revised report adequately resolves the finding.

    Partially Addressed:
    The revised report resolves some, but not all, aspects.

    Not Addressed:
    The revised report does not adequately resolve the finding.

    Unable to Verify:
    There is insufficient information to determine whether
    the finding was resolved.

    IMPORTANT RULES:

    - Verify every correction ID.
    - Never invent supporting evidence.
    - Do not assume a correction was addressed merely because
      the revised report mentions the same subject.
    - Do not treat an unsupported assertion as verified.
    - Preserve the original correction IDs.
    - Do not omit any correction.
    - Explain the reasoning behind every status.

    Return a structured verification result.
    """

    result = await Runner.run(verifier_agent, prompt)

    return result.final_output
