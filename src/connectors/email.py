"""Email connector for IMAP and SMTP."""

import email
import smtplib
import ssl
from datetime import datetime, timedelta
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import parseaddr
from email.header import decode_header
from typing import List, Optional, Dict, Any
import imaplib
from imapclient import IMAPClient

from src.config import config


class EmailMessage:
    """Represents an email message."""

    def __init__(
        self,
        message_id: str,
        subject: str,
        sender: str,
        sender_name: str,
        recipients: List[str],
        body_preview: str,
        received_at: datetime,
        is_read: bool = False,
        is_starred: bool = False,
        labels: List[str] = None,
    ):
        self.message_id = message_id
        self.subject = subject
        self.sender = sender
        self.sender_name = sender_name
        self.recipients = recipients
        self.body_preview = body_preview
        self.received_at = received_at
        self.is_read = is_read
        self.is_starred = is_starred
        self.labels = labels or []

    def __repr__(self):
        return f"<EmailMessage(subject='{self.subject}', from='{self.sender}')>"


class EmailConnector:
    """Connector for email via IMAP and SMTP."""

    def __init__(self):
        """Initialize email connector with config settings."""
        self.imap_host = config.IMAP_HOST
        self.imap_port = config.IMAP_PORT
        self.imap_username = config.IMAP_USERNAME
        self.imap_password = config.IMAP_PASSWORD
        self.imap_use_ssl = config.IMAP_USE_SSL

        self.smtp_host = config.SMTP_HOST
        self.smtp_port = config.SMTP_PORT
        self.smtp_username = config.SMTP_USERNAME
        self.smtp_password = config.SMTP_PASSWORD
        self.smtp_use_tls = config.SMTP_USE_TLS
        self.smtp_from_name = config.SMTP_FROM_NAME
        self.smtp_from_email = getattr(config, 'SMTP_FROM_EMAIL', None)

        self._imap_client: Optional[IMAPClient] = None

    def connect_imap(self) -> IMAPClient:
        """Connect to IMAP server.

        Returns:
            IMAPClient instance

        Raises:
            Exception: If connection fails
        """
        try:
            self._imap_client = IMAPClient(
                self.imap_host,
                port=self.imap_port,
                ssl=self.imap_use_ssl,
                timeout=30
            )
            self._imap_client.login(self.imap_username, self.imap_password)
            print(f"✅ Connected to IMAP: {self.imap_host}")
            return self._imap_client
        except Exception as e:
            print(f"❌ IMAP connection failed: {e}")
            raise

    def disconnect_imap(self):
        """Disconnect from IMAP server."""
        if self._imap_client:
            try:
                self._imap_client.logout()
                print("✅ Disconnected from IMAP")
            except Exception as e:
                print(f"⚠️  IMAP disconnect warning: {e}")
            finally:
                self._imap_client = None

    def _decode_mime_header(self, header_value: str) -> str:
        """Decode MIME-encoded email header (e.g., subject, sender name).
        
        Args:
            header_value: Raw header value that may be MIME-encoded
            
        Returns:
            Decoded string
        """
        if not header_value:
            return ""
        
        try:
            decoded_parts = decode_header(header_value)
            decoded_string = ""
            
            for part, encoding in decoded_parts:
                if isinstance(part, bytes):
                    if encoding:
                        decoded_string += part.decode(encoding)
                    else:
                        # Try UTF-8, fallback to latin-1
                        try:
                            decoded_string += part.decode('utf-8')
                        except:
                            decoded_string += part.decode('latin-1', errors='ignore')
                else:
                    decoded_string += part
            
            return decoded_string
        except Exception as e:
            print(f"⚠️  Failed to decode header: {e}")
            return header_value

    def fetch_recent_emails(
        self,
        hours: int = 24,
        folder: str = "INBOX",
        limit: int = 50,
        unread_only: bool = False
    ) -> List[EmailMessage]:
        """Fetch recent emails from IMAP server.

        Args:
            hours: Number of hours to look back
            folder: IMAP folder to read from
            limit: Maximum number of emails to fetch
            unread_only: If True, only fetch unread emails

        Returns:
            List of EmailMessage objects
        """
        messages = []

        try:
            client = self.connect_imap()
            client.select_folder(folder, readonly=True)

            # Build search criteria
            # Note: Some IMAP servers (like UDAG) don't support SINCE well
            # So we'll fetch recent messages and filter by date in Python
            criteria = []
            
            if unread_only:
                criteria.append('UNSEEN')
            
            if not criteria:
                criteria = ['ALL']

            # Search for messages
            message_ids = client.search(criteria)

            if not message_ids:
                print(f"📭 No emails found")
                return messages

            # Fetch most recent messages (up to limit * 3 for filtering)
            message_ids = list(message_ids)[-(limit * 3):]

            # Fetch message data
            response = client.fetch(message_ids, ['RFC822', 'FLAGS'])

            # Filter by time after fetching
            since_date = datetime.now() - timedelta(hours=hours)
            
            for msg_id, data in response.items():
                try:
                    msg = email.message_from_bytes(data[b'RFC822'])

                    # Parse sender
                    sender_name, sender_email = parseaddr(msg.get('From', ''))
                    if not sender_email:
                        sender_email = msg.get('From', '')
                    
                    # Decode sender name
                    sender_name = self._decode_mime_header(sender_name) if sender_name else sender_email

                    # Parse recipients
                    recipients = []
                    for to_addr in msg.get_all('To', []):
                        _, addr = parseaddr(to_addr)
                        if addr:
                            recipients.append(addr)

                    # Get body preview
                    body_preview = self._extract_body_preview(msg)

                    # Parse date
                    date_str = msg.get('Date', '')
                    received_at = email.utils.parsedate_to_datetime(date_str) if date_str else datetime.now()

                    # Filter by date (handle timezone-naive dates)
                    try:
                        # Make both timezone-naive for comparison
                        received_naive = received_at.replace(tzinfo=None) if received_at.tzinfo else received_at
                        since_naive = since_date.replace(tzinfo=None) if since_date.tzinfo else since_date
                        
                        if received_naive < since_naive:
                            continue
                    except:
                        # If date comparison fails, include the email
                        pass
                    
                    # Stop if we have enough messages
                    if len(messages) >= limit:
                        break

                    # Check flags
                    flags = data[b'FLAGS']
                    is_read = b'\\Seen' in flags
                    is_starred = b'\\Flagged' in flags
                    
                    # Decode subject
                    raw_subject = msg.get('Subject', '(No Subject)')
                    decoded_subject = self._decode_mime_header(raw_subject)

                    email_msg = EmailMessage(
                        message_id=msg.get('Message-ID', str(msg_id)),
                        subject=decoded_subject,
                        sender=sender_email,
                        sender_name=sender_name,
                        recipients=recipients,
                        body_preview=body_preview,
                        received_at=received_at,
                        is_read=is_read,
                        is_starred=is_starred,
                    )

                    messages.append(email_msg)

                except Exception as e:
                    print(f"⚠️  Error parsing message {msg_id}: {e}")
                    continue

            print(f"📬 Fetched {len(messages)} emails from {folder}")

        except Exception as e:
            print(f"❌ Error fetching emails: {e}")
            raise
        finally:
            self.disconnect_imap()

        return messages

    def _extract_body_preview(self, msg: email.message.Message, max_length: int = 200) -> str:
        """Extract preview text from email body.

        Args:
            msg: Email message object
            max_length: Maximum length of preview

        Returns:
            Body preview text
        """
        body = ""

        try:
            # Try to get plain text body
            if msg.is_multipart():
                for part in msg.walk():
                    content_type = part.get_content_type()
                    if content_type == "text/plain":
                        payload = part.get_payload(decode=True)
                        if payload:
                            body = payload.decode('utf-8', errors='ignore')
                            break
            else:
                payload = msg.get_payload(decode=True)
                if payload:
                    body = payload.decode('utf-8', errors='ignore')

            # Clean and truncate
            body = body.strip().replace('\r\n', ' ').replace('\n', ' ')
            if len(body) > max_length:
                body = body[:max_length] + "..."

        except Exception as e:
            print(f"⚠️  Error extracting body: {e}")
            body = "(Preview unavailable)"

        return body

    def send_email(
        self,
        to: str,
        subject: str,
        html_body: str,
        text_body: Optional[str] = None,
        cc: Optional[List[str]] = None,
        bcc: Optional[List[str]] = None,
    ) -> bool:
        """Send an email via SMTP.

        Args:
            to: Recipient email address
            subject: Email subject
            html_body: HTML email body
            text_body: Plain text email body (optional fallback)
            cc: CC recipients
            bcc: BCC recipients

        Returns:
            True if sent successfully, False otherwise
        """
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            # Use custom from email if specified, otherwise construct from username
            if self.smtp_from_email:
                from_addr = self.smtp_from_email
            else:
                from_addr = self.smtp_username if '@' in self.smtp_username else f"{self.smtp_username}@udag.de"
            msg['From'] = f"{self.smtp_from_name} <{from_addr}>"
            msg['To'] = to

            if cc:
                msg['Cc'] = ', '.join(cc)

            # Attach text and HTML parts
            if text_body:
                msg.attach(MIMEText(text_body, 'plain', 'utf-8'))
            msg.attach(MIMEText(html_body, 'html', 'utf-8'))

            # Build recipient list
            recipients = [to]
            if cc:
                recipients.extend(cc)
            if bcc:
                recipients.extend(bcc)

            # Send via SMTP
            context = ssl.create_default_context()

            # Determine envelope sender
            envelope_from = self.smtp_from_email if self.smtp_from_email else from_addr
            
            if self.smtp_use_tls:
                # Use STARTTLS (port 587 typical)
                with smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=30) as server:
                    server.starttls(context=context)
                    server.login(self.smtp_username, self.smtp_password)
                    server.sendmail(envelope_from, recipients, msg.as_string())
            elif self.smtp_port == 465:
                # Use implicit SSL (port 465)
                with smtplib.SMTP_SSL(self.smtp_host, self.smtp_port, context=context, timeout=30) as server:
                    server.login(self.smtp_username, self.smtp_password)
                    server.sendmail(envelope_from, recipients, msg.as_string())
            else:
                # Use plain SMTP (port 25 typical) - no encryption
                with smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=30) as server:
                    server.login(self.smtp_username, self.smtp_password)
                    server.sendmail(envelope_from, recipients, msg.as_string())

            print(f"✅ Email sent to {to}")
            return True

        except Exception as e:
            print(f"❌ Failed to send email: {e}")
            return False

    def test_connection(self) -> Dict[str, Any]:
        """Test IMAP and SMTP connections.

        Returns:
            Dict with connection test results
        """
        results = {
            'imap': {'success': False, 'error': None},
            'smtp': {'success': False, 'error': None}
        }

        # Test IMAP
        try:
            client = self.connect_imap()
            folders = client.list_folders()
            results['imap']['success'] = True
            results['imap']['folders'] = [f[2] for f in folders]
            self.disconnect_imap()
        except Exception as e:
            results['imap']['error'] = str(e)

        # Test SMTP
        try:
            context = ssl.create_default_context()
            if self.smtp_use_tls:
                # STARTTLS (port 587)
                with smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=30) as server:
                    server.starttls(context=context)
                    server.login(self.smtp_username, self.smtp_password)
                    results['smtp']['success'] = True
            elif self.smtp_port == 465:
                # Implicit SSL (port 465)
                with smtplib.SMTP_SSL(self.smtp_host, self.smtp_port, context=context, timeout=30) as server:
                    server.login(self.smtp_username, self.smtp_password)
                    results['smtp']['success'] = True
            else:
                # Plain SMTP (port 25) - no encryption
                with smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=30) as server:
                    server.login(self.smtp_username, self.smtp_password)
                    results['smtp']['success'] = True
        except Exception as e:
            results['smtp']['error'] = str(e)

        return results


