from agents import Agent
from models.schemas import AggregatedReport
from prompts.instructions import AGGREGATOR_INSTRUCTIONS

aggregator_agent = Agent(
    name="ReportAggregator",
    instructions=AGGREGATOR_INSTRUCTIONS,
    tools=[],
    output_type=AggregatedReport,
)
