from typing import TypedDict, List, Optional
from pydantic import BaseModel, Field


# --- 1. Startup Idea Validation Schema ---
class IdeaValidationOutput(BaseModel):
    problem_statement: str = Field(description="Clear, concise definition of the core problem being solved.")
    target_audience: List[str] = Field(description="Primary and secondary user personas or customer segments.")
    suggested_improvements: List[str] = Field(description="Actionable refinements to strengthen the value proposition.")
    feasibility_score: int = Field(ge=1, le=10, description="Technical and market feasibility score from 1 to 10.")
    feasibility_reasoning: str = Field(description="Detailed justification for the feasibility score and key risks.")


# --- 2. Market Research Schema ---
class MarketResearchOutput(BaseModel):
    market_trends: List[str] = Field(description="Key industry trends supporting or impacting this startup.")
    tam: str = Field(description="Total Addressable Market estimate with brief calculation logic.")
    sam: str = Field(description="Serviceable Available Market estimate.")
    som: str = Field(description="Serviceable Obtainable Market estimate for the first 1-3 years.")
    customer_needs: List[str] = Field(description="Unmet pain points and jobs-to-be-done of target customers.")
    opportunities: List[str] = Field(description="Underserved niches or timing advantages.")


# --- 3. Competitor Analysis Schema ---
class CompetitorProfile(BaseModel):
    name: str
    competitor_type: str = Field(description="'Direct' or 'Indirect'")
    key_features: List[str]
    strengths: List[str]
    weaknesses: List[str]


class CompetitorAnalysisOutput(BaseModel):
    competitors: List[CompetitorProfile] = Field(description="3 to 5 key direct and indirect competitors.")
    feature_comparison_summary: str = Field(description="High-level comparison of how the startup stacks up.")
    differentiation_strategies: List[str] = Field(description="Concrete ways to build a competitive moat.")


# --- 4. Business Model Schema ---
class BusinessModelOutput(BaseModel):
    recommended_model: str = Field(description="Primary business model (e.g., B2B SaaS, Marketplace, Freemium).")
    revenue_streams: List[str] = Field(description="Primary and secondary monetization mechanisms.")
    pricing_strategy: str = Field(description="Recommended pricing tiers, model, and rationale.")
    acquisition_channels: List[str] = Field(description="Top customer acquisition channels (organic, paid, partnerships).")


# --- 5. Financial Planning Schema ---
class FinancialPlanningOutput(BaseModel):
    estimated_startup_costs: str = Field(description="Itemized initial MVP and launch costs (e.g., engineering, infra, legal).")
    monthly_operating_expenses: str = Field(description="Estimated monthly burn rate across cloud, AI APIs, marketing, and ops.")
    revenue_forecast_year_1_to_3: str = Field(description="Projected revenue milestones for Year 1, Year 2, and Year 3.")
    break_even_analysis: str = Field(description="Estimated timeline and customer/revenue volume required to break even.")


# --- 6. Investor Pitch Schema ---
class PitchDeckSlide(BaseModel):
    slide_number: int
    title: str
    bullet_points: List[str]


class InvestorPitchOutput(BaseModel):
    executive_summary: str = Field(description="Compelling 1-paragraph overview for investors.")
    value_proposition: str = Field(description="Clear statement of unique value delivered to customers.")
    business_strategy: str = Field(description="Core execution and growth strategy.")
    go_to_market_plan: str = Field(description="Step-by-step launch plan for acquiring the first 100-1,000 users.")
    funding_recommendation: str = Field(description="Recommended raise amount (e.g., Pre-Seed/Seed), runway, and use of funds.")
    pitch_deck_slides: List[PitchDeckSlide] = Field(description="8 to 10 structured slides for an investor pitch deck.")


# --- Shared LangGraph State ---
class StartupState(TypedDict):
    startup_idea: str
    validation: Optional[dict]
    market_research: Optional[dict]
    competitor_analysis: Optional[dict]
    business_model: Optional[dict]
    financial_plan: Optional[dict]
    investor_pitch: Optional[dict]
    human_approved: bool
    errors: List[str]