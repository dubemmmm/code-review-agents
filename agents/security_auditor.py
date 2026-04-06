from agents import Agent
from models.schemas import SecurityReport
from prompts.instructions import SECURITY_AUDITOR_INSTRUCTIONS
from tools.file_reader import read_file, read_directory
from tools.brave_search import web_search

security_auditor_agent = Agent(
    name="SecurityAuditor",
    instructions=SECURITY_AUDITOR_INSTRUCTIONS,
    tools=[read_file, read_directory, web_search],
    output_type=SecurityReport,
)
