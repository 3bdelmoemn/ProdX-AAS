from crewai import Crew, Process
from helpers import get_settings
from controllers import llm_ollama,llm_gpt_4,llm_gpt_4_s
from agents import (
    create_queries_generator_agent,
    create_search_engine_agent,
    create_scraper_agent,
    create_report_generator_agent
)
import os

settings = get_settings()
output_dir = r'D:\Education\4th computer\1st term\ML\course project\ProdX-AAS\assets\outputs'
online_stores = ["www.amazon.eg", "www.jumia.com.eg", "www.noon.com/egypt-en"]




queries_agent, queries_task = create_queries_generator_agent(
        llm=llm_gpt_4,
        product_name="smart phone",
        websites_list=online_stores,
        country_name="Egypt",
        language="English",
        verbose=True,
        output_path=os.path.join(output_dir, "queries_output.json")
    )

search_agent, search_task = create_search_engine_agent(
    llm=llm_gpt_4_s,
    verbose=True,
    output_path=os.path.join(output_dir, "search_output.json")
)

scraper_agent, scraper_task = create_scraper_agent(
    llm=llm_gpt_4,
    top_recommendations_no=2,
    verbose=True,
    output_path=os.path.join(output_dir, "scraper_output.json")
)
report_agent,report_task=create_report_generator_agent(
    llm=llm_gpt_4,
    verbose=True,
    output_path=os.path.join(output_dir, "final_report.html")
)

if __name__ == "__main__":

    crew = Crew(
        agents=[queries_agent, search_agent, scraper_agent,report_agent],
        tasks=[queries_task, search_task, scraper_task,report_task],
        process=Process.sequential,
        memory=False,
        verbose=False
        )
    results=crew.kickoff()

