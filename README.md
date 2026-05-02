SalesBot - Lead Capture Assistant

Overview:
A dynamic AI-powered Sales Assistant that answers product queries and intelligently captures leads using tool calling.

Features:
- Answers product-related questions using `get_product_info` tool
- Dynamically collects lead information (name, email, requirement)
- Uses Gemini AI with proper tool calling
- Structured API response as per assignment
- Handles incomplete and irrelevant queries

Tech Stack:
- Python + FastAPI
- Gemini 2.5 Flash (Google AI)
- Tool Calling Agent

Setup Instructions:

1. Install dependencies:
   pip install -r requirements.txt

2. Create .env file and add your API key:
    GEMINI_API_KEY=your_gemini_api_key_here

3. Run the server:
    uvicorn main:app --reload

4. Open in browser:
    http://127.0.0.1:8000/docs

TEST EXAMPLES: 
1. Product Query:

{
  "message": "hii"
}
output: {
  "reply": "Hello! I'm SalesPilot, your sales assistant. How can I help you today?",
  "lead": {
    "captured": false,
    "data": {}
  }
}

2.Product Query:
{
  "message": "What is SalesPilot CRM?"
}
Output:
{
  "reply": "SalesPilot CRM is a cloud-based sales management platform for B2B teams.",
  "lead": {
    "captured": false,
    "data": {}
  }
}


2. Lead Capture
{
  "message": "I am Krina Bhojak, my email is krina@example.com, I want gaming laptop."
}
Output:
{
  "reply": "Thank you, Krina! Your details have been captured successfully. Our team will reach out to you soon.",
  "lead": {
    "captured": true,
    "data": {
      "name": "Krina Bhojak",
      "email": "krina@example.com",
      "requirement": "gaming laptop"
    }
  }
}


Project Structure:
main.py          - FastAPI application
agent.py         - AI Agent with tool calling logic
tools.py         - get_product_info & capture_lead tools
schemas.py       - Pydantic models
requirements.txt - Dependencies
README.md        - Documentation

Note: If you encounter a 429 quota error, please wait a few minutes or use a fresh Gemini API key from aistudio.google.com/apikey