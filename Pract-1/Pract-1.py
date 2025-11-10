import re
from email.parser import Parser

# --- Sample email header ---
sample_header = """\
From: mancode135@gmail.com
To: adityatilekar.sae.comp@gmail.com
Subject: Test Email
Date: Wed, 25 Sep 2025 10:30:00 +0530
Received: from mail.example.com (mail.example.com [192.168.1.10])
    by mx.google.com with ESMTP id abc123
    for <receiver@example.com>; Wed, 25 Sep 2025 10:30:00 +0530
Received: from smtp.example.org (smtp.example.org [203.0.113.5])
    by mail.example.com with ESMTP id xyz789
    for <receiver@example.com>; Wed, 25 Sep 2025 10:29:50 +0530
"""

# --- Parse header ---
parser = Parser()
msg = parser.parsestr(sample_header)

# --- Basic Info ---
print("=" * 60)
print("📧 EMAIL HEADER ANALYSIS")
print("=" * 60)
print(f"From        : {msg['From']}")
print(f"To          : {msg['To']}")
print(f"Subject     : {msg['Subject']}")
print(f"Date        : {msg['Date']}")
print("=" * 60)

# --- Extract Received Headers ---
received_headers = msg.get_all('Received', [])
print("\n📍 EMAIL PATH TRACE (Received Headers)")
print("-" * 60)
if received_headers:
    for i, header in enumerate(received_headers, start=1):
        print(f"Hop {i}:")
        print(header.strip())
        print("-" * 60)
else:
    print("No Received headers found.")

# --- Extract IP Addresses from all Received headers ---
print("\n🌐 EXTRACTED IP ADDRESSES")
print("-" * 60)
ip_pattern = r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b'
all_ips = []
for header in received_headers:
    ips = re.findall(ip_pattern, header)
    for ip in ips:
        if ip not in all_ips:
            all_ips.append(ip)
            print(f"Found IP: {ip}")
if not all_ips:
    print("No IP addresses found.")
print("-" * 60)

# --- Extract Mail Server Domains ---
print("\n🏢 MAIL SERVER DOMAINS")
print("-" * 60)
domain_pattern = r'from\s+([\w\.-]+\.\w+)'
all_domains = []
for header in received_headers:
    domains = re.findall(domain_pattern, header)
    for domain in domains:
        if domain not in all_domains:
            all_domains.append(domain)
            print(f"Server: {domain}")
if not all_domains:
    print("No mail server domains found.")
print("-" * 60)

# --- Probable Origin IP ---
if all_ips:
    print("\n📍 PROBABLE ORIGIN (FIRST SENDER) IP ADDRESS")
    print("-" * 60)
    print(f"Likely origin IP: {all_ips[-1]} (first server in chain)")
else:
    print("\nNo origin IP detected.")
print("=" * 60)
print("✅ HEADER ANALYSIS COMPLETE")
print("=" * 60)
