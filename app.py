import asyncio
import re
import tempfile
from pathlib import Path

import streamlit as st

from sales_iq import execute_sales_iq
from services.report_generator import generate_pdf

from services.portfolio_manager import (
    register_company,
    get_all_companies,
    get_company_documents,
    ingest_company_document,
    delete_company_document
)


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="SalesIQ | AI Sales Intelligence",
    page_icon="📊",
    layout="wide"
)


# ==================================================
# 2. SESSION STATE INITIALISATION
# ==================================================

if "sales_iq_results" not in st.session_state:
    st.session_state.sales_iq_results = None

if "company_name" not in st.session_state:
    st.session_state.company_name = ""


# ==================================================
# 3. HELPER FUNCTIONS
# ==================================================

def format_audit_for_display(audit) -> str:

    audit_markdown = "# Independent Research Audit\n\n"
    audit_markdown += f"## Audit Summary\n\n{audit.summary}\n\n"
    audit_markdown += "## Correction Register\n\n"

    if not audit.corrections:
        return audit_markdown + "No corrections identified."

    for correction in audit.corrections:

        audit_markdown += (
            f"### {correction.id} — {correction.priority}\n\n"
        )

        audit_markdown += f"**Category:** {correction.category}\n\n"

        audit_markdown += (
            f"**Original claim:** {correction.original_claim}\n\n"
        )

        audit_markdown += (
            f"**Auditor finding:** {correction.auditor_finding}\n\n"
        )

        audit_markdown += (
            f"**Recommended correction:** "
            f"{correction.recommended_correction}\n\n"
        )

        audit_markdown += f"**Status:** {correction.status}\n\n"
        audit_markdown += "**Evidence:**\n\n"

        for evidence in correction.evidence:
            audit_markdown += f"- {evidence}\n"

        audit_markdown += "\n---\n\n"

    return audit_markdown


def format_verification_for_display(verification) -> str:

    markdown = "# Correction Verification Report\n\n"

    markdown += (
        f"## Verification Summary\n\n"
        f"{verification.summary}\n\n"
    )

    for item in verification.verifications:

        markdown += (
            f"### {item.correction_id} — {item.status}\n\n"
        )

        markdown += f"**Explanation:** {item.explanation}\n\n"
        markdown += "**Supporting evidence:**\n\n"

        if item.supporting_evidence:

            for evidence in item.supporting_evidence:
                markdown += f"- {evidence}\n"

        else:

            markdown += "- No supporting evidence provided.\n"

        markdown += "\n---\n\n"

    return markdown


def extract_stakeholders_section(report: str) -> str:
    """
    Extract the Stakeholders section from the initial report.
    """

    heading_pattern = (
        r"(?im)^##\s+(?:\d+[\.\)]\s*)?Stakeholders\s*$"
    )

    match = re.search(heading_pattern, report)

    if not match:
        return ""

    start = match.start()

    next_heading = re.search(
        r"(?m)^##\s+",
        report[match.end():]
    )

    if next_heading:

        end = match.end() + next_heading.start()

        return report[start:end].strip()

    return report[start:].strip()


# ==================================================
# 4. PORTFOLIO MANAGEMENT PAGE
# ==================================================

def portfolio_management_page():

    st.title("📁 Portfolio Management")

    st.write(
        """
        Manage your service portfolio companies and their documents.

        Upload PDF, DOCX and TXT documents to build your
        portfolio knowledge base in ChromaDB.
        """
    )

    st.divider()

    # --------------------------------------------------
    # 4.1 REGISTER PORTFOLIO OWNER
    # --------------------------------------------------

    st.subheader("Register Portfolio Owner")

    with st.form("register_company_form"):

        company_name = st.text_input(
            "Company name",
            placeholder="e.g. IT-4-ALL"
        )

        register_button = st.form_submit_button(
            "Register Company",
            use_container_width=True
        )

        if register_button:

            if not company_name.strip():

                st.warning("Please enter a company name.")

            else:

                try:

                    company = register_company(
                        company_name.strip()
                    )

                    st.success(
                        f"{company['company_name']} registered successfully."
                    )

                    st.rerun()

                except Exception as e:

                    st.error(
                        f"Error registering company: {e}"
                    )

    st.divider()

    # --------------------------------------------------
    # 4.2 SELECT PORTFOLIO OWNER
    # --------------------------------------------------

    st.subheader("Manage Existing Portfolios")

    try:

        companies = get_all_companies()

    except Exception as e:

        st.error(f"Could not load portfolio companies: {e}")
        return

    if not companies:

        st.info(
            "No portfolio companies registered yet. "
            "Register a company to get started."
        )

        return

    company_options = {
        company["company_name"]: company["company_id"]
        for company in companies
    }

    selected_company_name = st.selectbox(
        "Select portfolio owner",
        options=list(company_options.keys())
    )

    selected_company_id = company_options[
        selected_company_name
    ]

    st.caption(
        f"Portfolio Company ID: {selected_company_id}"
    )

    st.divider()

    # --------------------------------------------------
    # 4.3 UPLOAD PORTFOLIO DOCUMENTS
    # --------------------------------------------------

    st.subheader("Upload Portfolio Documents")

    st.write(
        "You can upload one or multiple documents belonging "
        "to the selected portfolio owner."
    )

    uploaded_files = st.file_uploader(
        "Select portfolio documents",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True,
        key=f"portfolio_upload_{selected_company_id}"
    )

    if st.button(
        "Upload and Process Documents",
        type="primary",
        use_container_width=True,
        disabled=not uploaded_files
    ):

        successful_uploads = 0

        for uploaded_file in uploaded_files:

            try:

                # Use a temporary directory.
                # Preserve the original filename for metadata.

                with tempfile.TemporaryDirectory() as temp_dir:

                    temp_path = (
                        Path(temp_dir) / uploaded_file.name
                    )

                    temp_path.write_bytes(
                        uploaded_file.getvalue()
                    )

                    with st.spinner(
                        f"Processing {uploaded_file.name}..."
                    ):

                        result = ingest_company_document(
                            company_id=selected_company_id,
                            file_path=str(temp_path)
                        )

                    st.success(
                        f"{uploaded_file.name} processed successfully. "
                        f"{result['total_chunks']} chunks generated."
                    )

                    successful_uploads += 1

            except Exception as e:

                st.error(
                    f"Error processing {uploaded_file.name}: {e}"
                )

        if successful_uploads:

            st.success(
                f"{successful_uploads} document(s) successfully processed."
            )

            st.rerun()

    st.divider()

    # --------------------------------------------------
    # 4.4 DISPLAY REGISTERED DOCUMENTS
    # --------------------------------------------------

    st.subheader("Registered Portfolio Documents")

    try:

        documents = get_company_documents(
            selected_company_id
        )

    except Exception as e:

        st.error(f"Could not retrieve documents: {e}")
        return

    if not documents:

        st.info(
            "No documents uploaded for this portfolio owner yet."
        )

    else:

        st.metric(
            "Total Documents",
            len(documents)
        )

        for document in documents:

            with st.expander(
                f"📄 {document['source_file']}"
            ):

                st.write(
                    f"**Document ID:** {document['document_id']}"
                )

                st.write(
                    f"**Chunks:** {document['total_chunks']}"
                )

                st.write(
                    f"**Ingestion date:** "
                    f"{document['ingestion_date']}"
                )

                st.write(
                    f"**Status:** {document['status']}"
                )

                delete_button = st.button(
                    "Delete Document",
                    key=f"delete_{document['document_id']}",
                    type="secondary"
                )

                if delete_button:

                    try:

                        deleted = delete_company_document(
                            company_id=selected_company_id,
                            document_id=document["document_id"]
                        )

                        if deleted:

                            st.success("Document deleted successfully.")

                            st.rerun()

                        else:

                            st.warning(
                                "Document could not be found."
                            )

                    except Exception as e:

                        st.error(
                            f"Error deleting document: {e}"
                        )


# ==================================================
# 5. COMPANY RESEARCH PAGE
# ==================================================

def company_research_page():

    # --------------------------------------------------
    # 5.1 HEADER
    # --------------------------------------------------

    st.title("📊 SalesIQ")

    st.subheader("Company Intelligence")

    st.write(
        """
        AI-powered company research, opportunity identification
        and sales intelligence.

        Research companies, validate business opportunities and
        discover how your service portfolio can address their needs.
        """
    )

    st.divider()

    # --------------------------------------------------
    # 5.2 COMPANY SEARCH
    # --------------------------------------------------

    st.subheader("Start a new company analysis")

    company_input = st.text_input(
        "Company name",
        placeholder="e.g. Galp",
        key="company_input"
    )

    # Select the portfolio owner used for this research
    try:
        portfolio_companies = get_all_companies()
    except Exception as e:
        st.error(f"Could not load portfolio owners: {e}")
        portfolio_companies = []

    if portfolio_companies:
        selected_portfolio = st.selectbox(
            "Select Service Portfolio Owner",
            options=portfolio_companies,
            format_func=lambda company: company["company_name"],
            key="research_portfolio_owner"
        )
        selected_portfolio_id = selected_portfolio["company_id"]
        st.caption(
            f"Using the portfolio belonging to "
            f"{selected_portfolio['company_name']} "
            f"({selected_portfolio_id})."
        )
    else:
        selected_portfolio_id = None
        st.warning(
            "No portfolio owners are registered. Please register a "
            "company and upload its service portfolio documents in "
            "Portfolio Management before running research."
        )

    generate_button = st.button(
        "Generate Intelligence Report",
        type="primary",
        use_container_width=True,
        disabled=not portfolio_companies
    )

    # --------------------------------------------------
    # 5.3 EXECUTE SALESIQ
    # --------------------------------------------------

    if generate_button:

        if not company_input.strip():

            st.warning("Please enter a company name.")

        else:

            try:

                with st.spinner(
                    f"SalesIQ is analysing {company_input}... "
                    "This may take several minutes."
                ):

                    results = asyncio.run(
                        execute_sales_iq(
                            company_name=company_input.strip(),
                            portfolio_company_id=selected_portfolio_id
                        )
                    )

                    st.session_state.sales_iq_results = results

                    st.session_state.company_name = (
                        company_input.strip()
                    )

                st.success(
                    f"Analysis of {company_input} completed successfully!"
                )

            except Exception as e:

                st.error(
                    f"Error generating report: {e}"
                )

    # --------------------------------------------------
    # 5.4 DISPLAY REPORTS
    # --------------------------------------------------

    if st.session_state.sales_iq_results:

        results = st.session_state.sales_iq_results

        company = st.session_state.company_name

        safe_company = re.sub(
            r"[^a-zA-Z0-9_-]+",
            "_",
            company
        )

        audit = results["first_audit"]

        verification = results["verification_result"]

        audit_markdown = format_audit_for_display(audit)

        verification_markdown = format_verification_for_display(
            verification
        )

        stakeholders_markdown = extract_stakeholders_section(
            results["initial_report"]
        )

        st.divider()

        st.header(
            f"Intelligence Report: {company}"
        )

        st.caption(
            "Research, stakeholder intelligence, independent audit, "
            "revised report and correction verification."
        )

        # --------------------------------------------------
        # FIVE REPORT TABS
        # --------------------------------------------------

        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "🔍 Research Report",
            "👥 Stakeholders",
            "🛡️ Auditor Review",
            "📄 Revised Report",
            "✅ Correction Verification"
        ])

        # ==============================================
        # TAB 1 - INITIAL RESEARCH REPORT
        # ==============================================

        with tab1:

            st.subheader("Initial Company Research")

            st.markdown(
                results["initial_report"]
            )

            st.divider()

            research_pdf = generate_pdf(
                results["initial_report"],
                f"{company} - Initial Research Report"
            )

            st.download_button(
                label="⬇️ Download Research Report (PDF)",
                data=research_pdf,
                file_name=f"{safe_company}_research_report.pdf",
                mime="application/pdf",
                key="download_research",
                use_container_width=True
            )

        # ==============================================
        # TAB 2 - STAKEHOLDERS
        # ==============================================

        with tab2:

            st.subheader("Stakeholder Intelligence")

            if stakeholders_markdown:

                st.markdown(stakeholders_markdown)

            else:

                st.warning(
                    "No dedicated Stakeholders section was found "
                    "in the initial report."
                )

                st.info(
                    "Check that the SalesIQ Researcher instructions "
                    "include the Stakeholder Intelligence section."
                )

        # ==============================================
        # TAB 3 - AUDITOR REVIEW
        # ==============================================

        with tab3:

            st.subheader("Independent Research Audit")

            st.markdown(
                f"### Audit Summary\n\n{audit.summary}"
            )

            st.divider()

            total_corrections = len(audit.corrections)

            high_priority = sum(
                1 for c in audit.corrections
                if c.priority in ["Critical", "High"]
            )

            col1, col2 = st.columns(2)

            col1.metric(
                "Total Corrections",
                total_corrections
            )

            col2.metric(
                "Critical / High Priority",
                high_priority
            )

            st.divider()

            st.markdown("### Correction Register")

            if not audit.corrections:

                st.success("No corrections identified.")

            else:

                for correction in audit.corrections:

                    with st.expander(
                        f"{correction.id} | {correction.priority} | "
                        f"{correction.category}"
                    ):

                        st.markdown(
                            f"**Original claim:** "
                            f"{correction.original_claim}"
                        )

                        st.markdown(
                            f"**Auditor finding:** "
                            f"{correction.auditor_finding}"
                        )

                        st.markdown(
                            f"**Recommended correction:** "
                            f"{correction.recommended_correction}"
                        )

                        st.markdown(
                            f"**Status:** {correction.status}"
                        )

                        st.markdown("**Evidence:**")

                        for evidence in correction.evidence:

                            st.markdown(
                                f"- {evidence}"
                            )

            st.divider()

            audit_pdf = generate_pdf(
                audit_markdown,
                f"{company} - Auditor Review"
            )

            st.download_button(
                label="⬇️ Download Auditor Review (PDF)",
                data=audit_pdf,
                file_name=f"{safe_company}_auditor_review.pdf",
                mime="application/pdf",
                key="download_audit",
                use_container_width=True
            )

        # ==============================================
        # TAB 4 - REVISED REPORT
        # ==============================================

        with tab4:

            st.subheader(
                "Final Revised Company Intelligence Report"
            )

            st.markdown(
                results["revised_report"]
            )

            st.divider()

            revised_pdf = generate_pdf(
                results["revised_report"],
                f"{company} - Revised Intelligence Report"
            )

            st.download_button(
                label="⬇️ Download Revised Report (PDF)",
                data=revised_pdf,
                file_name=f"{safe_company}_revised_report.pdf",
                mime="application/pdf",
                key="download_revised",
                use_container_width=True
            )

        # ==============================================
        # TAB 5 - CORRECTION VERIFICATION
        # ==============================================

        with tab5:

            st.subheader(
                "Independent Correction Verification"
            )

            st.markdown(
                verification.summary
            )

            st.divider()

            verification_items = verification.verifications

            addressed = sum(
                1 for item in verification_items
                if item.status == "Addressed"
            )

            partially_addressed = sum(
                1 for item in verification_items
                if item.status == "Partially Addressed"
            )

            not_addressed = sum(
                1 for item in verification_items
                if item.status == "Not Addressed"
            )

            unable_to_verify = sum(
                1 for item in verification_items
                if item.status == "Unable to Verify"
            )

            col1, col2, col3, col4 = st.columns(4)

            col1.metric("Addressed", addressed)

            col2.metric(
                "Partially Addressed",
                partially_addressed
            )

            col3.metric(
                "Not Addressed",
                not_addressed
            )

            col4.metric(
                "Unable to Verify",
                unable_to_verify
            )

            st.divider()

            st.markdown("### Verification Register")

            if not verification_items:

                st.warning(
                    "No verification results were returned."
                )

            else:

                for item in verification_items:

                    with st.expander(
                        f"{item.correction_id} | {item.status}"
                    ):

                        st.markdown(
                            f"**Verification explanation:** "
                            f"{item.explanation}"
                        )

                        st.markdown(
                            "**Supporting evidence:**"
                        )

                        if item.supporting_evidence:

                            for evidence in item.supporting_evidence:

                                st.markdown(
                                    f"- {evidence}"
                                )

                        else:

                            st.info(
                                "No supporting evidence provided."
                            )

            # Check for missing and unexpected correction IDs

            original_ids = {
                correction.id
                for correction in audit.corrections
            }

            verified_ids = {
                item.correction_id
                for item in verification_items
            }

            missing_ids = original_ids - verified_ids

            unexpected_ids = verified_ids - original_ids

            if missing_ids:

                st.warning(
                    "The verifier did not return results for: "
                    + ", ".join(sorted(missing_ids))
                )

            if unexpected_ids:

                st.warning(
                    "The verifier returned unknown correction IDs: "
                    + ", ".join(sorted(unexpected_ids))
                )

            if not missing_ids and not unexpected_ids:

                st.success(
                    "All Auditor correction IDs have a corresponding "
                    "verification result."
                )

            st.divider()

            verification_pdf = generate_pdf(
                verification_markdown,
                f"{company} - Correction Verification"
            )

            st.download_button(
                label="⬇️ Download Verification Report (PDF)",
                data=verification_pdf,
                file_name=f"{safe_company}_verification_report.pdf",
                mime="application/pdf",
                key="download_verification",
                use_container_width=True
            )


# ==================================================
# 6. APPLICATION NAVIGATION
# ==================================================

st.sidebar.title("📊 SalesIQ")

st.sidebar.caption(
    "AI-Powered Sales Intelligence"
)

selected_page = st.sidebar.radio(
    "Navigation",
    [
        "Company Research",
        "Portfolio Management"
    ]
)

st.sidebar.divider()

st.sidebar.caption(
    "SalesIQ | Internal Use"
)


# ==================================================
# 7. PAGE ROUTING
# ==================================================

if selected_page == "Portfolio Management":

    portfolio_management_page()

else:

    company_research_page()


# ==================================================
# 8. FOOTER
# ==================================================

st.divider()

st.caption(
    "SalesIQ | AI-Powered Sales Intelligence | Internal Use"
)


