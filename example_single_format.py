#!/usr/bin/env python3
"""
Example script demonstrating single email format selection

This script shows how to use the EmailGuesser to send an email to a single,
user-selected email format instead of trying all possible formats.
"""

from email_guesser import EmailGuesser

def main():
    print("Single Email Format Example")
    print("=" * 40)

    # Example data - you would typically get this from user input
    full_name = "John Smith"
    company = "TechCorp"
    subject = "Partnership Opportunity"
    body = """Hello John,

I hope this email finds you well. I'm reaching out to discuss a potential partnership opportunity between our organizations.

Best regards,
Alice Johnson"""

    print(f"Target: {full_name} at {company}")
    print(f"Subject: {subject}")
    print("Body preview:", body[:50] + "..." if len(body) > 50 else body)

    try:
        # Initialize the email guesser
        guesser = EmailGuesser()

        # Use the single email format method
        # This will show all possible formats and let the user choose one
        result = guesser.send_to_single_email(
            full_name=full_name,
            company=company,
            subject=subject,
            body=body
        )

        email_address, success = result

        if success:
            print(f"\n✅ Successfully sent email to: {email_address}")
        else:
            print(f"\n❌ Failed to send email to: {email_address}")

    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user")
    except FileNotFoundError:
        print("\n❌ credentials.json not found. Please ensure Gmail API credentials are set up.")
    except Exception as e:
        print(f"\n❌ An error occurred: {e}")

if __name__ == "__main__":
    main()
