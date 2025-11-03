import imaplib
import smtplib

print("Testing IMAP with Sarajevo2025...")
try:
    mail = imaplib.IMAP4_SSL("imap.udag.de", 993)
    mail.login("concept-district-com-0001", "Sarajevo2025")
    print("✅ IMAP SUCCESS!")
    mail.logout()
except Exception as e:
    print(f"❌ IMAP FAILED: {e}")

print("\nTesting SMTP with Sarajevo2025...")
try:
    server = smtplib.SMTP("smtp.udag.de", 25, timeout=10)
    server.login("concept-district-com-0001", "Sarajevo2025")
    print("✅ SMTP SUCCESS!")
    server.quit()
except Exception as e:
    print(f"❌ SMTP FAILED: {e}")

print("\nTrying old password Sarajevo2019 (just to verify)...")
try:
    mail = imaplib.IMAP4_SSL("imap.udag.de", 993)
    mail.login("concept-district-com-0001", "Sarajevo2019")
    print("⚠️  OLD PASSWORD STILL WORKS!")
    mail.logout()
except Exception as e:
    print(f"❌ OLD PASSWORD FAILED: {e}")
