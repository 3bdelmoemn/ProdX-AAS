from crewai import Agent, Task
from models.all_templates import ReportGenerator_template


def create_report_generator_agent(
    llm,
    verbose=True,
    output_path=None
):
    """Create report generator agent."""
    

    
    # Create agent
    agent = Agent(
        role=ReportGenerator_template.role.substitute(),
        goal=ReportGenerator_template.goal.substitute(),
        backstory=ReportGenerator_template.backstory.substitute(),
        llm=llm,
        verbose=verbose,
    )
    
    # Create task
    task = Task(
        description=ReportGenerator_template.description.substitute(),
        expected_output=ReportGenerator_template.expected_output.substitute(),
        output_file=output_path,
        agent=agent
    )
    
    return agent, task