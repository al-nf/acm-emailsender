#!/usr/bin/env python3

import os
import re
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import base64
from typing import List, Tuple
import pickle

from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

SCOPES = ['https://www.googleapis.com/auth/gmail.send']

class EmailGuesser:
    def __init__(self, credentials_file='credentials.json'):
        self.credentials_file = credentials_file
        self.service = None
        self.authenticate()

    def authenticate(self):
        """Authenticate with Gmail API"""
        creds = None
        token_file = 'token.pickle'

        if os.path.exists(token_file):
            with open(token_file, 'rb') as token:
                creds = pickle.load(token)

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_file, SCOPES)
                creds = flow.run_local_server(port=0)

            with open(token_file, 'wb') as token:
                pickle.dump(creds, token)

        self.service = build('gmail', 'v1', credentials=creds)
        print("Gmail API authentication successful")

    def clean_name(self, name: str) -> str:
        """Clean and normalize name for email generation"""
        name = re.sub(r'[^a-zA-Z\s]', '', name.lower().strip())
        return name

    def clean_company(self, company: str) -> str:
        """Clean company name for domain generation"""
        company = re.sub(r'\b(inc|llc|ltd|corp|corporation|company|co)\b', '', company.lower())
        company = re.sub(r'[^a-zA-Z0-9]', '', company.strip())
        return company

    def generate_email_patterns(self, first_name: str, last_name: str, company: str) -> List[Tuple[str, str]]:
        """Generate common email patterns with descriptions"""
        first = self.clean_name(first_name)
        last = self.clean_name(last_name)
        domain = self.clean_company(company)

        if not first or not last or not domain:
            print("Warning: Invalid name or company provided")
            return []

        patterns = [
            (f"{first}.{last}@{domain}.com", "first.last (most common)"),
            (f"{first}{last}@{domain}.com", "firstlast"),
            (f"{first[0]}{last}@{domain}.com", "first initial + last name"),
            (f"{first}{last[0]}@{domain}.com", "first name + last initial"),
            (f"{first}.{last[0]}@{domain}.com", "first.last_initial"),
            (f"{first[0]}.{last}@{domain}.com", "first_initial.last"),
            (f"{last}.{first}@{domain}.com", "last.first"),
            (f"{last}{first}@{domain}.com", "lastfirst"),
            (f"{first}_{last}@{domain}.com", "first_last"),
            (f"{last}_{first}@{domain}.com", "last_first"),
        ]

        domain_variations = [f"{domain}.com", f"{domain}.org", f"{domain}.net"]
        extended_patterns = []

        base_patterns = [
            (f"{first}.{last}", "first.last"),
            (f"{first}{last}", "firstlast"),
            (f"{first[0]}{last}", "first initial + last name"),
            (f"{first}.{last[0]}", "first.last_initial"),
            (f"{first[0]}.{last}", "first_initial.last"),
        ]

        for pattern, desc in base_patterns:
            for domain_var in domain_variations:
                if domain_var != f"{domain}.com":  # Avoid duplicates
                    extended_patterns.append((f"{pattern}@{domain_var}", f"{desc} ({domain_var.split('.')[-1]})"))

        all_patterns = patterns + extended_patterns
        unique_patterns = []
        seen = set()

        for pattern, desc in all_patterns:
            if pattern not in seen:
                unique_patterns.append((pattern, desc))
                seen.add(pattern)

        return unique_patterns

    def create_email_message(self, to_email: str, subject: str, body: str, sender_email: str) -> dict:
        message = MIMEMultipart()
        message['to'] = to_email
        message['from'] = sender_email
        message['subject'] = subject

        message.attach(MIMEText(body, 'plain'))

        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')

        return {'raw': raw_message}

    def send_email(self, to_email: str, subject: str, body: str, sender_email: str = 'me') -> bool:
        try:
            message = self.create_email_message(to_email, subject, body, sender_email)

            self.service.users().messages().send(
                userId='me', body=message).execute()

            print(f"Sent to {to_email}")
            return True

        except HttpError:
            print(f"Failed: {to_email}")
            return False
        except Exception:
            print(f"Error: {to_email}")
            return False

    def send_to_single_email(self, full_name: str, company: str, subject: str, body: str) -> Tuple[str, bool]:
        """Allow user to select a single email format to send to"""
        name_parts = full_name.strip().split()
        if len(name_parts) < 2:
            print("Please provide both first and last name")
            return ("", False)

        first_name = name_parts[0]
        last_name = name_parts[-1]

        print("\nGenerating email patterns for:")
        print(f"   Name: {first_name} {last_name}")
        print(f"   Company: {company}")

        email_patterns = self.generate_email_patterns(first_name, last_name, company)

        if not email_patterns:
            print("No valid email patterns could be generated")
            return ("", False)

        print("\nAvailable email formats:")
        for i, (email, desc) in enumerate(email_patterns, 1):
            print(f"   {i}. {email:<40} - {desc}")

        while True:
            try:
                choice = input(f"\nSelect email format (1-{len(email_patterns)}): ").strip()
                choice_num = int(choice)
                if 1 <= choice_num <= len(email_patterns):
                    selected_email, selected_desc = email_patterns[choice_num - 1]
                    break
                else:
                    print(f"Please enter a number between 1 and {len(email_patterns)}")
            except ValueError:
                print("Please enter a valid number")

        print(f"\nSelected email: {selected_email} ({selected_desc})")
        confirm = input("Proceed with sending? (y/N): ").lower().strip()

        if confirm != 'y':
            print("Email sending cancelled")
            return (selected_email, False)

        print(f"\nSending to: {selected_email}")
        success = self.send_email(selected_email, subject, body)

        if success:
            print("Email sent successfully!")
        else:
            print("Failed to send email")

        return (selected_email, success)

    def send_to_guessed_emails(self, full_name: str, company: str, subject: str, body: str) -> List[Tuple[str, bool]]:
        name_parts = full_name.strip().split()
        if len(name_parts) < 2:
            print("Please provide both first and last name")
            return []

        first_name = name_parts[0]
        last_name = name_parts[-1]

        print("\nGenerating email patterns for:")
        print(f"   Name: {first_name} {last_name}")
        print(f"   Company: {company}")

        email_patterns = self.generate_email_patterns(first_name, last_name, company)

        if not email_patterns:
            print("No valid email patterns could be generated")
            return []

        print(f"\nGenerated {len(email_patterns)} email patterns:")
        for i, (email, desc) in enumerate(email_patterns, 1):
            print(f"   {i}. {email}")

        results = []
        sent_count = 0

        print(f"\nAttempting to send emails to all {len(email_patterns)} patterns...")

        for i, (email, desc) in enumerate(email_patterns):
            print(f"\n[{i+1}/{len(email_patterns)}] Sending to: {email}")

            success = self.send_email(email, subject, body)
            results.append((email, success))

            if success:
                sent_count += 1

        print(f"\nDone: {sent_count} sent, {len(results) - sent_count} failed")

        return results

def get_user_input():
    """Get user input for email details"""
    print("\nPlease provide the following information:")
    full_name = input("Full Name (First Last): ").strip()
    company = input("Company Name: ").strip()

    if not full_name or not company:
        print("Both name and company are required!")
        return None, None, None, None, None

    print("\nSending Mode:")
    print("1. Send to single email format (choose specific format)")
    print("2. Send to all email formats (current behavior)")

    while True:
        mode_choice = input("\nSelect mode (1 or 2): ").strip()
        if mode_choice in ['1', '2']:
            break
        print("Please enter 1 or 2")

    print("\nEmail Details:")
    subject = input("Email Subject: ").strip()
    if not subject:
        subject = f"Hello from {full_name.split()[0]}"

    print("\nEmail Body (press Enter twice when done):")
    body_lines = []
    while True:
        line = input()
        if line == "":
            if body_lines and body_lines[-1] == "":
                break
            body_lines.append(line)
        else:
            body_lines.append(line)

    body = "\n".join(body_lines).strip()
    if not body:
        body = f"Hi there,\n\nThis is {full_name}. I hope this email finds you well.\n\nBest regards,\n{full_name.split()[0]}"

    return full_name, company, mode_choice, subject, body

def handle_single_email_mode(guesser, full_name, company, subject, body):
    """Handle single email format mode"""
    result = guesser.send_to_single_email(full_name, company, subject, body)
    if result[1]:
        print(f"\nEmail sent successfully to: {result[0]}")
    else:
        print(f"\nFailed to send email to: {result[0]}")

def handle_batch_email_mode(guesser, full_name, company, subject, body):
    """Handle batch email sending mode"""
    confirm = input("\nProceed with sending to all formats? (y/N): ").lower().strip()
    if confirm != 'y':
        print("Operation cancelled")
        return

    results = guesser.send_to_guessed_emails(full_name, company, subject, body)
    if results:
        print("\nOperation completed!")

def main():
    print("Email Guesser and Sender")
    print("=" * 40)

    try:
        guesser = EmailGuesser()

        full_name, company, mode_choice, subject, body = get_user_input()
        if not full_name:
            return

        print("\nPreview:")
        print(f"   Target: {full_name} at {company}")
        print(f"   Subject: {subject}")
        print(f"   Body Preview: {body[:100]}{'...' if len(body) > 100 else ''}")

        if mode_choice == '1':
            handle_single_email_mode(guesser, full_name, company, subject, body)
        else:
            handle_batch_email_mode(guesser, full_name, company, subject, body)

    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user")
    except FileNotFoundError:
        print("credentials.json not found. Please ensure Gmail API credentials are set up.")
    except Exception as error:
        print(f"An error occurred: {error}")

if __name__ == "__main__":
    main()
