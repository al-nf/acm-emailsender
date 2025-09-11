#!/usr/bin/env python3
"""
Simple Hackathon Outreach Email Generator

Fill in a few details and automatically send personalized hackathon sponsorship emails.
"""

from email_guesser import EmailGuesser
import os

def main():
    print("Hackathon Outreach Email Generator")
    print("=" * 50)

    if os.path.exists('token.pickle'):
        reauth = input("\nRe-authenticate with Gmail? (y/N): ").lower().strip()
        if reauth == 'y':
            os.remove('token.pickle')
            print("Cleared authentication. You'll be prompted to sign in again.")

    print("\nYour Information:")
    sender_name = input("Your name: ").strip()

    print("\nRecipient Information:")
    recipient_first_name = input("Recipient's first name: ").strip()
    company = input("Company: ").strip()

    print("\nSending Mode:")
    print("1. Send to single email format (choose specific format)")
    print("2. Send to all email formats (try multiple variations)")

    while True:
        mode_choice = input("\nSelect mode (1 or 2): ").strip()
        if mode_choice in ['1', '2']:
            break
        print("Please enter 1 or 2")

    email_body = f"""Hello {recipient_first_name},

I'm {sender_name}, a student from Santa Clara University, and I'm reaching out on behalf of its largest computing club, ACM, as we prepare for our annual Hack for Humanity. We'd love to collaborate with {company} to make our largest hackathon of the year a success.

Hack for Humanity is a social good hackathon that brings students from across disciplines to create a project within 24 hours.

We hope that this event could be a unique opportunity for {company} when it comes to recruiting, visibility, and collaboration with passionate students. Please let me know if you'd be interested in discussing further, thanks!

Regards,
{sender_name}"""

    print("\nEmail Preview:")
    print("=" * 40)
    print(email_body)
    print("=" * 40)

    send_choice = input("\nSend this email? (y/N): ").lower().strip()
    if send_choice != 'y':
        print("Email not sent. Goodbye!")
        return

    full_name = input(f"Enter {recipient_first_name}'s full name (e.g., {recipient_first_name} Johnson): ").strip()
    if not full_name:
        print("Full name is required to send email")
        return

    try:
        subject = "Partnership Opportunity - Hack for Humanity at Santa Clara University"

        print(f"\nPreparing to send to: {full_name} at {company}")

        guesser = EmailGuesser()

        if mode_choice == '1':
            result = guesser.send_to_single_email(full_name, company, subject, email_body)
            if result[1]:
                print(f"\nEmail sent successfully to: {result[0]}")
            else:
                print(f"\nFailed to send email to: {result[0]}")
        else:
            results = guesser.send_to_guessed_emails(
                full_name=full_name,
                company=company,
                subject=subject,
                body=email_body
            )
            print(f"\nDone! {len([r for r in results if r[1]])} emails sent")

    except Exception as e:
        print(f"Error sending email: {e}")

if __name__ == "__main__":
    main()
