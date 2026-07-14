#!/usr/bin/env python3
"""Seed FirmIQ with 5 sample Indian legal documents.

Generates synthetic PDFs using fpdf2 and ingests them via the API.
Run: python scripts/seed_documents.py
"""

import os
import sys
import time
import platform
from pathlib import Path

try:
    from fpdf import FPDF
except ImportError:
    print("Installing fpdf2...")
    os.system(f"{sys.executable} -m pip install fpdf2")
    from fpdf import FPDF

try:
    import httpx
except ImportError:
    print("Installing httpx...")
    os.system(f"{sys.executable} -m pip install httpx")
    import httpx

try:
    from bs4 import BeautifulSoup
except ImportError:
    print("Installing beautifulsoup4...")
    os.system(f"{sys.executable} -m pip install beautifulsoup4")
    from bs4 import BeautifulSoup


API_URL = os.getenv("API_URL", "http://localhost:8000")
OUTPUT_DIR = Path(__file__).parent / "seed_pdfs"


# --- Document Content ---

DOCUMENTS = {
    "Sharma_Associates_Service_Agreement_2023.pdf": {
        "title": "SERVICE AGREEMENT",
        "content": [
            ("PARTIES AND RECITALS", """
SERVICE AGREEMENT

This Service Agreement ("Agreement") is made and entered into as of the 15th day of January, 2023.

BETWEEN:

Sharma & Associates LLP, a limited liability partnership registered under the Limited Liability Partnership Act, 2008, having its registered office at 45 Connaught Place, New Delhi - 110001 (hereinafter referred to as the "Service Provider" or "Party of the First Part")

AND

TechVista Solutions Pvt. Ltd., a company incorporated under the Companies Act, 2013, having its registered office at 12th Floor, Cyber Hub, Gurugram, Haryana - 122002 (hereinafter referred to as the "Client" or "Party of the Second Part")

WHEREAS the Client desires to engage the Service Provider to provide legal advisory services, and the Service Provider agrees to provide such services on the terms and conditions set forth herein.

NOW, THEREFORE, in consideration of the mutual covenants and agreements hereinafter set forth, the parties agree as follows:
"""),
            ("SCOPE OF SERVICES", """
1. SCOPE OF SERVICES

1.1 The Service Provider shall provide the following legal advisory services:
    (a) Corporate governance and compliance advisory
    (b) Contract drafting, review, and negotiation
    (c) Regulatory compliance review (SEBI, RBI, and other regulatory bodies)
    (d) Intellectual property advisory
    (e) Employment law compliance

1.2 The services shall be provided by qualified legal professionals holding valid Bar Council enrollment.

1.3 The Service Provider shall assign a dedicated relationship partner for all matters under this Agreement.
"""),
            ("FEES AND PAYMENT", """
2. FEES AND PAYMENT TERMS

2.1 The Client shall pay the Service Provider a monthly retainer fee of INR 5,00,000 (Rupees Five Lakhs Only) plus applicable GST.

2.2 For matters requiring more than 100 hours per month, additional fees shall be charged at INR 15,000 per hour.

2.3 Payment shall be due within 30 days of receipt of invoice.

2.4 Late payments shall attract interest at the rate of 18% per annum.

2.5 All expenses incurred in connection with the services (travel, filing fees, etc.) shall be reimbursed at actual cost plus 10% administrative overhead.
"""),
            ("TERMINATION", """
3. TERMINATION

3.1 Either party may terminate this Agreement by providing 90 days' written notice to the other party.

3.2 The Service Provider may terminate this Agreement immediately if:
    (a) The Client fails to make payment within 60 days of the due date
    (b) The Client breaches any material term of this Agreement
    (c) A conflict of interest arises that cannot be resolved

3.3 The Client may terminate this Agreement immediately if:
    (a) The Service Provider fails to meet service quality standards
    (b) A material breach of confidentiality obligations occurs
    (c) The Service Provider becomes insolvent or bankrupt

3.4 Upon termination:
    (a) All outstanding fees and expenses shall become immediately due and payable
    (b) The Service Provider shall return all Client documents and materials within 30 days
    (c) Confidentiality obligations shall survive for a period of 5 years after termination

3.5 Penalty for early termination without cause: The terminating party shall pay an amount equal to 3 months' retainer fees as liquidated damages.
"""),
            ("CONFIDENTIALITY AND LIABILITY", """
4. CONFIDENTIALITY

4.1 Each party agrees to maintain strict confidentiality of all information received from the other party.

4.2 Confidential information includes but is not limited to business strategies, financial data, client lists, trade secrets, and proprietary methodologies.

4.3 This obligation shall not apply to information that:
    (a) Is or becomes publicly available through no fault of the receiving party
    (b) Was known to the receiving party prior to disclosure
    (c) Is required to be disclosed by law, regulation, or court order

5. LIMITATION OF LIABILITY

5.1 The Service Provider's total liability under this Agreement shall not exceed the total fees paid in the 12 months preceding the claim.

5.2 Neither party shall be liable for indirect, consequential, or punitive damages.

5.3 The limitation of liability shall not apply to breaches of confidentiality obligations.

6. GOVERNING LAW AND DISPUTE RESOLUTION

6.1 This Agreement shall be governed by and construed in accordance with the laws of India.

6.2 Any disputes shall be resolved through arbitration in New Delhi under the Arbitration and Conciliation Act, 1996.
"""),
        ],
    },
    "Delhi_HC_Judgment_Writ_2024.pdf": {
        "title": "IN THE HIGH COURT OF DELHI AT NEW DELHI",
        "content": [
            ("CASE DETAILS", """
IN THE HIGH COURT OF DELHI AT NEW DELHI

W.P.(C) No. 4521/2024

Date of Decision: 15th March, 2024

CORAM:
HON'BLE MR. JUSTICE RAJIV SHARMA
HON'BLE MR. JUSTICE PRIYA VERMA

IN THE MATTER OF:

Petitioner: Rajesh Kumar Agarwal
Through: Mr. Sanjay Kapoor, Senior Advocate with Mr. Aman Singh, Advocate

VERSUS

Respondent: Union of India through Ministry of Finance & Ors.
Through: Mr. Vikram Sahni, Standing Counsel for UOI

JUDGMENT

RAJIV SHARMA, J.

1. The petitioner has filed this writ petition under Article 226 of the Constitution of India challenging the order dated 10th January, 2024 passed by the Commissioner of Income Tax (Appeals), whereby the petitioner's appeal against the assessment order under Section 143(3) of the Income Tax Act, 1961 was dismissed.
"""),
            ("FACTS AND BACKGROUND", """
FACTS OF THE CASE:

2. The petitioner is a resident Indian citizen engaged in the business of pharmaceutical distribution since 2005. The petitioner filed his return of income for the Assessment Year 2021-22 declaring total income of INR 45,00,000.

3. The Assessing Officer, upon scrutiny assessment, made additions to the income to the tune of INR 2,50,00,000 on account of:
    (a) Unexplained cash credits under Section 68 - INR 1,50,00,000
    (b) Disallowance under Section 14A - INR 50,00,000
    (c) Disallowance of business expenditure under Section 37 - INR 50,00,000

4. The petitioner contends that the additions were made without proper appreciation of the documentary evidence submitted during the assessment proceedings.

5. The petitioner further contends that the CIT(A) failed to consider the submissions made during the appellate proceedings and passed a non-speaking order.
"""),
            ("ARGUMENTS AND ANALYSIS", """
SUBMISSIONS OF THE PETITIONER:

6. Mr. Sanjay Kapoor, learned Senior Advocate for the petitioner, submitted that:
    (a) The cash credits were duly explained with bank statements, confirmations from creditors, and ITR filings of the creditors
    (b) The disallowance under Section 14A was computed without applying Rule 8D correctly
    (c) The business expenditure was genuine and supported by proper documentation

SUBMISSIONS OF THE RESPONDENT:

7. Mr. Vikram Sahni, learned Standing Counsel for the respondent, submitted that:
    (a) The petitioner failed to prove the creditworthiness of the creditors
    (b) The Section 14A disallowance was correctly computed
    (c) The writ petition is premature as the statutory remedy of appeal before ITAT is available

ANALYSIS AND FINDINGS:

8. We have heard the learned counsel for both parties and perused the record carefully.

9. On the issue of unexplained cash credits, we find that the petitioner had submitted the following evidence:
    (a) Bank statements showing the source of funds
    (b) Confirmation letters from all creditors
    (c) Income tax returns of the creditors showing sufficient creditworthiness
    (d) Audited financial statements of the creditor companies

10. The Assessing Officer, in his assessment order, has not dealt with the documentary evidence on record. This amounts to a violation of principles of natural justice.
"""),
            ("JUDGMENT AND ORDER", """
JUDGMENT:

11. After careful consideration of the facts and circumstances, we hold that:

    (a) The assessment order suffers from non-application of mind as the Assessing Officer failed to consider the documentary evidence submitted by the petitioner.

    (b) The CIT(A) order is a non-speaking order that does not deal with the specific grounds of appeal raised by the petitioner.

    (c) While normally this Court would relegate the petitioner to the statutory remedy of appeal before ITAT, the present case involves violation of principles of natural justice that goes to the root of the matter.

12. In view of the above findings, we are of the opinion that the assessment order dated 28th September, 2023 and the CIT(A) order dated 10th January, 2024 cannot be sustained.

ORDER:

13. This writ petition is ALLOWED. The assessment order and the CIT(A) order are set aside.

14. The matter is remanded to the Assessing Officer for fresh assessment after considering all the documentary evidence on record.

15. The Assessing Officer shall pass a fresh assessment order within 90 days from the date of receipt of this order, after providing the petitioner an adequate opportunity of being heard.

16. No order as to costs.

Sd/-
(RAJIV SHARMA, J.)

Sd/-
(PRIYA VERMA, J.)
"""),
        ],
    },
    "SEBI_Compliance_Audit_2024.pdf": {
        "title": "SEBI COMPLIANCE AUDIT REPORT",
        "content": [
            ("EXECUTIVE SUMMARY", """
SECURITIES AND EXCHANGE BOARD OF INDIA
COMPLIANCE AUDIT REPORT

Company: BlueStar Financial Services Ltd.
CIN: L67120MH2010PLC123456
SEBI Registration No.: INZ000234567
Audit Period: April 2023 - March 2024
Audit Conducted By: M/s Deloitte Haskins & Sells LLP

EXECUTIVE SUMMARY

This compliance audit report has been prepared in accordance with SEBI Circular No. SEBI/HO/MIRSD/DOP/CIR/P/2020/79 dated June 15, 2020, and subsequent amendments thereto.

The audit covers compliance with the following SEBI Regulations:
1. SEBI (Stock Brokers) Regulations, 1992
2. SEBI (Prohibition of Insider Trading) Regulations, 2015
3. SEBI (Listing Obligations and Disclosure Requirements) Regulations, 2015
4. SEBI (Know Your Client) Registration Agency Regulations, 2011
5. SEBI Anti-Money Laundering Guidelines

Overall Compliance Rating: SATISFACTORY with observations
"""),
            ("KYC AND CLIENT MANAGEMENT", """
2. KYC AND CLIENT MANAGEMENT COMPLIANCE

2.1 Client Registration Process:
    - Total new clients registered during audit period: 15,432
    - KYC verification completed for all registered clients: YES
    - Aadhaar-based e-KYC adoption rate: 87%
    - Physical KYC completion rate: 13%

2.2 Observations:
    Observation 1 (Medium Risk): In 23 cases (0.15% of total), the KYC re-verification was delayed beyond the prescribed timeline of 10 years for low-risk clients.
    
    Recommendation: Implement automated KYC renewal reminders 90 days prior to expiry.

    Observation 2 (Low Risk): The UCC (Unique Client Code) modification process documentation was incomplete in 7 instances.
    
    Recommendation: Enhance internal controls for UCC modification requests.

2.3 PAN Verification:
    - All client accounts have been verified against PAN database
    - No instances of duplicate PAN detected
    - Dormant account identification process is functional

2.4 Anti-Money Laundering:
    - STR (Suspicious Transaction Reports) filed: 12
    - CTR (Cash Transaction Reports) filed: 156
    - All reports filed within prescribed timelines
    - AML training conducted for all employees: YES
"""),
            ("TRADING AND RISK MANAGEMENT", """
3. TRADING AND RISK MANAGEMENT

3.1 Margin Requirements:
    - Upfront margin collection compliance: 99.7%
    - Peak margin compliance: 98.5%
    - Instances of margin shortfall penalty: 45

    Observation 3 (High Risk): In 3 instances, the peak margin was not collected within the prescribed timeline, resulting in SEBI penalty of INR 2,50,000.
    
    Recommendation: Implement real-time margin monitoring system with automated margin calls.

3.2 Circuit Breaker Compliance:
    - All circuit breaker protocols were followed during market hours
    - No unauthorized trading during circuit breaker periods

3.3 Risk Management Framework:
    - Value at Risk (VaR) limits: Properly maintained
    - Stress testing: Conducted quarterly as required
    - Exposure limits: Within prescribed SEBI limits
    - Net worth maintenance: INR 5.2 Crores (above minimum requirement of INR 3 Crores)
"""),
            ("INSIDER TRADING AND DISCLOSURE", """
4. INSIDER TRADING COMPLIANCE

4.1 Code of Conduct:
    - Code of Conduct for prevention of insider trading: Adopted and updated
    - Compliance Officer appointed: Mr. Anand Sharma (ICSI Membership No. F12345)
    - Trading window closure: Properly implemented during all material events

4.2 Disclosures:
    - All designated persons filed initial disclosures: YES
    - Annual disclosures filed within prescribed timeline: YES
    - Continual disclosures (within 2 trading days): 2 instances of delay
    
    Observation 4 (Medium Risk): Two designated persons filed continual disclosures 1 day beyond the prescribed 2 trading days.
    
    Recommendation: Implement automated disclosure filing reminders.

5. CONCLUSION

The overall compliance framework of BlueStar Financial Services Ltd. is satisfactory. The observations noted in this report require corrective action within 30 days. The company is advised to strengthen its automated monitoring systems to prevent future lapses.

Audit Opinion: UNQUALIFIED with observations

Date: 30th April, 2024
Place: Mumbai
"""),
        ],
    },
    "Merger_Agreement_Draft_2023.pdf": {
        "title": "MERGER AGREEMENT",
        "content": [
            ("AGREEMENT AND PARTIES", """
MERGER AGREEMENT

This Merger Agreement ("Agreement") is entered into as of the 20th day of November, 2023

BETWEEN:

ACQUIRER:
InnoTech Solutions Pvt. Ltd.
CIN: U72200KA2015PTC123789
Registered Office: 100 Whitefield Main Road, Bangalore - 560066
("Acquirer" or "Party of the First Part")

TARGET:
DataForge Analytics Ltd.
CIN: U72900MH2018PLC234567
Registered Office: 5th Floor, Bandra Kurla Complex, Mumbai - 400051
("Target Company" or "Party of the Second Part")

WHEREAS:
A. The Acquirer is a leading technology company specializing in enterprise software solutions with annual revenue exceeding INR 500 Crores.

B. The Target Company is a data analytics firm with proprietary AI/ML technologies and a client base of over 200 enterprise customers.

C. The parties desire to combine their businesses through a merger of the Target Company with and into the Acquirer, subject to the terms and conditions of this Agreement and applicable laws.
"""),
            ("MERGER CONSIDERATION AND STRUCTURE", """
1. MERGER CONSIDERATION

1.1 Total Consideration: INR 750,00,00,000 (Seven Hundred Fifty Crores Only)

1.2 Consideration Structure:
    (a) Cash Consideration: INR 450 Crores (60%)
    (b) Stock Consideration: Equivalent to INR 200 Crores in equity shares of the Acquirer (26.67%)
    (c) Earn-out Consideration: Up to INR 100 Crores based on performance milestones (13.33%)

1.3 Share Exchange Ratio: For every 10 shares of the Target Company, the shareholders shall receive 3 equity shares of the Acquirer.

1.4 Earn-out milestones:
    (a) Revenue milestone: If Target's business unit achieves INR 200 Crores revenue in FY 2024-25 - INR 50 Crores
    (b) Client retention: If 90% of existing clients are retained for 18 months post-merger - INR 30 Crores
    (c) Technology integration: If platform integration is completed within 12 months - INR 20 Crores

2. REPRESENTATIONS AND WARRANTIES OF TARGET

2.1 Organization and Standing: The Target Company is duly organized, validly existing, and in good standing under the laws of India.

2.2 Financial Statements: The audited financial statements for the last 3 years present a true and fair view of the financial position.

2.3 No Material Adverse Change: Since the last audited balance sheet date, there has been no Material Adverse Change in the business.

2.4 Intellectual Property: All IP assets are duly registered and no infringement claims are pending.
"""),
            ("CONDITIONS AND CLOSING", """
3. CONDITIONS PRECEDENT TO CLOSING

3.1 Regulatory Approvals:
    (a) Approval of the National Company Law Tribunal (NCLT) under Sections 230-232 of the Companies Act, 2013
    (b) Competition Commission of India (CCI) approval under the Competition Act, 2002
    (c) Reserve Bank of India approval (if applicable for foreign investment components)
    (d) Approval of stock exchanges (BSE and NSE)

3.2 Shareholder Approvals:
    (a) Approval by 75% of shareholders of the Target Company present and voting
    (b) Approval by majority of shareholders of the Acquirer

3.3 Due Diligence: Satisfactory completion of legal, financial, tax, and technology due diligence by the Acquirer.

3.4 No Material Adverse Change between signing and closing.

4. EMPLOYEE MATTERS

4.1 All employees of the Target Company shall be offered employment with the Acquirer on terms no less favorable than their current terms.

4.2 Key management personnel shall enter into new employment agreements with non-compete and non-solicitation covenants for a period of 3 years.

4.3 Employee stock options of the Target Company shall be converted into options of the Acquirer based on the share exchange ratio.
"""),
            ("INDEMNIFICATION AND GOVERNING LAW", """
5. INDEMNIFICATION

5.1 The shareholders of the Target Company shall indemnify the Acquirer against:
    (a) Breach of representations and warranties
    (b) Undisclosed liabilities discovered post-closing
    (c) Tax liabilities for pre-closing periods
    (d) Third-party claims arising from pre-closing activities

5.2 Indemnification Cap: The maximum indemnification liability shall be limited to 20% of the total consideration (INR 150 Crores).

5.3 Basket Amount: No claim shall be made unless the aggregate indemnifiable losses exceed INR 5 Crores (de minimis threshold: INR 50 Lakhs).

5.4 Survival Period: Representations and warranties shall survive for 24 months after closing, except for fundamental representations which shall survive for 60 months.

6. NON-COMPETE AND NON-SOLICITATION

6.1 The founders and key shareholders of the Target Company agree not to:
    (a) Engage in any competing business within India for 3 years post-closing
    (b) Solicit any employee of the merged entity for 2 years post-closing
    (c) Solicit any client of the merged entity for 2 years post-closing

7. GOVERNING LAW AND ARBITRATION

7.1 This Agreement shall be governed by and construed in accordance with the laws of India.

7.2 Any dispute arising out of this Agreement shall be resolved through arbitration in accordance with the rules of the Singapore International Arbitration Centre (SIAC).

7.3 The seat of arbitration shall be Mumbai, India.

7.4 The arbitral tribunal shall consist of 3 arbitrators.

IN WITNESS WHEREOF, the parties have executed this Agreement as of the date first written above.
"""),
        ],
    },
    "Employment_Contract_Template.pdf": {
        "title": "EMPLOYMENT CONTRACT",
        "content": [
            ("PARTIES AND APPOINTMENT", """
EMPLOYMENT CONTRACT

This Employment Contract ("Contract") is entered into on the 1st day of June, 2023.

BETWEEN:

EMPLOYER:
Global Legal Chambers LLP
Registered Office: 72 Linking Road, Bandra West, Mumbai - 400050
("Employer" or "Firm")

AND

EMPLOYEE:
Ms. Priya Mehta
PAN: ABCPM1234L
Aadhaar: XXXX XXXX 5678
Residing at: 15-B, Palm Springs, Malad West, Mumbai - 400064
("Employee")

1. APPOINTMENT AND DESIGNATION

1.1 The Employer hereby appoints the Employee as Senior Associate in the Corporate Law Practice Group, effective from June 1, 2023.

1.2 The Employee shall report to the Partner-in-Charge of the Corporate Practice Group.

1.3 The initial probation period shall be 6 months from the date of joining.
"""),
            ("COMPENSATION AND BENEFITS", """
2. COMPENSATION AND BENEFITS

2.1 Annual CTC: INR 24,00,000 (Twenty-Four Lakhs Only) comprising:
    (a) Basic Salary: INR 12,00,000 per annum
    (b) House Rent Allowance: INR 6,00,000 per annum
    (c) Special Allowance: INR 3,00,000 per annum
    (d) Performance Bonus: Up to INR 3,00,000 per annum (discretionary)

2.2 Statutory Benefits:
    (a) Provident Fund: 12% of Basic Salary (Employer contribution)
    (b) Gratuity: As per the Payment of Gratuity Act, 1972
    (c) ESI: As applicable under the ESI Act, 1948

2.3 Additional Benefits:
    (a) Health Insurance: INR 10,00,000 coverage for Employee and family
    (b) Professional Development: INR 1,00,000 annual allowance for courses and certifications
    (c) Bar Council enrollment fees: Reimbursed annually
"""),
            ("LEAVE AND WORKING HOURS", """
3. LEAVE POLICY

3.1 Paid Leave: 24 days per calendar year (excluding public holidays)
3.2 Sick Leave: 12 days per calendar year
3.3 Casual Leave: 6 days per calendar year
3.4 Maternity Leave: As per the Maternity Benefit Act, 1961 (26 weeks)

4. WORKING HOURS AND CONDITIONS

4.1 Standard working hours: 9:30 AM to 6:30 PM, Monday to Friday
4.2 The Employee may be required to work beyond standard hours based on client requirements.
4.3 Work from home policy: Up to 2 days per week, subject to manager approval.
"""),
            ("TERMINATION AND RESTRICTIVE COVENANTS", """
5. TERMINATION

5.1 During Probation: Either party may terminate with 15 days' written notice.

5.2 Post-Probation: Either party may terminate with 90 days' written notice or payment in lieu thereof.

5.3 Termination for Cause: The Employer may terminate immediately without notice for:
    (a) Professional misconduct or ethical violations
    (b) Breach of confidentiality obligations
    (c) Conviction of any criminal offense
    (d) Material misrepresentation in the employment application
    (e) Violation of the Firm's anti-harassment policy

5.4 Severance: In case of termination without cause by the Employer, the Employee shall receive 3 months' basic salary as severance payment.

6. CONFIDENTIALITY AND NON-COMPETE

6.1 The Employee shall maintain strict confidentiality regarding all client matters, firm strategies, and proprietary information during and after employment.

6.2 Non-Compete: For a period of 12 months after termination, the Employee shall not:
    (a) Join any competing law firm within Mumbai Metropolitan Region
    (b) Directly or indirectly solicit any client of the Firm
    (c) Recruit or solicit any employee of the Firm

6.3 Non-Compete Compensation: During the non-compete period, the Firm shall pay the Employee 50% of the last drawn basic salary.

7. INTELLECTUAL PROPERTY

7.1 All work product, research, and legal opinions created during employment shall be the exclusive property of the Firm.

7.2 The Employee assigns all IP rights in work product to the Firm.
"""),
        ],
    },
}


def create_pdf(filename: str, doc_data: dict, output_dir: Path) -> Path:
    """Generate a synthetic legal PDF document."""
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=25)

    for section_title, section_content in doc_data["content"]:
        pdf.add_page()

        # Page header
        pdf.set_font("Helvetica", "B", 14)
        if pdf.page_no() == 1:
            pdf.write(10, doc_data["title"])
            pdf.ln(15)

        # Section heading
        pdf.set_font("Helvetica", "B", 12)
        pdf.write(8, section_title)
        pdf.ln(11)

        # Section content
        pdf.set_font("Helvetica", "", 10)
        for line in section_content.strip().split("\n"):
            line = line.strip()
            if not line:
                pdf.ln(3)
                continue
            # Handle encoding
            safe_line = line.encode("latin-1", "replace").decode("latin-1")
            pdf.write(5, safe_line)
            pdf.ln(5)

    filepath = output_dir / filename
    pdf.output(str(filepath))
    return filepath


def upload_document(filepath: Path, api_url: str) -> dict:
    """Upload a document to the FirmIQ API."""
    with open(filepath, "rb") as f:
        files = {"file": (filepath.name, f, "application/pdf")}
        response = httpx.post(
            f"{api_url}/api/documents/upload",
            files=files,
            timeout=30.0,
        )
        response.raise_for_status()
        return response.json()


def wait_for_ingestion(doc_id: int, api_url: str, timeout: int = 300) -> str:
    """Wait for a document to finish ingestion."""
    start = time.time()
    while time.time() - start < timeout:
        response = httpx.get(
            f"{api_url}/api/documents/{doc_id}/status",
            timeout=10.0,
        )
        data = response.json()
        status = data.get("status", "unknown")

        if status == "ready":
            return status
        elif status == "failed":
            print(f"  ❌ Ingestion failed: {data.get('error_message', 'Unknown error')}")
            return status

        time.sleep(3)

    return "timeout"


def fetch_kanoon_judgment(doc_id: str) -> dict:
    """Fetch and parse a real judgment from Indian Kanoon."""
    url = f"https://indiankanoon.org/doc/{doc_id}/"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    print(f"  Fetching Kanoon judgment {doc_id}...")
    try:
        response = httpx.get(url, headers=headers, timeout=15.0)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Get title
        title_tag = soup.find('div', class_='docsource_main')
        title = title_tag.text.strip() if title_tag else f"Judgment {doc_id}"
        
        # Get text
        content = []
        judg_text_div = soup.find('div', class_='judgments') or soup.find('div', class_='maindoc') or soup.find('div', class_='akoma-ntoso')
        if judg_text_div:
            # We'll split it into artificial "sections" every 5 paragraphs to fit the fpdf generator
            paragraphs = judg_text_div.find_all('p', recursive=True)
            current_section = "INTRODUCTION"
            current_text = []
            
            for i, p in enumerate(paragraphs):
                text = p.get_text(strip=True)
                if not text:
                    continue
                current_text.append(text)
                
                # Create a new section every 10 paragraphs to structure the PDF
                if len(current_text) >= 10:
                    content.append((current_section, "\\n\\n".join(current_text)))
                    current_section = f"SECTION {len(content) + 1}"
                    current_text = []
                    
                # Limit to 100 paragraphs (10 sections) to avoid 600-page PDFs that cause OOM during demo
                if len(content) >= 10:
                    break
                    
            if current_text and len(content) < 10:
                content.append((current_section, "\\n\\n".join(current_text)))
        else:
            # Fallback for some pages where text is just in paragraphs directly under body
            paragraphs = soup.find_all('p')
            if paragraphs:
                current_section = "INTRODUCTION"
                current_text = []
                for i, p in enumerate(paragraphs):
                    text = p.get_text(strip=True)
                    if not text:
                        continue
                    current_text.append(text)
                    if len(current_text) >= 10:
                        content.append((current_section, "\\n\\n".join(current_text)))
                        current_section = f"SECTION {len(content) + 1}"
                        current_text = []
                    if len(content) >= 10:
                        break
                if current_text and len(content) < 10:
                    content.append((current_section, "\\n\\n".join(current_text)))
            else:
                print(f"    Warning: Could not parse judgment body for {doc_id}")
                return None
            
        return {
            "title": title,
            "content": content
        }
    except Exception as e:
        print(f"    Failed to fetch Kanoon judgment {doc_id}: {e}")
        return None

def check_system_resources():
    """Warn if available RAM is below 12GB."""
    try:
        import subprocess
        if platform.system() == "Darwin":  # macOS
            result = subprocess.run(
                ["sysctl", "-n", "hw.memsize"],
                capture_output=True, text=True
            )
            total_bytes = int(result.stdout.strip())
            total_gb = total_bytes / (1024 ** 3)
            print(f"  💻 System RAM: {total_gb:.0f} GB")
            if total_gb < 12:
                print("  ⚠️  WARNING: Less than 12 GB RAM detected.")
                print("     FirmIQ requires ~10 GB for all services.")
                print("     Close other apps to free memory.")
                print()
    except Exception:
        pass  # Non-critical, skip silently


def main():
    print("=" * 60)
    print("🏛️  FirmIQ Seed Script — Generating Legal Documents")
    print("=" * 60)

    # Check system resources
    check_system_resources()

    # Create output directory
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Check API health
    print(f"\n📡 Checking API at {API_URL}...")
    try:
        health = httpx.get(f"{API_URL}/api/health", timeout=10.0)
        health.raise_for_status()
        print("  ✅ API is healthy")
    except Exception as e:
        print(f"  ❌ API not reachable: {e}")
        print("  Make sure to run 'docker-compose up -d' first")
        print("  Note: First run takes 3-5 minutes for Ollama to pull the model.")
        sys.exit(1)

    # Real Kanoon Judgments to fetch
    kanoon_ids = ["1959734", "127517806", "1199182"] # Landmark/recent cases (e.g. KS Puttaswamy, Navtej Johar, Vishaka)
    for k_id in kanoon_ids:
        j_data = fetch_kanoon_judgment(k_id)
        if j_data:
            DOCUMENTS[f"Kanoon_Judgment_{k_id}.pdf"] = j_data

    # Generate PDFs
    print(f"\n📄 Generating {len(DOCUMENTS)} legal documents...")
    pdf_paths = []
    for filename, doc_data in DOCUMENTS.items():
        try:
            filepath = create_pdf(filename, doc_data, OUTPUT_DIR)
            size_kb = filepath.stat().st_size / 1024
            print(f"  ✓ {filename} ({size_kb:.1f} KB)")
            pdf_paths.append(filepath)
        except Exception as e:
            print(f"  ❌ Failed to generate {filename}: {e}")

    # Clear existing documents to avoid 400 Bad Request duplicate errors
    print(f"\n🗑️  Clearing existing documents...")
    try:
        del_resp = httpx.delete(f"{API_URL}/api/documents/", timeout=20.0)
        del_resp.raise_for_status()
        print("  ✓ Cleared existing documents")
    except Exception as e:
        print(f"  ⚠️  Failed to clear existing documents: {e}")

    # Upload and ingest
    print(f"\n📤 Uploading documents to FirmIQ...")
    start_time = time.time()
    doc_ids = []

    for filepath in pdf_paths:
        try:
            result = upload_document(filepath, API_URL)
            doc_id = result["document_id"]
            doc_ids.append(doc_id)
            print(f"  ✓ Uploaded: {filepath.name} → ID {doc_id}")
        except Exception as e:
            print(f"  ❌ Upload failed for {filepath.name}: {e}")

    # Wait for ingestion
    print(f"\n⏳ Waiting for ingestion to complete...")
    total_chunks = 0
    for doc_id in doc_ids:
        status = wait_for_ingestion(doc_id, API_URL)
        if status == "ready":
            # Get chunk count
            try:
                doc_info = httpx.get(f"{API_URL}/api/documents/{doc_id}", timeout=10.0).json()
                chunks = doc_info.get("chunk_count", 0)
                total_chunks += chunks
                print(f"  ✅ Document {doc_id}: {chunks} chunks indexed")
            except Exception:
                print(f"  ✅ Document {doc_id}: ready")
        else:
            print(f"  ⚠️  Document {doc_id}: {status}")

    elapsed = time.time() - start_time

    # Summary
    print("\n" + "=" * 60)
    print("📊 INGESTION SUMMARY")
    print("=" * 60)
    print(f"  Documents uploaded:  {len(doc_ids)}")
    print(f"  Total chunks:        {total_chunks}")
    print(f"  Total time:          {elapsed:.1f}s")
    print(f"  Avg time/doc:        {elapsed / max(len(doc_ids), 1):.1f}s")
    print("=" * 60)
    print("\n🎉 Seed complete! Open http://localhost:3001 to start querying.")


if __name__ == "__main__":
    main()
