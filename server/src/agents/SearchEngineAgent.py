from crewai import Agent, Task
from models.all_templates import SearchQueries_template
from models.schemas import SearchSchema


def create_search_engine_agent(
    llm,
    verbose=True,
    output_path=None,
    tools=None
):
    """Create search engine agent."""
    
    agent = Agent(
        role=SearchQueries_template.role.template,
        goal=SearchQueries_template.goal.substitute(),
        backstory=SearchQueries_template.backstory.template,
        llm=llm,
        tools=tools,
        verbose=verbose,
    )
    
    task = Task(
        description=SearchQueries_template.description.substitute(),
        expected_output=SearchQueries_template.expected_output.substitute(),
        output_json=SearchSchema,
        output_file=output_path,
        agent=agent
    )
    
    return agent, task