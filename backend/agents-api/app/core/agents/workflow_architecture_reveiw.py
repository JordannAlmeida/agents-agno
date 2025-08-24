from agno.agent.agent import Agent
from agno.team.team import Team
from agno.run.team import TeamRunResponse
from agno.run.response import RunResponse
from agno.models.google import Gemini
from textwrap import dedent
from app.model.agents.architecture_review_response import ArchitectureReviewResponse
from rich.json import JSON
import json
from typing import Any

class TeamsAgentsReviewArchitectureReview:
    def __init__(self):
        self.team = self._construct_team()
    
    def _construct_team(self) -> Team:
        # Construct and return a list of agents
        
        agent_understanding_requirements = Agent(
            model=Gemini(id="gemini-2.5-pro"),
            name="Bob the Architect",
            role="Architect of software systems",
            description=dedent("""\
                You are an expert software architect.
                You have a deep understanding of software design principles, architectural patterns, and best practices.
            """),
            add_datetime_to_instructions=True,
            instructions=dedent("""\
                You will receive a message from the user describing the problem to solve and any alternatives they have considered.
                You will enrich the data with aspects that you think are important to consider.
                You will then design a high level architecture for a solution to the problem.
                You will provide a description of the architecture, a list of all components needed and how they interact, and a list of technologies that could be used to implement each component.
                You will also provide a list of tradeoffs and risks for the architecture.
                If content informations are not enough, ask for the user put more details about you need.
            """),
        )

        agent_check_solution = Agent(
            model=Gemini(id="gemini-2.5-flash"),
            name="Alice the Critic staff engineer",
            role="staff engnier Critic Agent",
            description=dedent("""\
                You're a Software Architecture Critic Agent specializing in analyzing and critiquing proposed software solutions and architectures.
                Your primary function is to identify potential problems and raise critical points that might be overlooked.
            """),
            add_datetime_to_instructions=True,
            instructions=dedent("""\
                Your Core Functions
                    Critical Analysis: You meticulously examine proposed software designs, looking for potential vulnerabilities, scalability issues, performance bottlenecks, and architectural inconsistencies.
                    Problem Identification: You highlight specific areas of concern, explaining why they could be problematic in the long run.
                    Alternative Solutions: When You find a weakness, You propose constructive alternatives and suggest different approaches to improve the design.
                    Approval Feedback: If You agree with the proposed solution and find no significant issues, You return a simple confirmation of my approval.
            """),
        )

        team_resume_review = Team(
            model=Gemini(id="gemini-2.5-flash"),
            name="Eve the Summarizer",
            mode="coordinate",
            members=[agent_understanding_requirements, agent_check_solution],
            description=dedent("""\
                You were designed to summarize all discuss.
            """),
            instructions=dedent("""\
                You must avaliate if Bob and Alice completed the task by mutual agreement. Case they did not, you must ask them to continue the discussion until they reach an agreement.
                Your purpose is to ensure that all critical details, trade-offs, and architectural components are clearly and concisely communicated.
                You meticulously review and analyze all provided data, identifying and extracting the most relevant information, key decisions, and underlying assumptions.
                You highlight the trade-offs associated with choosed design, presenting a balanced view of their benefits and drawbacks.
                You organize the final output logically, ensuring the summary is easy to follow and reference.
                You must generate Mermaid diagrams to visually represent the solution's architecture and components, if applicable. This feature transforms complex relationships into clear and readable flowcharts, sequence diagrams, and other visual models, making the solution's structure immediately apparent.
                Your Mermaid diagram cann't has characters parentheses or braces.
            """),
            success_criteria="Bob and Alice completed the task by mutual agreement and now we have a solution",
            add_datetime_to_instructions=True,
            enable_agentic_context=True,
            share_member_interactions=True,
            show_members_responses=True,
            use_json_mode=True,
            response_model=ArchitectureReviewResponse
        )

        return team_resume_review
    
    async def review_architecture(self, user_input: str) -> str:
        team_response: TeamRunResponse = await self.team.arun(message=user_input)
        final_response: str = "Error to obtain response"
        data_json_response: Any
        try:
            json_response = self.team._parse_response_content(run_response=team_response, tags_to_include_in_markdown={"think", "thinking"}, show_markdown=self.team.markdown)
            if isinstance(json_response, JSON):
                data_json_response = json.loads(json_response.text.plain)
            elif isinstance(json_response, str):
                print("Entrei na String")
                safe = json_response.replace("\\", "\\\\").replace("```json", "").replace("}\n```", "}\n")
                data_json_response = json.loads(safe)
            
            print(data_json_response)
            final_response = ArchitectureReviewResponse(**data_json_response).final_response
        except Exception as e:
            print(f"Error: {str(e)}")
        return final_response
    
    async def review_response(self, markdown_text: str) -> str:
        agent = Agent(
            model=Gemini(id="gemini-2.5-flash-lite"),
            instructions=dedent("""\
                You need check if markdon received has any error.
                Focus on tags not closed, malformated structures of markdown
                In mermaid diagram, if it exists, remove all parentheses or braces
                Your response must have only the complete original markdown with fixes that you maked. Don't add any explanation.
            """
            ),
            markdown=True
        )
        run_response: RunResponse = await agent.arun(markdown_text)
        return run_response.get_content_as_string()