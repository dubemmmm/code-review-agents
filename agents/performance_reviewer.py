from agents import Agent
from models.schemas import PerformanceReport
from prompts.instructions import PERFORMANCE_REVIEWER_INSTRUCTIONS
from tools.file_reader import read_file, read_directory
from tools.brave_search import web_search

performance_reviewer_agent = Agent(
    name="PerformanceReviewer",
    instructions=PERFORMANCE_REVIEWER_INSTRUCTIONS,
    tools=[read_file, read_directory, web_search],
    output_type=PerformanceReport,
)
