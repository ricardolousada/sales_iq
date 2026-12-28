
import asyncio

from agents import Runner

from agent import (
    sales_agent,
    auditor_agent,
    correction_verifier_agent
)

from services.correction_models import (
    AuditResult,
    VerificationResult
)

from services.correction_verifier import verify_corrections


# --------------------------------------------------
# 1. INITIAL COMPANY RESEARCH
# --------------------------------------------------

async def run_sales_iq(
    company_name: str,
    portfolio_company_id: str
) -> str:

    context = {
        "portfolio_company_id": portfolio_company_id
    }

    prompt = f"""
    Research the following company: {company_name}

    The service portfolio to use belongs to portfolio owner ID:
    {portfolio_company_id}

    Your objective is to identify potential business opportunities
    that match this selected service portfolio.

    Research the company's strategy, technology initiatives,
    business challenges and recent developments.

    Provide evidence and sources for your findings.

    When using search_service_portfolio, do not provide or guess
    a portfolio owner ID. The tool obtains the selected portfolio
    owner from the execution context automatically.
    """

    result = await Runner.run(
        sales_agent,
        prompt,
        context=context,
        max_turns=15
    )

    return result.final_output


# --------------------------------------------------
# 2. INDEPENDENT AUDIT
# --------------------------------------------------

async def audit_report(
    report: str,
    portfolio_company_id: str
) -> AuditResult:

    context = {
        "portfolio_company_id": portfolio_company_id
    }

    prompt = f"""
    Review the following company intelligence report.

    The service portfolio to use belongs to portfolio owner ID:
    {portfolio_company_id}

    When using search_service_portfolio, the selected portfolio
    owner is supplied automatically through the execution context.
    Do not guess or substitute another portfolio owner.

    Validate factual claims, source credibility, publication dates,
    unsupported assumptions and contradictions.

    Identify all corrections required.

    For each finding, provide:

    - A unique correction ID (C01, C02, etc.)
    - Priority (Critical, High, Medium or Low)
    - Category
    - Original claim
    - Auditor finding
    - Recommended correction
    - Supporting evidence

    Set every correction status to Pending.

    Provide a concise overall audit summary.

    Original report:
    {report}
    """

    result = await Runner.run(
        auditor_agent,
        prompt,
        context=context
    )

    return result.final_output


# --------------------------------------------------
# 3. REVISE REPORT USING AUDITOR FINDINGS
# --------------------------------------------------

async def revise_report(
    report: str,
    audit: AuditResult,
    portfolio_company_id: str
) -> str:

    context = {
        "portfolio_company_id": portfolio_company_id
    }

    correction_register = audit.model_dump_json(indent=2)

    prompt = f"""
    You are SalesIQ Researcher.

    The service portfolio to use belongs to portfolio owner ID:
    {portfolio_company_id}

    When using search_service_portfolio, the selected portfolio
    owner is supplied automatically through the execution context.
    Do not guess or substitute another portfolio owner.

    You previously generated a company intelligence report.
    An independent Research Auditor has reviewed your report.

    Your task is to revise the original report using the
    Auditor's findings and correction register.

    ORIGINAL REPORT:
    {report}

    AUDITOR SUMMARY:
    {audit.summary}

    STRUCTURED CORRECTION REGISTER:
    {correction_register}

    Instructions:

    1. Review every correction in the register.
    2. Address all Critical and High priority findings.
    3. Correct inaccurate or unsupported statements.
    4. Remove claims that cannot be substantiated.
    5. Preserve useful findings that remain supported.
    6. Distinguish verified facts from hypotheses.
    7. Preserve source URLs and add new sources where appropriate.
    8. Do not invent facts or sources.
    9. Do not ignore a finding because it is difficult to verify.
    10. If a finding cannot be resolved, retain it as an explicit
        limitation or uncertainty.
    11. Do not introduce new claims without supporting evidence.
    12. Check that the revised report reflects the Auditor's
        corrections.

    Produce a complete revised company intelligence report.
    """

    result = await Runner.run(
        sales_agent,
        prompt,
        context=context
    )

    return result.final_output


# --------------------------------------------------
# 4. VERIFY CORRECTIONS
# --------------------------------------------------

async def verify_final_report(
    audit: AuditResult,
    revised_report: str
) -> VerificationResult:

    verification_result = await verify_corrections(
        verifier_agent=correction_verifier_agent,
        audit=audit,
        revised_report=revised_report
    )

    return verification_result


# --------------------------------------------------
# 5. COMPLETE SALESIQ WORKFLOW
# --------------------------------------------------

async def execute_sales_iq(
    company_name: str,
    portfolio_company_id: str
) -> dict:

    if not company_name or not company_name.strip():
        raise ValueError("A prospect company name is required.")

    if not portfolio_company_id or not portfolio_company_id.strip():
        raise ValueError("A portfolio owner must be selected.")

    # Step 1: Initial research
    initial_report = await run_sales_iq(
        company_name=company_name.strip(),
        portfolio_company_id=portfolio_company_id
    )

    # Step 2: Independent audit
    first_audit = await audit_report(
        report=initial_report,
        portfolio_company_id=portfolio_company_id
    )

    # Step 3: Researcher revises the report
    revised_report = await revise_report(
        report=initial_report,
        audit=first_audit,
        portfolio_company_id=portfolio_company_id
    )

    # Step 4: Independent correction verification
    verification_result = await verify_final_report(
        audit=first_audit,
        revised_report=revised_report
    )

    return {
        "initial_report": initial_report,
        "first_audit": first_audit,
        "revised_report": revised_report,
        "verification_result": verification_result
    }


# --------------------------------------------------
# 6. DIRECT EXECUTION / TESTING
# --------------------------------------------------

if __name__ == "__main__":

    result = asyncio.run(
        execute_sales_iq(
            company_name="Galp",
            portfolio_company_id="it_4_all"
        )
    )

    print("\n===== INITIAL REPORT =====\n")
    print(result["initial_report"])

    print("\n===== AUDITOR REPORT =====\n")
    print(result["first_audit"].model_dump_json(indent=2))

    print("\n===== REVISED REPORT =====\n")
    print(result["revised_report"])

    print("\n===== CORRECTION VERIFICATION =====\n")
    print(
        result["verification_result"].model_dump_json(indent=2)
    )
