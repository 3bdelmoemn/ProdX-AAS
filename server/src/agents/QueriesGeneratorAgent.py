from crewai import Agent, Task
from models.all_templates import QueriesGenerator_template
from models.schemas import SuggestedSearchQueriesSchema

def create_queries_generator_agent(
    llm,
    product_name,
    websites_list,
    country_name,
    language,
    verbose=True,
    output_path=None,
    tools=None
):
    """Create queries generator agent."""
    
    # Prepare substitution data
    sub_data = {
        'product_name': product_name,
        'websites_list': ", ".join(websites_list),
        'country_name': country_name,
        'language': language
    }
    
    # Create agent
    agent = Agent(
        role=QueriesGenerator_template.role.substitute(),
        goal=QueriesGenerator_template.goal.substitute(product_name=product_name),
        backstory=QueriesGenerator_template.backstory.substitute(),
        llm=llm,
        verbose=verbose,
    )
    
    # Create task
    task = Task(
        description=QueriesGenerator_template.description.substitute(**sub_data),
        expected_output=QueriesGenerator_template.expected_output.substitute(),
        output_json=SuggestedSearchQueriesSchema,
        output_file=output_path,
        agent=agent
    )
    
    return agent, task