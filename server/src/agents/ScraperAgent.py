from crewai import Agent, Task
from models.all_templates import ScrapingPage_template
from models.schemas import AllExtractedProducts


def create_scraper_agent(
    llm,
    top_recommendations_no,
    verbose=True,
    output_path=None,
     tools=None
):
    """
    Create scraper agent.
    
    Args:
        llm: Language model
        top_recommendations_no: MINIMUM number of products to extract
        verbose: Verbose mode
        output_path: Output JSON file path
    """
    role = ScrapingPage_template.role.substitute()
    
    goal = ScrapingPage_template.goal.substitute(
        top_recommendations_no=top_recommendations_no
    )
    
    backstory = ScrapingPage_template.backstory.substitute()
    
    description = ScrapingPage_template.description.substitute(
        top_recommendations_no=top_recommendations_no
    )
    
    expected_output = ScrapingPage_template.expected_output.substitute(
        top_recommendations_no=top_recommendations_no
    )
    
    agent = Agent(
        role=role,
        goal=goal,
        backstory=backstory,
        llm=llm,
        verbose=verbose,
        tools=tools,
        allow_delegation=False
    )
    
    task = Task(
        description=description,
        expected_output=expected_output,
        output_json=AllExtractedProducts,
        output_file=output_path,
        agent=agent
    )
    
    return agent, task