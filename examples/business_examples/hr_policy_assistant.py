"""
HR Policy Assistant RAG Example

This example demonstrates how to build an HR policy assistant that helps
employees find information about company policies, benefits, and procedures.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.rag_pipeline import RAGPipeline
from src.vector_stores import get_vector_store
from src.database.app_database import AppDatabase


def setup_hr_assistant():
    """Initialize HR policy assistant"""

    db = AppDatabase(db_path="./sqlite/data.sqlite3")

    vector_store = get_vector_store(
        store_type="chroma",
        collection_name="hr_policies_2025",
        persist_directory="./chroma_db"
    )

    rag = RAGPipeline(
        vector_store=vector_store,
        llm_provider="gemini",
        llm_model="gemini-2.0-flash",
        chunk_size=1200,  # Larger chunks for policy documents
        chunk_overlap=250,
        collection_name="hr_policies_2025",
        db=db,
        enable_logging=True
    )

    return rag, db


def add_hr_policies(rag: RAGPipeline):
    """Add company HR policies and procedures"""

    policies = [
        # Remote Work Policy
        {
            "text": """Remote Work Policy

            Effective Date: January 1, 2025

            Eligibility:
            - Full-time employees who have completed their probation period (6 months)
            - Roles that can be performed effectively remotely
            - Manager approval required

            Remote Work Options:
            1. Full Remote: Work from home 5 days/week
            2. Hybrid: Work from home 2-3 days/week, office 2-3 days/week
            3. Flexible: Choose your schedule with manager approval

            Requirements:
            - Maintain reliable high-speed internet connection (minimum 50 Mbps)
            - Dedicated workspace with minimal distractions
            - Available during core business hours (10 AM - 4 PM local time)
            - Attend all required in-person meetings and events
            - Use company-approved VPN for all work activities

            Equipment Provided:
            - Laptop and necessary peripherals
            - Monitor (upon request)
            - Ergonomic chair allowance: $300
            - Home office setup stipend: $500 (one-time)

            Communication Expectations:
            - Respond to messages within 2 hours during business hours
            - Keep calendar updated with availability
            - Use video for all team meetings
            - Daily check-in with team on Slack

            This policy may be modified based on business needs and will be reviewed annually.""",
            "metadata": {
                "policy_type": "work_arrangement",
                "department": "HR",
                "effective_date": "2025-01-01",
                "version": "2.0",
                "last_updated": "2025-01-01",
                "applies_to": "all_employees"
            }
        },

        # Health Benefits
        {
            "text": """Health Insurance Benefits

            Effective Date: January 1, 2025

            Medical Insurance Plans:

            1. Basic Plan (Company pays 80%)
               - PPO Network
               - $1,500 individual deductible / $3,000 family
               - 80/20 coinsurance after deductible
               - $50 copay for primary care, $75 for specialists
               - Out-of-pocket maximum: $5,000 individual / $10,000 family

            2. Premium Plan (Company pays 60%)
               - PPO Network with broader coverage
               - $500 individual deductible / $1,000 family
               - 90/10 coinsurance after deductible
               - $30 copay for primary care, $50 for specialists
               - Out-of-pocket maximum: $3,000 individual / $6,000 family

            Dental Coverage (Company pays 70%):
            - Preventive care: 100% covered (cleanings, exams)
            - Basic procedures: 80% covered (fillings, extractions)
            - Major procedures: 50% covered (crowns, bridges)
            - Annual maximum benefit: $2,000 per person
            - Orthodontics: 50% covered up to $1,500 lifetime maximum

            Vision Coverage (Company pays 60%):
            - Annual eye exam: $10 copay
            - Prescription glasses or contacts: $150 allowance every 2 years
            - 30% discount on additional purchases

            Enrollment:
            - Open enrollment period: November 1-30 each year
            - New hires: 30 days from start date
            - Life events: 30 days from qualifying event (marriage, birth, etc.)

            Additional Benefits:
            - Telemedicine: Included with all medical plans ($0 copay)
            - Mental health coverage: Same as medical coverage
            - Prescription drug coverage: Included with all plans""",
            "metadata": {
                "policy_type": "benefits",
                "department": "HR",
                "category": "health_insurance",
                "effective_date": "2025-01-01",
                "version": "5.1",
                "last_updated": "2024-11-15",
                "applies_to": "all_employees"
            }
        },

        # Time Off Policy
        {
            "text": """Paid Time Off (PTO) Policy

            Effective Date: January 1, 2025

            PTO Accrual Rates (per pay period):

            Years of Service:
            - 0-2 years: 15 days/year (1.25 days/month)
            - 3-5 years: 20 days/year (1.67 days/month)
            - 6-10 years: 25 days/year (2.08 days/month)
            - 10+ years: 30 days/year (2.5 days/month)

            Additional Time Off:

            Sick Leave:
            - 10 days per year (separate from PTO)
            - Accrues at 0.83 days per month
            - Can be used for personal illness or family care
            - Requires doctor's note for absences over 3 consecutive days

            Holidays (12 days):
            - New Year's Day
            - Martin Luther King Jr. Day
            - Presidents' Day
            - Memorial Day
            - Independence Day
            - Labor Day
            - Thanksgiving (2 days)
            - Christmas (2 days)
            - 2 Floating holidays (employee choice)

            Parental Leave:
            - Primary caregiver: 16 weeks paid leave
            - Secondary caregiver: 8 weeks paid leave
            - Adoption leave: Same as parental leave
            - Must be taken within 12 months of birth/adoption

            Bereavement Leave:
            - Immediate family: 5 days paid
            - Extended family: 3 days paid

            PTO Request Process:
            1. Submit request through HRIS system
            2. Manager approval required
            3. Minimum 2 weeks notice for requests over 5 days
            4. Minimum 2 days notice for shorter requests

            PTO Payout:
            - Maximum carryover: 5 days to next year
            - Unused PTO over 5 days: Paid out at 50% at year-end
            - All accrued PTO paid out upon termination""",
            "metadata": {
                "policy_type": "time_off",
                "department": "HR",
                "category": "pto",
                "effective_date": "2025-01-01",
                "version": "3.2",
                "last_updated": "2024-12-01",
                "applies_to": "all_employees"
            }
        },

        # Professional Development
        {
            "text": """Professional Development and Education Policy

            Effective Date: January 1, 2025

            Annual Learning Budget:
            - Individual contributors: $2,000 per year
            - Managers: $3,000 per year
            - Senior leaders: $5,000 per year

            Eligible Expenses:
            - Professional certifications and exams
            - Online courses and bootcamps
            - Industry conferences and workshops
            - Professional books and publications
            - Coaching and mentorship programs
            - Degree programs (partial reimbursement)

            Certification Reimbursement:
            - Job-related certifications: 100% reimbursement
            - Career development certifications: 75% reimbursement
            - Must maintain certification to keep reimbursement
            - Company exam prep courses available

            Conference Attendance:
            - 1 major conference per year (industry specific)
            - Travel, accommodation, and registration covered
            - Must share learnings with team upon return
            - Present at internal lunch & learn session

            Degree Program Support:
            - Bachelor's degree: Up to $5,000/year
            - Master's degree: Up to $10,000/year
            - PhD program: Up to $15,000/year
            - Must maintain B average or higher
            - 2-year commitment after degree completion

            Internal Learning:
            - Monthly lunch & learn sessions
            - Quarterly skill-sharing workshops
            - Mentorship program matching
            - Access to LinkedIn Learning and Udemy
            - Technical book library

            Request Process:
            1. Discuss with manager
            2. Submit request through learning portal
            3. Include course details and business justification
            4. Await approval (usually 5 business days)
            5. Complete pre-payment or reimbursement form

            Requirements:
            - Maintain active employment during program
            - Share knowledge with team
            - Apply skills in current role
            - Manager approval required""",
            "metadata": {
                "policy_type": "development",
                "department": "HR",
                "category": "professional_development",
                "effective_date": "2025-01-01",
                "version": "2.5",
                "last_updated": "2024-12-15",
                "applies_to": "all_employees"
            }
        },

        # Expense Reimbursement
        {
            "text": """Expense Reimbursement Policy

            Effective Date: January 1, 2025

            Reimbursable Expenses:

            Travel:
            - Airfare: Economy class for flights under 5 hours
            - Hotel: Up to $200/night in major cities, $150/night elsewhere
            - Rental car: Mid-size or smaller, required pre-approval
            - Mileage: $0.67 per mile for personal vehicle
            - Parking and tolls: Actual cost with receipts
            - Public transportation: Actual cost (taxis, trains, buses)

            Meals & Entertainment:
            - Breakfast: Up to $20
            - Lunch: Up to $30
            - Dinner: Up to $60
            - Client entertainment: Up to $150 per person (pre-approval required)
            - Alcohol: Included in meal limits, must be with clients/team
            - Must include names of attendees and business purpose

            Home Office:
            - Internet: Up to $75/month
            - Phone: Up to $50/month (if work phone not provided)
            - Office supplies: Reasonable expenses with receipts

            Equipment & Software:
            - Software subscriptions: With manager approval
            - Office equipment: One-time setup expenses
            - Recurring tools: Must be budgeted and approved

            Submission Requirements:
            - Submit within 30 days of expense
            - Include itemized receipts for expenses over $25
            - Use expense management system (Expensify)
            - Categorize expenses correctly
            - Include business purpose and attendees

            Processing Time:
            - Standard reimbursement: 2 weeks
            - Urgent requests: 5 business days (with VP approval)

            Non-Reimbursable:
            - Personal entertainment
            - Mini-bar charges
            - First-class upgrades (without pre-approval)
            - Traffic violations and parking tickets
            - Pet care
            - Personal grooming
            - Lost or stolen items

            Per Diem Option:
            - Available for extended travel (5+ days)
            - $100/day covers all meals
            - No receipts required
            - Must elect before trip""",
            "metadata": {
                "policy_type": "financial",
                "department": "HR",
                "category": "expenses",
                "effective_date": "2025-01-01",
                "version": "4.0",
                "last_updated": "2025-01-01",
                "applies_to": "all_employees"
            }
        }
    ]

    print(f"Adding {len(policies)} HR policies to knowledge base...")
    for policy in policies:
        rag.add_texts([policy["text"]], [policy["metadata"]])

    print(f"✓ Successfully added {len(policies)} policies")
    return len(policies)


def ask_hr_question(rag: RAGPipeline, question: str, employee_id: str = None):
    """Ask HR policy question"""

    print("\n" + "=" * 70)
    print(f"Employee Question: {question}")
    print("=" * 70)

    session_id = f"employee_{employee_id}" if employee_id else None

    result = rag.query(
        question=question,
        k=2,  # Get top 2 relevant policy sections
        return_sources=True,
        session_id=session_id
    )

    print(f"\nHR Assistant Answer:\n{result['answer']}\n")

    if result.get('source_documents'):
        print("Policy References:")
        for i, doc in enumerate(result['source_documents'], 1):
            metadata = doc.metadata
            print(f"  [{i}] {metadata.get('policy_type', 'Policy')}, "
                  f"Version: {metadata.get('version', 'N/A')}, "
                  f"Updated: {metadata.get('last_updated', 'N/A')}")

    print("=" * 70)

    return result


def demo_hr_assistant():
    """Run HR assistant demo"""

    print("\n" + "=" * 70)
    print("HR POLICY ASSISTANT - RAG DEMO")
    print("=" * 70)

    rag, db = setup_hr_assistant()

    # Add policies
    add_hr_policies(rag)

    # Employee questions
    questions = [
        "Can I work from home? What are the requirements?",
        "What health insurance options are available?",
        "How much PTO do I get after 4 years?",
        "Does the company pay for professional certifications?",
        "What's the meal reimbursement limit for client dinners?",
    ]

    print("\n" + "=" * 70)
    print("EMPLOYEE QUERIES")
    print("=" * 70)

    for i, question in enumerate(questions, 1):
        ask_hr_question(rag, question, employee_id=f"EMP{i:03d}")

    # Analytics
    print("\n" + "=" * 70)
    print("USAGE ANALYTICS")
    print("=" * 70)

    stats = db.get_query_stats()
    print(f"\nPolicy Queries:")
    print(f"  Total questions: {stats.get('total_queries', 0)}")
    print(f"  Average response time: {stats.get('average_duration_ms', 0):.2f}ms")

    recent = db.get_query_history(collection_name="hr_policies_2025", limit=5)
    print(f"\nRecent Questions:")
    for q in recent:
        print(f"  - \"{q['query'][:55]}...\"")

    print("\n" + "=" * 70)


if __name__ == "__main__":
    demo_hr_assistant()
