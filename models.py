from typing import TypedDict, Literal
from pydantic import BaseModel, Field

class SafetyAnalysis(BaseModel):
    """Structured safety analysis"""
    risk_level: Literal["LOW", "MODERATE", "CRITICAL"] = Field(description="Risk classification")
    safety_recommendations: str = Field(description="Safety recommendations for the user")
    usage_guidelines: str = Field(description="Usage guidelines if applicable")
    red_flags: str = Field(description="Any red flags or warnings")
    next_steps: str = Field(description="Recommended next steps for the user")


class ProductDetails(SafetyAnalysis):
    """Structured product information"""
    product_name: str = Field(description="Product name or 'Not Found'")
    product_category: str = Field(description="Product category or 'Unknown'")
    manufacturer: str = Field(description="Manufacturer name or 'Unknown'")
    date_approved: str = Field(description="NAFDAC approval date or 'Unknown'")
    expiry_date: str = Field(description="Product expiry date or 'Unknown'")
    nafdac_no: str = Field(description="NAFDAC Number or 'Unknown'")
    category: str = Field(description="Product category or 'Unknown'")
    status: Literal["Valid", "Expired", "Unregistered", "Not Valid"] = Field(description="Product status")


class ReportDetails(BaseModel):
    """Report details"""
    reporter_name: str = Field(description="Full name of the reporter")
    reporter_email: str = Field(description="Email of the reporter")
    reporter_contact: str = Field(description="Contact number of the reporter")
    reporter_location: str = Field(description="Location of the reporter")
    purchase_location: str = Field(description="Purchase location of the product")
    adverse_effects: str = Field(description="Product adverse effects if available")


class State(TypedDict):
    user_input: str
    nafdac_number: str
    nafdac_product_info: str
    product_details: ProductDetails
    risk_level: str
    product_confirmation: str
    user_wants_to_report: bool
    reporting_guidance: str
    reporter_details: ReportDetails
    nafdac_report: str
    nafdac_report_subject: str
    user_wants_to_send: bool
    report_sent: bool
    send_result: str
    email_sent_to: str
    report_generated: bool
    