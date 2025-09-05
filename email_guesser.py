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

    def generate_email_patterns(self, first_name: str, last_name: str, company: str) -> List[str]:
        """Generate common email patterns"""
        first = self.clean_name(first_name)
        last = self.clean_name(last_name)
        domain = self.clean_company(company)

        if not first or not last or not domain:
            print("Warning: Invalid name or company provided")
            return []

        patterns = [
            f"{first}.{last}@{domain}.com",
            f"{first}{last}@{domain}.com",
            f"{first[0]}{last}@{domain}.com",
            f"{first}{last[0]}@{domain}.com",
            f"{first}.{last[0]}@{domain}.com",
            f"{first[0]}.{last}@{domain}.com",
            f"{last}.{first}@{domain}.com",
            f"{last}{first}@{domain}.com",
            f"{first}_{last}@{domain}.com",
            f"{last}_{first}@{domain}.com",
        ]

        domain_variations = [f"{domain}.com", f"{domain}.org", f"{domain}.net"]
        extended_patterns = []

        base_patterns = [
            f"{first}.{last}",
            f"{first}{last}",
            f"{first[0]}{last}",
            f"{first}.{last[0]}",
            f"{first[0]}.{last}",
        ]

        for pattern in base_patterns:
            for domain_var in domain_variations:
                extended_patterns.append(f"{pattern}@{domain_var}")

        all_patterns = patterns + extended_patterns
        unique_patterns = []
        seen = set()

        for pattern in all_patterns:
            if pattern not in seen:
                unique_patterns.append(pattern)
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

            sent_message = self.service.users().messages().send(
                userId='me', body=message).execute()

            print(f"Sent to {to_email}")
            return True

        except HttpError as error:
            print(f"Failed: {to_email}")
            return False
        except Exception as error:
            print(f"Error: {to_email}")
            return False

    def send_to_guessed_emails(self, full_name: str, company: str, subject: str, body: str) -> List[Tuple[str, bool]]:
        name_parts = full_name.strip().split()
        if len(name_parts) < 2:
            print("Please provide both first and last name")
            return []

        first_name = name_parts[0]
        last_name = name_parts[-1]

        print(f"\nGenerating email patterns for:")
        print(f"   Name: {first_name} {last_name}")
        print(f"   Company: {company}")

        email_patterns = self.generate_email_patterns(first_name, last_name, company)

        if not email_patterns:
            print("No valid email patterns could be generated")
            return []

        print(f"\nGenerated {len(email_patterns)} email patterns:")
        for i, email in enumerate(email_patterns, 1):
            print(f"   {i}. {email}")

        results = []
        sent_count = 0

        print(f"\nAttempting to send emails to all {len(email_patterns)} patterns...")

        for i, email in enumerate(email_patterns):
            print(f"\n[{i+1}/{len(email_patterns)}] Sending to: {email}")

            success = self.send_email(email, subject, body)
            results.append((email, success))

            if success:
                sent_count += 1

        print(f"\nDone: {sent_count} sent, {len(results) - sent_count} failed")

        return results

def main():
    print("Email Guesser and Sender")
    print("=" * 40)

    try:
        guesser = EmailGuesser()

        print("\nPlease provide the following information:")
        full_name = input("Full Name (First Last): ").strip()
        company = input("Company Name: ").strip()

        if not full_name or not company:
            print("Both name and company are required!")
            return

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

        print(f"\nPreview:")
        print(f"   Target: {full_name} at {company}")
        print(f"   Subject: {subject}")
        print(f"   Body Preview: {body[:100]}{'...' if len(body) > 100 else ''}")

        confirm = input("\nProceed with sending? (y/N): ").lower().strip()

        if confirm != 'y':
            print("Operation cancelled")
            return

        results = guesser.send_to_guessed_emails(full_name, company, subject, body)

        if results:
            print("\nOperation completed!")

    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user")
    except FileNotFoundError:
        print("credentials.json not found. Please ensure Gmail API credentials are set up.")
    except Exception as error:
        print(f"An error occurred: {error}")

if __name__ == "__main__":
    main()
