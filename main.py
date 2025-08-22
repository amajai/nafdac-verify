from langgraph.graph import StateGraph, END
from langgraph.prebuilt import create_react_agent
from langgraph.types import interrupt
from langgraph.checkpoint.memory import MemorySaver
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain.chat_models import init_chat_model
from tools import get_nafdac_product_details, send_email_via_webhook
from models import State, ProductDetails
from langchain_core.prompts import ChatPromptTemplate
import markdown

from prompts import (
    NAFDAC_INFO_RETRIEVAL_PROMPT, 
    SAFETY_ANALYSIS_PROMPT,
    REPORT_GENERATION_PROMPT,
    PRODUCT_CONFIRMATION_PROMPT,
    CRITICAL_REPORTING_PROMPT,
    MODERATE_REPORTING_PROMPT,
    SEND_REPORT_CONFIRMATION_PROMPT,
    REPORTER_NAME_PROMPT,
    REPORTER_EMAIL_PROMPT,
    REPORTER_CONTACT_PROMPT,
    REPORTER_LOCATION_PROMPT,
    PURCHASE_LOCATION_PROMPT,
    ADVERSE_EFFECTS_QUESTION_PROMPT,
    ADVERSE_EFFECTS_DESCRIPTION_PROMPT
)
from niceterminalui import (
    print_banner,
    print_step,
    print_success,
    print_warning,
    print_error,
    print_info,
    print_result_box,
    print_completion_message
)
from utils import generate_mermaid_diagram, handle_interrupt
import os
from datetime import datetime

load_dotenv()

def create_llm():
    provider = os.getenv("LLM_PROVIDER", "google_genai")
    model = os.getenv("LLM_MODEL", "gemini-2.5-flash")
    temperature = float(os.getenv("LLM_TEMPERATURE", "0.1"))

    return init_chat_model(
        model=model,
        model_provider=provider,
        temperature=temperature
    )

# Initialize 
llm = create_llm()


def get_product_info(state: State):
    """Use LLM agent to get product information"""
    print_step("Fetching Product Information", "🔍")
    print_info("Querying NAFDAC database for product verification...")
    
    # Define system prompt for strict data retrieval
    prompt = ChatPromptTemplate.from_messages([
        ("system", NAFDAC_INFO_RETRIEVAL_PROMPT),
        ("placeholder", "{messages}"),
    ])
    
    # Create the agent with custom prompt
    agent = create_react_agent(
        model=llm,
        tools=[get_nafdac_product_details],
        prompt=prompt
    )
    
    # Simple message with just the NAFDAC number
    message = f"Retrieve information for NAFDAC product number: {state['nafdac_number']}"
    
    # Invoke the agent
    result = agent.invoke({"messages": [HumanMessage(content=message)]})
    
    # Extract the response
    agent_response = result["messages"][-1].content
    
    print_success("Product information retrieved successfully!")
    print_result_box("NAFDAC DATABASE RESULT", agent_response)
    
    return {
        "nafdac_product_info": agent_response,
    }

def analyze_product_safety(state: State):
    """Analyze product safety and provide recommendations with risk classification"""
    print_step("Analyzing Product Safety", "🛡️")
    print_info("AI agents analyzing product safety and risk assessment...")
        
    # Get structured safety analysis using prompt from prompts.py
    safety_prompt = SAFETY_ANALYSIS_PROMPT.format(
        current_date=datetime.now(),
        nafdac_number=state['nafdac_number'],
        product_info=state['nafdac_product_info'],
        product_confirmation=state.get('product_confirmation', '')
    )
    
    safety_llm = llm.with_structured_output(ProductDetails)
    product_details: ProductDetails = safety_llm.invoke(safety_prompt)
    
    risk_color = {"LOW": "[green]", "MODERATE": "[yellow]", "CRITICAL": "[red]"}
    
    print_success("Safety analysis completed!")
    
    safety_summary = "\n".join([
        f"Product: {product_details.product_name}",
        f"Manufacturer: {product_details.manufacturer}",
        f"Status: {product_details.status}",
        f"Risk Level: {risk_color.get(product_details.risk_level, '')} {product_details.risk_level}[/]",
        "",
        "Safety Recommendations:",
        f"{product_details.safety_recommendations}",
        "",
        "Red Flags:",
        f"{product_details.red_flags}"
    ])
    
    print_result_box("SAFETY ANALYSIS REPORT", safety_summary)
    
    return {
        "product_details": product_details,
        "risk_level": product_details.risk_level
    }

def confirm_product_existence(state: State):
    """Ask user to confirm if they actually have the product"""
    print_step("Product Verification", "🔍")
    print_warning("Product not found in NAFDAC database!")
    
    confirmation = interrupt(
        PRODUCT_CONFIRMATION_PROMPT.format(nafdac_number=state['nafdac_number'])
    )

    return {
        "product_confirmation": confirmation.lower().strip()
    }
    

def handle_reporting_decision(state: State):
    """Handle different reporting scenarios"""
    
    if state['risk_level'] == "CRITICAL":
        # Critical issues require immediate reporting
        user_response = interrupt(CRITICAL_REPORTING_PROMPT)
        return {
            "user_wants_to_report": user_response.lower().strip() in ['yes', 'y', 'true']
        }
    
    elif state['risk_level'] == "MODERATE":
        # Ask user if they want to report moderate issues
        user_response = interrupt(MODERATE_REPORTING_PROMPT)
        return {
            "user_wants_to_report": user_response.lower().strip() in ['yes', 'y', 'true']
        }
    
    else:
        return {
            "user_wants_to_report": False
        }

def collect_reporter_details(state: State):
    """Collect reporter information for NAFDAC report"""
    print_step("Collecting Reporter Information", "📋")
    print_info("We need some details to file an official NAFDAC report...")
    
    name = interrupt(REPORTER_NAME_PROMPT)
    email = interrupt(REPORTER_EMAIL_PROMPT)
    reporter_contact = interrupt(REPORTER_CONTACT_PROMPT)
    location = interrupt(REPORTER_LOCATION_PROMPT)
    purchase_location = interrupt(PURCHASE_LOCATION_PROMPT)
    any_adverse_effects = interrupt(ADVERSE_EFFECTS_QUESTION_PROMPT)

    if any_adverse_effects.lower().strip() in ['yes', 'y']:
         adverse_effects = interrupt(ADVERSE_EFFECTS_DESCRIPTION_PROMPT)
    else:
        adverse_effects = 'None'
    
    state['reporter_details'] ={
        "reporter_name": name,
        "reporter_email": email,
        "reporter_location": location,
        "purchase_location": purchase_location,
        "reporter_contact": reporter_contact,
        "adverse_effects": adverse_effects
    }
    
    print_success("Reporter information collected successfully!")
    return state

def generate_nafdac_report(state: State):
    """Generate a formal NAFDAC report with collected information"""
    print_step("Generating NAFDAC Report", "📝")
    print_info("Creating professional safety report for NAFDAC officials...")
    
    # Get all the collected data
    product_details = state.get('product_details')
    reporter_details = state['reporter_details']
    reporter_name = reporter_details.get('reporter_name')
    reporter_email = reporter_details.get('reporter_email')
    reporter_contact = reporter_details.get('reporter_contact', 'Unknown')
    reporter_location = reporter_details.get('reporter_location')
    purchase_location = reporter_details.get('purchase_location')
    adverse_effects = reporter_details.get('adverse_effects')
    
    # Use prompt template for report generation
    report_prompt = REPORT_GENERATION_PROMPT.format(
        product_info=state['nafdac_product_info'],
        status=product_details.status if product_details else 'Unknown',
        risk_level=product_details.risk_level if product_details else 'Unknown',
        red_flags=product_details.red_flags if product_details else 'None specified',
        reporter_name=reporter_name,
        reporter_email=reporter_email,
        reporter_contact=reporter_contact,
        reporter_location=reporter_location,
        purchase_location=purchase_location,
        adverse_effects=adverse_effects,
        report_date=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    )
    
    # Use LLM to generate a professional report
    report_llm = llm.invoke(report_prompt)
    report_content = report_llm.content

    if "SUBJECT:" in report_content and "BODY:" in report_content:
        parts = report_content.split("BODY:")
        subject = parts[0].replace("SUBJECT:", "").strip()
        body = parts[1].strip()
    else:
        body = report_content
        subject = f"NAFDAC Product Safety Report - {product_details.product_name}"

    print_success("NAFDAC report generated successfully!")
    print_result_box("REPORT SUBJECT", subject)
    print_result_box("REPORT CONTENT", body)

    return {
        "nafdac_report": body,
        "nafdac_report_subject": subject,
        "report_generated": True
    }

def ask_send_confirmation(state: State):
    """Ask user if they want to send the report"""
    print_step("Report Send Confirmation", "📤")
    
    # Ask user if they want to send the report
    response = interrupt(SEND_REPORT_CONFIRMATION_PROMPT)
    wants_to_send = response.lower().strip() in ['yes', 'y']
    state['user_wants_to_send'] = wants_to_send
    return state

def send_report_to_nafdac(state: State):
    """Send the generated NAFDAC report via email webhook"""
    print_step("Sending Report to NAFDAC", "📧")
    print_info("Transmitting report via secure email webhook...")
    
    # Get the report data from state
    report_body = state['nafdac_report']
    report_subject = state['nafdac_report_subject']
    
    # Convert markdown to HTML
    html_body = markdown.markdown(report_body)
    
    try:
        # Send email using the webhook tool
        result = send_email_via_webhook.invoke({
            "to": os.getenv("REPORT_RECEIVER_EMAIL"),
            "subject": report_subject,
            "html_body": html_body
        })
        
        print_success(f"Report sent successfully! Status: {result}")
        print_result_box("EMAIL DELIVERY CONFIRMATION", 
                        f"✅ Report delivered to NAFDAC officials\n"
                        f"📧 Recipient: aaialfa12@gmail.com\n"
                        f"📋 Subject: {report_subject}\n"
                        f"🕒 Sent: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        return {
            "report_sent": True,
            "send_result": result,
            "email_sent_to": os.getenv("REPORT_RECEIVER_EMAIL")
        }
        
    except Exception as e:
        print_error(f"Failed to send report: {str(e)}")
        
        return {
            "report_sent": False,
            "send_result": f"Error: {str(e)}",
            "email_sent_to": None
        }

workflow = StateGraph(State)

workflow.add_node('get_product_info', get_product_info)
workflow.add_node('analyze_product_safety', analyze_product_safety)
workflow.add_node('confirm_product_existence', confirm_product_existence)
workflow.add_node('handle_reporting_decision', handle_reporting_decision)
workflow.add_node('collect_reporter_details', collect_reporter_details)
workflow.add_node('generate_nafdac_report', generate_nafdac_report)
workflow.add_node('ask_send_confirmation', ask_send_confirmation)
workflow.add_node('send_report_to_nafdac', send_report_to_nafdac)

def check_product_confirmation(state: State) -> str:
    """Check if user confirmed they have the product"""
    confirmation = state['product_confirmation'].lower().strip()
    if confirmation == 'yes':
        return 'analyze_product'
    else:
        return 'end'

def check_product_found(state: State) -> str:
    """Check if product was found or not"""
    product_info = state.get('nafdac_product_info', '').lower()
    if 'not found' in product_info or 'not registered' in product_info:
        return 'not_found'
    return 'found'

def check_reporting_needed(state: State) -> str:
    """Check if user wants to report and proceed with data collection"""
    wants_to_report = state.get('user_wants_to_report', False)
    if wants_to_report:
        return 'collect_details'
    return 'complete'

def check_sending_report_confirmation(state: State) -> str:
    """Check if user wants the report to be sent"""
    wants_to_send = state.get('user_wants_to_send', False)
    if wants_to_send:
        return 'send_report'
    else:
        return 'dont_send_report'

workflow.set_entry_point('get_product_info')
workflow.add_conditional_edges(
    'get_product_info',
    check_product_found,
    {
        'found': 'analyze_product_safety',
        'not_found': 'confirm_product_existence'
    }
)

workflow.add_conditional_edges(
    'confirm_product_existence',
    check_product_confirmation,
    {
        'analyze_product': 'analyze_product_safety',
        'end': END
    }
)

workflow.add_edge('analyze_product_safety', 'handle_reporting_decision')
workflow.add_conditional_edges(
    'handle_reporting_decision',
    check_reporting_needed,
    {
        'collect_details': 'collect_reporter_details',
        'complete': END
    }
)

workflow.add_edge('collect_reporter_details', 'generate_nafdac_report')
workflow.add_edge('generate_nafdac_report', 'ask_send_confirmation')
workflow.add_conditional_edges(
    'ask_send_confirmation', 
    check_sending_report_confirmation,
    {
        'send_report': 'send_report_to_nafdac',
        'dont_send_report': END
    })

workflow.add_edge('send_report_to_nafdac', END)

checkpointer = MemorySaver()
graph = workflow.compile(checkpointer=checkpointer)


def main():
    print_banner(
        title="NAFDAC VERIFY", 
        subtitle="Intelligent Product Verification System", 
        description="Powered by AI Agents",
        subheader1="🔍 Verifying product safety and authenticity with NAFDAC database",
        subheader2="✅ Protecting consumers from counterfeit and dangerous products"
    )
    
    print_info("Initializing AI workflow system...")
    
    # Create thread config for managing state
    thread_config = {"configurable": {"thread_id": "1"}}
    
    current_state = {
        'nafdac_number': input("Enter NAFDAC number: ").upper().strip()
    }
    print_step("Starting Product Verification Workflow", "🚀")
    print_info(f"Checking NAFDAC number: {current_state['nafdac_number']}")
    
    # Main loop
    for chunk in graph.stream(current_state, thread_config):
        for node_id, value in chunk.items():
            if node_id == '__interrupt__':
                handle_interrupt(graph, thread_config, value)
            elif value:
                print_info(f"Workflow step '{node_id}' completed")
    
    # Final completion message
    final_state = graph.get_state(thread_config)
    print_step("Workflow Complete", "✅")
    
    if final_state.values.get("product_confirmation") == "no" and 'not found' in final_state.values.get("nafdac_product_info", ""):
        print_warning("Please Try again and enter a valid NAFDAC Number!")
    
    else:
        print_success("NAFDAC Verify session completed successfully!")
        
        # Check if report was sent successfully
        if final_state.values.get('report_sent'):
            print_success("🎉 Product safety report has been submitted to NAFDAC!")
            
        # Handle case where report was generated but user chose not to send
        elif final_state.values.get('report_generated') and final_state.values.get('user_wants_to_send') == False:
            print_step("Report Not Sent", "📧")
            print_warning("💡 Your safety report was prepared but not sent")
            print_info("Consider sending it to help protect others:")
            print_info("  • Email: reports@nafdac.gov.ng")
            print_info("  • Phone: +234(0)909-763-0506, +234(0)909-763-0507")
            print_info("  • Website: www.nafdac.gov.ng")
            
        # Handle case where user chose not to report despite risks
        elif final_state.values.get('user_wants_to_report') == False and final_state.values.get('risk_level') in ['MODERATE', 'CRITICAL']:
            print_step("Important Recommendation", "⚠️")
            risk_level = final_state.values.get('risk_level')
            
            if risk_level == "CRITICAL":
                print_error("🚨 CRITICAL: You chose not to report a dangerous product!")
                print_warning("Please consider:")
                print_info("  • Stop using this product immediately")
                print_info("  • Warn others about potential dangers")
                print_info("  • Contact NAFDAC at +234(0)909-763-0506, +234(0)909-763-0507")
                print_info("  • Visit www.nafdac.gov.ng to report online")
                
            elif risk_level == "MODERATE":
                print_warning("💡 Recommendation: Consider reporting this product")
                print_info("  • Your report helps protect other consumers")
                print_info("  • Contact NAFDAC: +234(0)909-763-0506, +234(0)909-763-0507")
                print_info("  • Online: www.nafdac.gov.ng")
        
        # Handle case where report was generated but not sent
        elif final_state.values.get('report_generated') and not final_state.values.get('report_sent'):
            print_step("Report Not Sent", "📧")
            print_warning("💡 Your safety report was prepared but not sent")
            print_info("Consider sending it to help protect others:")
            print_info("  • Email: reports@nafdac.gov.ng")
            print_info("  • Phone: +234(0)909-763-0506, +234(0)909-763-0507")
            print_info("  • Website: www.nafdac.gov.ng")
            
        # Success case for low risk products
        elif final_state.values.get("risk_level") == "LOW":
            print_success("✅ Product verification completed - No safety concerns identified!")
        
        print_completion_message(app_name="NAFDAC Verify", slogan="Protecting Nigeria's Health!")

if __name__ == "__main__":
    main()
