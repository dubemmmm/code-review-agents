from agents import Agent
from models.schemas import DocumentationReport
from prompts.instructions import DOCUMENTATION_CHECKER_INSTRUCTIONS
from tools.file_reader import read_file, read_directory
from tools.brave_search import web_search

doc_checker_agent = Agent(
    name="DocumentationChecker",
    instructions=DOCUMENTATION_CHECKER_INSTRUCTIONS,
    tools=[read_file, read_directory, web_search],
    output_type=DocumentationReport,
)
