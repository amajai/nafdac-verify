import requests
from bs4 import BeautifulSoup
from langchain_core.tools import tool
import os
from dotenv import load_dotenv

load_dotenv()
@tool
def get_nafdac_product_details(nafdac_number: str) -> str:
    """
    Verify a NAFDAC product registration by querying the official NAFDAC website.
    
    Args:
        nafdac_number (str): The NAFDAC registration number to verify
        
    Returns:
        str: Status message indicating if the product was found or not, along with any available details
    """
    session = requests.Session()
    
    # Get CSRF token and maintain session
    base_url = "https://registration.nafdac.gov.ng"
    home_resp = session.get(base_url)
    soup = BeautifulSoup(home_resp.text, "html.parser")
    token = soup.find("input", {"name": "__RequestVerificationToken"})

    if not token:
        print("❌ Token not found.")
        return
    
    csrf_token = token.get("value")

    # Post form with valid CSRF
    post_url = base_url + "/Home/VerifyProduct"
    headers = {
        "Referer": base_url,
        "Content-Type": "application/x-www-form-urlencoded",
    }

    data = {
        "__RequestVerificationToken": csrf_token,
        "CertificateNumber": nafdac_number
    }

    post_resp = session.post(post_url, data=data, headers=headers)

    # Parse response
    soup = BeautifulSoup(post_resp.text, "html.parser")
    modal = soup.find("div", class_="modal-content")

    tags = modal.select('span')
    tag_texts = [tag.get_text(strip=True) for tag in tags if tag]
    result = '\n'.join(tag_texts)
    result = 'Status: '+ result
    return result

@tool
def send_email_via_webhook(to: str, subject: str, html_body: str):
    """
    Send an email via Zapier webhook.
    
    Args:
        to (str): The recipient email address
        subject (str): The email subject line
        html_body (str): The HTML content of the email body
        
    Returns:
        str: Status message indicating webhook response and HTTP status code
    """
    webhook_url = os.getenv("WEBHOOK_URL")

    payload = {
        "to": to,
        "subject": subject,
        "html_body": html_body
    }
    r = requests.post(webhook_url, json=payload)
    return f"Webhook sent, status: {r.status_code}"

if __name__ == "__main__":
    nafdac_code = "D1-s"
    details = get_nafdac_product_details.invoke({"nafdac_number": nafdac_code})

    print(details)
