"""
Generate sample PDF contracts for testing
"""
import os
from pathlib import Path

def create_sample_ndas():
    """Create sample NDA PDF files (text-based references)"""
    
    print("📋 Sample NDA Content (save as sample_nda.txt)")
    print("=" * 60)
    nda_content = """
NON-DISCLOSURE AGREEMENT

This Non-Disclosure Agreement ("Agreement") is entered into as of January 1, 2024 
("Effective Date"), between Company A Inc., a California corporation ("Disclosing Party") 
and Company B Ltd., a United Kingdom corporation ("Receiving Party").

1. CONFIDENTIAL INFORMATION
The Disclosing Party may disclose certain confidential technical and business information 
to the Receiving Party under the terms of this Agreement.

2. TERM
This Agreement shall commence on the Effective Date and continue for a period of three (3) years, 
unless earlier terminated by either party with thirty (30) days written notice.

3. AUTO-RENEWAL
This Agreement shall automatically renew for successive one-year periods unless the Receiving 
Party provides written notice of non-renewal at least fifteen (15) days before the end of the 
current term.

4. PAYMENT TERMS
There shall be no payment obligations under this Agreement unless parties execute a separate 
Statement of Work. Any work performed shall be billed on a monthly basis with Net 30 payment terms.

5. LIABILITY CAP
Except for breaches of confidentiality, each party's total liability shall not exceed 
$1,000,000 USD.

6. GOVERNING LAW
This Agreement shall be governed by and construed in accordance with the laws of the 
State of California, without regard to conflicts of law principles.

7. INDEMNITY
Each party shall indemnify and hold harmless the other party from any third-party claims 
arising out of its use of the Disclosing Party's confidential information.

8. SIGNATORIES
IN WITNESS WHEREOF, the parties have executed this Agreement as of the Effective Date.

By: _________________________
Name: John Doe
Title: Chief Executive Officer
Date: January 1, 2024

By: _________________________
Name: Jane Smith
Title: General Counsel
Date: January 1, 2024
"""
    
    return nda_content


def create_sample_msa():
    """Create sample MSA content"""
    
    print("📋 Sample MSA Content (save as sample_msa.txt)")
    print("=" * 60)
    msa_content = """
MASTER SERVICE AGREEMENT

This Master Service Agreement ("Agreement") is made effective January 15, 2024 
between TechCorp Solutions Inc. ("Service Provider") and GlobalTrade Ltd. ("Client").

1. SERVICES
Service Provider shall provide software consulting and development services as described 
in separate Statements of Work (SOWs).

2. PAYMENT TERMS
2.1 Fees: Service Provider shall invoice Client monthly for services rendered.
2.2 Payment: Client shall pay all invoices within thirty (30) days of receipt.
2.3 Late Payment: Unpaid invoices accrue interest at 1.5% per month.

3. TERM AND TERMINATION
3.1 Initial Term: Two (2) years from the Effective Date.
3.2 Termination for Convenience: Either party may terminate with sixty (60) days notice.
3.3 Auto-Renewal: This Agreement shall automatically renew unless either party provides 
    written notice of non-renewal at least forty-five (45) days before the end of the term.

4. INTELLECTUAL PROPERTY
4.1 Client IP: Client retains all rights to pre-existing materials and work product.
4.2 Service Provider IP: Service Provider retains rights to tools and methodologies.
4.3 Confidentiality: All confidential information shall remain confidential for three (3) 
    years after termination.

5. LIABILITY LIMITATION
5.1 Cap: Neither party's liability shall exceed the fees paid in the preceding twelve months.
5.2 Exclusions: Neither party shall be liable for indirect, incidental, or consequential damages.

6. INDEMNIFICATION
Service Provider shall indemnify Client from claims that the Services infringe third-party 
intellectual property rights.

7. GOVERNING LAW
This Agreement shall be governed by the laws of New York, USA.

Signed:
_________________________           _________________________
Service Provider                    Client
"""
    
    return msa_content


def create_sample_tos():
    """Create sample Terms of Service"""
    
    print("📋 Sample ToS Content (save as sample_tos.txt)")
    print("=" * 60)
    tos_content = """
TERMS OF SERVICE

Effective Date: January 20, 2024

1. SERVICES DESCRIPTION
This service provides contract analysis and intelligence capabilities.

2. PAYMENT
2.1 Free Tier: Basic usage is free
2.2 Paid Plans: Premium features require monthly subscription of $99-$999
2.3 Payment Terms: Monthly recurring charges on subscription renewal

3. AUTOMATIC RENEWAL
3.1 Your subscription will automatically renew each month
3.2 You will be charged the same amount as your current plan
3.3 To cancel, visit your account settings or email support@example.com

4. CANCELLATION
4.1 You may cancel anytime with notice
4.2 No refunds for partial months
4.3 Cancellation takes effect at end of current billing period

5. INTELLECTUAL PROPERTY
5.1 Service provider retains all rights to platform and software
5.2 You retain rights to your uploaded documents
5.3 You grant service provider a license to analyze your documents

6. LIABILITY LIMITATION
Our total liability shall not exceed fees paid in the preceding 12 months or $100,000, whichever is less.

7. INDEMNIFICATION
You agree to indemnify us from any claims arising from your use of the service.

8. GOVERNING LAW
These terms are governed by California law.

9. CONTACT
For questions: support@example.com
"""
    
    return tos_content


if __name__ == "__main__":
    print("\n🚀 Sample Contract Content Generator\n")
    
    output_dir = Path("sample_contracts")
    output_dir.mkdir(exist_ok=True)
    
    # Create text files
    nda = create_sample_ndas()
    with open(output_dir / "sample_nda.txt", "w") as f:
        f.write(nda)
    print(f"✅ Created sample_nda.txt")
    
    msa = create_sample_msa()
    with open(output_dir / "sample_msa.txt", "w") as f:
        f.write(msa)
    print(f"✅ Created sample_msa.txt")
    
    tos = create_sample_tos()
    with open(output_dir / "sample_tos.txt", "w") as f:
        f.write(tos)
    print(f"✅ Created sample_tos.txt")
    
    print(f"\n💡 To use with API:")
    print(f"   1. Convert .txt to PDF using online converter")
    print(f"   2. Upload via: curl -F 'files=@file.pdf' http://localhost:8000/ingest")
    print(f"   3. Or use the web interface at http://localhost:8000/docs")
