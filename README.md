# Gmail Email Guesser

A Python tool that generates and sends emails to guessed email addresses based on common corporate email patterns. Perfect for outreach campaigns when you know someone's name and company but not their exact email address.

## Features

- **Single Email Format Selection**: Choose a specific email format to send to (new feature!)
- **Batch Email Sending**: Send to multiple guessed email formats at once
- **Gmail API Integration**: Secure authentication and sending through Gmail
- **Smart Email Pattern Generation**: Creates common corporate email patterns
- **Interactive CLI**: User-friendly command-line interface

## Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Gmail API Setup**:
   - Go to the [Google Cloud Console](https://console.cloud.google.com/)
   - Create a new project or select an existing one
   - Enable the Gmail API
   - Create credentials (OAuth 2.0 Client ID)
   - Download the credentials file and save it as `credentials.json` in this directory

3. **First Run Authentication**:
   - Run any script for the first time
   - You'll be prompted to authenticate with Google
   - A browser window will open for OAuth consent
   - After successful authentication, a `token.pickle` file will be created

## Usage

### Option 1: Single Email Format Selection (Recommended)

When you know a company uses a specific email format (e.g., "first initial + last name"), you can select just that format:

```bash
python email_guesser.py
```

Choose option `1` for single email format, then select from the generated patterns:

```
Available email formats:
   1. john.smith@techcorp.com                - first.last (most common)
   2. johnsmith@techcorp.com                 - firstlast
   3. jsmith@techcorp.com                    - first initial + last name
   4. johnS@techcorp.com                     - first name + last initial
   5. john.s@techcorp.com                    - first.last_initial
   ...

Select email format (1-15): 3
```

### Option 2: Batch Sending (Original Behavior)

Send to all generated email formats:

```bash
python email_guesser.py
```

Choose option `2` to send to all possible email variations.

### Option 3: Hackathon Outreach Script

Pre-configured script for hackathon sponsorship outreach:

```bash
python send.py
```

This script includes both single format selection and batch sending modes.

### Option 4: Custom Script Example

```bash
python example_single_format.py
```

Demonstrates how to use the single email format selection programmatically.

## Email Patterns Generated

The tool generates various common corporate email patterns:

| Pattern | Example | Description |
|---------|---------|-------------|
| `first.last` | john.smith@company.com | Most common format |
| `firstlast` | johnsmith@company.com | No separator |
| `first_initial + last` | jsmith@company.com | First initial + full last name |
| `first + last_initial` | johns@company.com | Full first + last initial |
| `first.last_initial` | john.s@company.com | First name + last initial with dot |
| `first_initial.last` | j.smith@company.com | First initial + last name with dot |
| `last.first` | smith.john@company.com | Reversed order with dot |
| `lastfirst` | smithjohn@company.com | Reversed, no separator |
| `first_last` | john_smith@company.com | Underscore separator |
| `last_first` | smith_john@company.com | Reversed with underscore |

The tool also tries multiple domain extensions (.com, .org, .net) for each pattern.

## File Structure

```
gmail/
├── email_guesser.py      # Main EmailGuesser class
├── send.py               # Hackathon outreach script  
├── example_single_format.py  # Example usage script
├── credentials.json      # Gmail API credentials (you provide)
├── token.pickle         # Auto-generated auth token
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## Key Methods

### `EmailGuesser.send_to_single_email()`
Allows user to select a specific email format from generated patterns.

**Parameters:**
- `full_name`: Person's full name (e.g., "John Smith")
- `company`: Company name (e.g., "TechCorp") 
- `subject`: Email subject line
- `body`: Email body content

**Returns:** `(email_address, success_boolean)`

### `EmailGuesser.send_to_guessed_emails()` 
Sends to all generated email patterns (original behavior).

**Parameters:** Same as above
**Returns:** List of `(email_address, success_boolean)` tuples

## Best Practices

1. **Use Single Format When Possible**: If you know a company's email format, use the single selection option to avoid spamming multiple addresses
2. **Personalize Your Messages**: Always customize the email body for the recipient
3. **Respect Rate Limits**: Gmail has sending limits - don't send too many emails too quickly
4. **Test First**: Try sending to yourself first to verify everything works
5. **Follow CAN-SPAM**: Ensure your outreach complies with email regulations

## Security Notes

- Your `credentials.json` and `token.pickle` files contain sensitive authentication data
- Never commit these files to version control
- The tool only sends emails from your authenticated Gmail account
- All API calls use secure OAuth 2.0 authentication

## Troubleshooting

**"credentials.json not found"**
- Download OAuth 2.0 credentials from Google Cloud Console
- Save the file as `credentials.json` in the project directory

**"Authentication failed"**
- Delete `token.pickle` and re-run the script
- Check that Gmail API is enabled in your Google Cloud project
- Verify your OAuth consent screen is configured

**"Failed to send email"**
- Check your internet connection
- Verify the recipient email format is valid
- Ensure you haven't exceeded Gmail's sending limits

## Contributing

Feel free to submit issues and enhancement requests!

## License

This project is for educational and personal use. Please use responsibly and in compliance with applicable laws and Gmail's terms of service.