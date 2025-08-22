# ![NAFDAC Verify Logo](resources/nafdac-verify.png) NAFDAC Verify

**Intelligent Product Verification System**

NAFDAC Verify is an AI-powered application that helps Nigerian consumers verify the authenticity and safety of NAFDAC-registered products. Using advanced AI agents and the official NAFDAC database, this tool provides comprehensive product verification, safety analysis, and automated reporting capabilities.

## 🚀 Features

- **🔍 Real-time Product Verification**: Query the official NAFDAC database for product authenticity
- **🛡️ AI-Powered Safety Analysis**: Advanced risk assessment with LOW/MODERATE/CRITICAL classifications
- **📝 Automated Report Generation**: Professional NAFDAC-compliant safety reports
- **📧 Direct Reporting**: Send reports directly to NAFDAC officials via secure webhook
- **🎨 Beautiful Terminal UI**: Rich, colorful interface with progress tracking
- **🤖 Intelligent Workflow**: State-based AI agent system using LangGraph

## 🔧 Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/nafdac-verify.git
   cd nafdac-verify
   ```

2. **Install dependencies using uv**
   ```bash
   uv sync
   ```

3. **Set up environment variables**
   Create a `.env` file in the root directory:
   ```env
   # LLM Configuration
   LLM_PROVIDER=google_genai
   LLM_MODEL=gemini-2.5-flash
   LLM_TEMPERATURE=0.1
   GOOGLE_API_KEY=your_google_api_key_here
   
   # Email Webhook
   WEBHOOK_URL=your_zapier_webhook_url
   REPORT_RECEIVER_EMAIL=reports@nafdac.gov.ng
   ```

4. **Run the application**
   ```bash
   uv run main.py
   ```

## 📊 Workflow

![Workflow Diagram](resources/workflow.png)

The NAFDAC Verify system follows an intelligent multi-step workflow:

1. **Product Information Retrieval**: Query NAFDAC database using official registration number
2. **Product Verification**: Confirm product existence if not found in database
3. **Safety Analysis**: AI-powered risk assessment and safety recommendations
4. **Reporting Decision**: Determine if product requires official reporting based on risk level
5. **Report Generation**: Create professional NAFDAC-compliant safety reports
6. **Report Submission**: Send reports directly to NAFDAC officials via secure channels

## 🏗️ Architecture

### Core Components

- **`main.py`**: Main application entry point with LangGraph workflow orchestration
- **`models.py`**: Pydantic models for structured data (ProductDetails, SafetyAnalysis, State)
- **`tools.py`**: LangChain tools for NAFDAC database queries and email sending
- **`prompts.py`**: AI prompts for different workflow stages
- **`niceterminalui.py`**: Rich terminal UI components
- **`utils.py`**: Utility functions for workflow management

### AI Workflow System

The application uses **LangGraph** to create a state-based AI agent system that can:
- Make intelligent decisions based on product verification results
- Handle user interrupts for data collection
- Manage complex conditional workflows
- Maintain conversation state across multiple steps

### Risk Classification

Products are automatically classified into three risk levels:

- **🟢 LOW**: Safe products with valid NAFDAC registration
- **🟡 MODERATE**: Products with minor concerns requiring attention
- **🔴 CRITICAL**: Dangerous products requiring immediate reporting and action

## 🛠️ Dependencies

- **LangChain & LangGraph**: AI agent framework and workflow orchestration
- **Google Generative AI**: LLM provider for intelligent analysis
- **Rich**: Beautiful terminal UI components
- **BeautifulSoup4**: Web scraping for NAFDAC database queries
- **Requests**: HTTP client for API calls
- **Pydantic**: Data validation and serialization
- **Markdown**: Report formatting for email delivery

## 📝 Usage Example

```bash
$ uv run main.py

╔═══════════════════════════════════════════════════════════════════════════════════════╗
║                                   NAFDAC VERIFY                                      ║
║                          Intelligent Product Verification System                     ║
║                                Powered by AI Agents                                  ║
║                                                                                       ║
║           🔍 Verifying product safety and authenticity with NAFDAC database         ║
║           ✅ Protecting consumers from counterfeit and dangerous products            ║
╚═══════════════════════════════════════════════════════════════════════════════════════╝

Enter NAFDAC number: A7-0001

🚀 Starting Product Verification Workflow
🔍 Checking NAFDAC number: A7-0001

🔍 Fetching Product Information
   Querying NAFDAC database for product verification...
✅ Product information retrieved successfully!

🛡️ Analyzing Product Safety
   AI agents analyzing product safety and risk assessment...
✅ Safety analysis completed!

📋 Risk Level: 🟢 LOW
✅ Product verification completed - No safety concerns identified!

✅ NAFDAC Verify session completed successfully!
🎉 Protecting Nigeria's Health! 🎉
```

## 🔒 Security & Privacy

- **No Data Storage**: All processing happens in memory with secure session management
- **Official Sources**: Only queries official NAFDAC database
- **Secure Communication**: Uses encrypted HTTPS for all external communications
- **Privacy Protection**: User data is only collected when explicitly consented for reporting

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 📞 Support

For support and questions:

- **Email**: support@nafdacverify.com
- **NAFDAC Official**: +234(0)909-763-0506, +234(0)909-763-0507
- **Website**: [www.nafdac.gov.ng](https://www.nafdac.gov.ng)

## 🙏 Acknowledgments

- **NAFDAC** for providing the official product database
- **LangChain Team** for the amazing AI framework
- **Google** for Generative AI capabilities
- **Nigerian Consumers** for prioritizing product safety

---

**Protecting Nigeria's Health Through Technology** 🇳🇬