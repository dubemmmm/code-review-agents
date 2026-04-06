from agents import Agent
from models.schemas import StaticAnalysisReport
from prompts.instructions import STATIC_ANALYZER_INSTRUCTIONS
from tools.file_reader import read_file, read_directory
from tools.brave_search import web_search

static_analyzer_agent = Agent(
    name="StaticAnalyzer",
    instructions=STATIC_ANALYZER_INSTRUCTIONS,
    tools=[read_file, read_directory, web_search],
    output_type=StaticAnalysisReport,
)
